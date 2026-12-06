"""Explicit multi-model evaluation. Browsing and planning never contact a provider."""
import base64
import hashlib
import json
import os
import re
import threading
import time
import uuid
from datetime import date, datetime, timezone

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from Backend import ai_workbench as ai
from Backend.catalog import sha
from Backend.studio_scoring import diagnose

PROMPT_VERSION = 'studio-evidence-1'
VERIFIED_ON = '2026-12-05'
PRICE_VALID_THROUGH = '2026-12-31'
# Documented image-input models; this is not a claim of access in a user's account.
DOCUMENTED = {
    'openai:gpt-5.4-mini': (0.75, 0.075, 4.5),
    'openai:gpt-5.4': (2.5, 0.25, 15.0),
    'gemini:gemini-3.8-flash': (0.75, 0.075, 3.75),
}
TOKENS = {}
LOCK = threading.Lock()


def credential(provider):
    return os.getenv(provider.upper() + '_API_KEY', '').strip()


def models():
    from Backend.modes import public_deployment
    rows = []
    for provider in ('openai', 'gemini'):
        raw = os.getenv(provider.upper() + '_MODELS', '') or os.getenv(provider.upper() + '_MODEL', '')
        explicit = list(dict.fromkeys(x.strip() for x in raw.split(',') if x.strip()))
        # Reject malformed config without echoing it (it could contain a pasted credential).
        valid = [x for x in explicit if re.fullmatch(r'[a-z][a-z0-9.\-]{1,90}', x)]
        candidates = list(dict.fromkeys(valid + [k.split(':', 1)[1] for k in DOCUMENTED if k.startswith(provider + ':')]))
        for model in candidates:
            uid = provider + ':' + model
            documented = uid in DOCUMENTED
            configured = bool(credential(provider) and model in valid)
            deployment_allows = not public_deployment() or bool(os.getenv('AAG_OPERATOR_TOKEN'))
            rates = DOCUMENTED.get(uid)
            reason=('Backend key and explicit model ID are not configured.' if not configured else 'Model is outside the verified image-input catalog.' if not documented else 'Hosted operator token is not configured.' if not deployment_allows else 'Pricing review has expired.' if date.today().isoformat()>PRICE_VALID_THROUGH else 'Configured for a confirmed request; current account availability has not been probed.')
            rows.append({'id': uid, 'provider': provider, 'model': model, 'configured': configured,
                         'selectable': configured and documented and deployment_allows and date.today().isoformat() <= PRICE_VALID_THROUGH,
                         'configuration_status': 'configured' if configured else 'not_configured',
                         'availability': 'documented_account_unverified' if documented else 'model_unverified',
                         'image_input_documented': documented, 'account_access_verified': False,
                         'documentation_checked': VERIFIED_ON if documented else None,
                         'pricing': dict(zip(('input_per_million', 'cached_input_per_million', 'output_per_million'), rates)) if rates else None,
                         'pricing_valid_through': PRICE_VALID_THROUGH if rates else None,
                         'note': reason})
    return rows


def resolve(uid):
    row = next((x for x in models() if x['id'] == uid), None)
    if not row or not row['selectable']:
        raise ValueError('Model is not explicitly configured, documented, enabled, or its pricing review has expired.')
    return row


def evidence(task):
    return {k: task[k] for k in ('question', 'rules', 'format', 'timestamps', 'paths')}


def fingerprint(task):
    return hashlib.sha256(json.dumps({'prompt': ai.build_prompt(evidence(task)), 'prompt_version': PROMPT_VERSION,
                                     'image_labels': [ai.image_label(task, i) for i in range(len(task['paths']))],
                                     'images': [sha(p) for p in task['paths']]}, sort_keys=True).encode()).hexdigest()


def estimate(uid, image_count, output_tokens=2000):
    rates = DOCUMENTED.get(uid)
    # Planning allowance, NOT a tokenizer or provider-side spending cap.
    return round(((1500 + 4000 * image_count) * rates[0] + output_tokens * rates[2]) / 1e6, 6) if rates else None


def usage_cost(provider, usage, rates):
    if not usage or not rates:
        return None
    if provider == 'openai':
        inp, out = usage.get('input_tokens'), usage.get('output_tokens')
        cached = (usage.get('input_tokens_details') or {}).get('cached_tokens', 0) or 0
    else:
        inp, out = usage.get('prompt_token_count'), usage.get('candidates_token_count')
        cached = usage.get('cached_content_token_count') or 0
        if out is not None:
            out += usage.get('thoughts_token_count') or 0
    if inp is None or out is None or not 0 <= cached <= inp or min(inp, out) < 0:
        return None
    return round(((inp - cached) * rates['input_per_million'] + cached * rates['cached_input_per_million'] + out * rates['output_per_million']) / 1e6, 9)


def request_provider(ev, row, max_output_tokens=2000):
    """Provider-specific wire format; identical allowlisted evidence and prompt."""
    prompt = ai.build_prompt(ev)
    if row['provider'] == 'openai':
        from openai import OpenAI
        content = [{'type': 'input_text', 'text': prompt}]
        for i, path in enumerate(ev['paths']):
            content.extend([{'type': 'input_text', 'text': ai.image_label(ev, i)},
                            {'type': 'input_image', 'image_url': 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode(), 'detail': 'high'}])
        with OpenAI(api_key=credential('openai'), timeout=90, max_retries=0) as client:
            response = client.responses.create(model=row['model'], input=[{'role': 'user', 'content': content}],
                                               max_output_tokens=max_output_tokens, service_tier='default', store=False)
        return {'raw_prediction': response.output_text or '', 'usage': response.usage.model_dump() if response.usage else None,
                'provider_response_id': response.id, 'resolved_model': response.model, 'provider_status': response.status,
                'complete': response.status == 'completed'}
    from google import genai
    from google.genai import types
    content = [prompt]
    for i, path in enumerate(ev['paths']):
        content.extend([ai.image_label(ev, i), types.Part.from_bytes(data=path.read_bytes(), mime_type='image/png')])
    with genai.Client(api_key=credential('gemini'), http_options=types.HttpOptions(timeout=90000, retry_options=types.HttpRetryOptions(attempts=1))) as client:
        response = client.models.generate_content(model=row['model'], contents=content,
                    config=types.GenerateContentConfig(max_output_tokens=max_output_tokens, response_mime_type='application/json',
                                                      thinking_config=types.ThinkingConfig(thinking_level='LOW')))
    finish = str(response.candidates[0].finish_reason.value) if response.candidates and response.candidates[0].finish_reason else 'NO_CANDIDATE'
    return {'raw_prediction': response.text or '', 'usage': response.usage_metadata.model_dump() if response.usage_metadata else None,
            'provider_response_id': response.response_id, 'resolved_model': response.model_version, 'provider_status': finish, 'complete': finish == 'STOP'}


def run(task, row, max_output_tokens=2000):
    record = {'run_id': uuid.uuid4().hex, 'timestamp': datetime.now(timezone.utc).isoformat(), 'source': 'actual_model_evaluation',
              'provider': row['provider'], 'model': row['model'], 'model_id': row['id'], 'task_id': task['id'], 'stage': task['stage'],
              'family': task['family'], 'image_count': len(task['paths']), 'evidence_sha256': fingerprint(task), 'prompt_version': PROMPT_VERSION,
              'pricing': row['pricing'], 'pricing_checked': VERIFIED_ON, 'estimated_cost_usd': None,
              'cost_note': 'Calculated from reported usage and documented standard rates; not an invoice. Missing usage remains unknown.',
              'generation_settings': {'max_output_tokens': max_output_tokens, 'automatic_retries': 0,
                'protocol': 'responses' if row['provider'] == 'openai' else 'generateContent',
                'reasoning': 'provider default' if row['provider'] == 'openai' else 'LOW',
                'json_mode': row['provider'] == 'gemini'}}
    started = time.perf_counter()
    try:
        result = request_provider(evidence(task), row, max_output_tokens)
        record.update({k: v for k, v in result.items() if k != 'complete'})
        record['estimated_cost_usd'] = usage_cost(row['provider'], result['usage'], row['pricing'])
        try:
            prediction = ai.parse_prediction(result['raw_prediction'])
            record.update(status='completed', prediction=prediction, reference=task['reference'], diagnostics=diagnose(task['reference'], prediction))
        except (ValueError, TypeError):
            record['status'] = 'invalid_response'
        if not result['complete']:
            record['status'] = 'incomplete_response'
            record.pop('diagnostics', None)
            record.pop('reference', None)
    except Exception as error:
        name=type(error).__name__;code=getattr(error,'status_code',getattr(error,'code',None))
        category='rate_limit' if code==429 or 'RateLimit' in name else 'timeout' if 'Timeout' in name or 'timeout' in name else 'provider_failure'
        record.update(status='api_error', error_type=name, error_category=category)
    record['latency_seconds'] = round(time.perf_counter() - started, 3)
    return record


class ConfirmModels(BaseModel):
    model_config = ConfigDict(extra='forbid')
    task_id: str
    models: list[str] = Field(min_length=1, max_length=4)


class EvaluateModel(BaseModel):
    model_config = ConfigDict(extra='forbid')
    model_id: str
    authorization_token: str
    authorize_request: bool = False


def attach(app, studio):
    @app.get('/api/ai/models')
    def list_models():
        return models()

    @app.post('/api/ai/confirmation/models')
    def confirm(body: ConfirmModels):
        task = studio.task(body.task_id)
        try:
            rows = [resolve(uid) for uid in dict.fromkeys(body.models)]
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        token = uuid.uuid4().hex
        with LOCK:
            for old in list(TOKENS):
                if TOKENS[old]['expires'] < time.monotonic():
                    del TOKENS[old]
            TOKENS[token] = {'task': task['id'], 'models': {r['id']: r for r in rows}, 'fingerprint': fingerprint(task), 'expires': time.monotonic() + 300}
        total = round(sum(estimate(r['id'], len(task['paths'])) for r in rows), 6)
        return {'authorization_token': token, 'models': {r['id']: r['model'] for r in rows}, 'task_id': task['id'],
                'image_count': len(task['paths']), 'estimated_cost_usd': total,
                'notice': f'{len(rows)} independent requests; planning estimate ${total:.4f}, not a hard spending cap. Account access is unverified. The same original evidence and prompt are sent without ground truth. No automatic retries.'}

    @app.post('/api/ai/evaluate-model/{uid}')
    def evaluate(uid: str, body: EvaluateModel):
        if not body.authorize_request:
            raise HTTPException(400, 'Explicit paid request confirmation required.')
        task = studio.task(uid)
        try:
            row = resolve(body.model_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        with LOCK:
            consent = TOKENS.get(body.authorization_token)
            if not consent or consent['expires'] < time.monotonic() or consent['task'] != task['id'] or body.model_id not in consent['models']:
                raise HTTPException(409, 'Confirmation expired, used, or belongs to another task/model.')
            if consent['fingerprint'] != fingerprint(task) or consent['models'][body.model_id] != row:
                raise HTTPException(409, 'Evidence or configuration changed; confirm again.')
            del consent['models'][body.model_id]
        from Backend.public_budget import evaluate_and_store
        record = evaluate_and_store(studio,task,row,run)
        return studio.public_record(record)
