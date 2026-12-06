"""Offline comparative planning; execution requires explicit models and spending caps."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
from collections import Counter, defaultdict
from Backend.catalog import Catalog, ROOT, read, sha
from Backend import model_evaluation as models


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def build(catalog, selected, max_output_tokens=2000, include_proof=True):
    if not 128 <= max_output_tokens <= 4000:
        raise ValueError('Output token cap must be 128–4000.')
    if len(selected) != len(set(selected)) or not 2 <= len(selected) <= 4 or any(m not in models.DOCUMENTED for m in selected):
        raise ValueError('Choose 2–4 distinct documented provider:model IDs.')
    frozen = ROOT / 'Evaluation/balanced_40.json'
    source = read(frozen)
    rows = []
    for item in source['tasks']:
        task = catalog.get(item['task_id'])
        if [sha(p) for p in task['paths']] != item['image_sha256']:
            raise ValueError('Frozen balanced manifest evidence changed.')
        rows.append({**item, 'scope': 'balanced_40', 'evidence_sha256': models.fingerprint(task)})
    if include_proof:
        proof = [t for t in catalog.tasks.values() if t['stage'] == 'GEN']
        if len(proof) != 1 or len(proof[0]['paths']) != 3:
            raise ValueError('Expected exactly one reviewed three-image factory proof.')
        t = proof[0]
        rows.append({'task_id': t['id'], 'family': t['family'], 'stratum': 'factory_proof_demonstration', 'scope': 'demonstration_only',
                     'environment': t['metadata']['environment'], 'image_count': 3, 'image_sha256': [sha(p) for p in t['paths']], 'evidence_sha256': models.fingerprint(t)})
    grouped = defaultdict(list)
    for r in rows:
        for image in set(r['image_sha256']):
            grouped[image].append(r['task_id'])
    plan = {'schema': 'aag.comparison.v1', 'status': 'prepared_not_executed', 'models': selected,
            'prompt_version': models.PROMPT_VERSION, 'scoring_version': 'studio-additive-1', 'frozen_manifest_sha256': sha(frozen),
            'max_output_tokens': max_output_tokens, 'pricing_checked': models.VERIFIED_ON, 'pricing_valid_through': models.PRICE_VALID_THROUGH,
            'prices': {m: dict(zip(('input_per_million', 'cached_input_per_million', 'output_per_million'), models.DOCUMENTED[m])) for m in selected},
            'tasks': rows, 'requests': len(rows) * len(selected),
            'balanced_tasks': 40, 'demonstration_tasks': int(include_proof),
            'planning_estimate_usd': round(sum(models.estimate(m, r['image_count'], max_output_tokens) for m in selected for r in rows), 6),
            'estimate_assumptions': '1500 text + 4000 tokens per image; full output allowance. Not a token count, invoice or hard cap. Standard paid rates; no free-tier or caching discount assumed.',
            'shared_image_groups': [v for v in grouped.values() if len(v) > 1],
            'interpretation': 'Descriptive matched comparison, not a representative benchmark accuracy estimate. Related physical equipment and shared images are not independent trials. Demonstration and six historical pilot records excluded from balanced scores.'}
    plan['plan_sha256'] = digest(plan)
    return plan


def check_plan(plan, catalog):
    if digest({k: v for k, v in plan.items() if k != 'plan_sha256'}) != plan.get('plan_sha256'):
        raise ValueError('Plan hash mismatch.')
    rebuilt = build(catalog, plan['models'], plan['max_output_tokens'], bool(plan['demonstration_tasks']))
    if rebuilt != plan:
        raise ValueError('Plan, prompt, evidence or documented rates changed; prepare a new comparison revision.')


@contextlib.contextmanager
def exclusive(path):
    """OS lock releases on process exit; do not race two executors on one ledger."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as lock:
        lock.seek(0); lock.write(b'0'); lock.flush(); lock.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == 'nt':
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def events(path):
    # Fail closed on truncated/corrupt data; never ignore a potentially charged request.
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] if path.exists() else []


def append(path, row):
    with path.open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + '\n'); stream.flush(); os.fsync(stream.fileno())


def execute(plan, catalog, output, *, authorize_paid=False, max_requests=0, max_cost_usd=0):
    if not authorize_paid or not 1 <= max_requests <= plan['requests'] or not 0 < max_cost_usd <= 100:
        raise ValueError('Require --authorize-paid, a positive cumulative request cap, and --max-cost-usd (up to $100).')
    check_plan(plan, catalog)
    configured = {m: models.resolve(m) for m in plan['models']}
    output = Path(output)
    with exclusive(output / 'execution.lock'):
        p = output / 'plan.json'
        if p.exists() and read(p) != plan:
            raise ValueError('This ledger belongs to another plan. Use a separate revision.')
        if not p.exists():
            p.write_text(json.dumps(plan, indent=2), encoding='utf-8')
        ledger = output / 'events.jsonl'
        log = events(ledger)
        starts = {e['request_id'] for e in log if e['event'] == 'started'}
        finished = {e['request_id']: e['record'] for e in log if e['event'] == 'finished'}
        if starts - finished.keys():
            raise ValueError('An in-flight request has unknown outcome/cost. Reconcile with the provider before any further execution; it will not be automatically retried.')
        if any(r.get('estimated_cost_usd') is None for r in finished.values()):
            raise ValueError('Unknown prior usage/cost. Reconcile before continuing; no automatic retry.')
        spent = sum(r['estimated_cost_usd'] for r in finished.values())
        issued = len(starts)
        for taskrow in plan['tasks']:
            for mid in plan['models']:
                request_id = digest([plan['plan_sha256'], taskrow['task_id'], mid])
                if request_id in finished:
                    continue
                allowance = models.estimate(mid, taskrow['image_count'], plan['max_output_tokens'])
                if issued >= max_requests or spent + allowance > max_cost_usd:
                    return {'issued_total': issued, 'known_cost_usd': spent, 'stop': 'cumulative_limit', 'remaining': plan['requests'] - issued}
                append(ledger, {'event': 'started', 'request_id': request_id, 'task_id': taskrow['task_id'], 'model_id': mid})
                issued += 1
                record = models.run(catalog.get(taskrow['task_id']), configured[mid], plan['max_output_tokens'])
                record.update(comparison_plan_sha256=plan['plan_sha256'], comparison_scope=taskrow['scope'], stratum=taskrow['stratum'],
                              dataset_revision=catalog.folder.name, request_id=request_id)
                append(ledger, {'event': 'finished', 'request_id': request_id, 'record': record})
                finished[request_id] = record
                print(json.dumps({'task_id': record['task_id'], 'model_id': mid, 'status': record['status']}), flush=True)
                if record['estimated_cost_usd'] is None:
                    return {'issued_total': issued, 'known_cost_usd': spent, 'stop': 'unknown_cost', 'remaining': plan['requests'] - issued}
                spent += record['estimated_cost_usd']
        return {'issued_total': issued, 'known_cost_usd': spent, 'stop': 'complete', 'remaining': 0}


def report(plan, output):
    rows = [e['record'] for e in events(Path(output) / 'events.jsonl') if e['event'] == 'finished']
    if any(r.get('comparison_plan_sha256') != plan['plan_sha256'] or r.get('source') != 'actual_model_evaluation' for r in rows):
        raise ValueError('Report ledger contains another plan or non-actual records.')
    def metrics(rs):
        done = [r for r in rs if r['status'] == 'completed' and r.get('diagnostics')]
        n = len(rs)
        fields = [r['diagnostics']['normalized']['field_accuracy'] for r in done if r['diagnostics']['normalized'].get('field_accuracy') is not None]
        faults = [r['diagnostics']['canonical_fault_metrics'] for r in done if 'canonical_fault_metrics' in r['diagnostics']]
        tp = sum(f['true_positives'] for f in faults); fp = sum(f['false_positives'] for f in faults); fn = sum(f['false_negatives'] for f in faults)
        fault_summary = {'scored_records': len(faults), 'true_positives': tp, 'false_positives': fp, 'false_negatives': fn,
                         'precision': tp / (tp + fp) if tp + fp else None, 'recall': tp / (tp + fn) if tp + fn else None,
                         'f1': 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None}
        frames = [flag for r in done for metric in r['diagnostics'].get('temporal_metrics', {}).values() for flag in metric.get('frame_results', [])]
        return {'attempted': n, 'completed': len(done), 'strict_correct': sum(r['diagnostics']['strict']['correct'] for r in done),
                'strict_accuracy_of_attempted': sum(r['diagnostics']['strict']['correct'] for r in done) / n if n else None,
                'normalized_accuracy_of_attempted': sum(r['diagnostics']['normalized']['correct'] for r in done) / n if n else None,
                'format_mismatches': sum(r['diagnostics']['format_normalized'] for r in done),
                'response_status_counts': dict(Counter(r['status'] for r in rs)),
                'failure_categories': dict(Counter(r.get('error_category',r.get('error_type','unspecified')) for r in rs if r['status']=='api_error')),
                'strict_accuracy_of_completed': sum(r['diagnostics']['strict']['correct'] for r in done)/len(done) if done else None,
                'incorrect_completed_predictions': sum(not r['diagnostics']['strict']['correct'] for r in done),
                'mean_answer_field_accuracy': sum(fields) / len(fields) if fields else None,
                'fault_metrics': fault_summary, 'temporal_frame_accuracy': sum(frames) / len(frames) if frames else None,
                'temporal_frames_scored': len(frames),
                'known_cost_usd': round(sum(r.get('estimated_cost_usd') or 0 for r in rs), 9),
                'unknown_cost_records': sum(r.get('estimated_cost_usd') is None for r in rs),
                'mean_latency_seconds': sum(r['latency_seconds'] for r in rs) / n if n else None,
                'task_diagnostics': [{'task_id': r['task_id'], 'diagnostics': r.get('diagnostics'), 'status': r['status']} for r in rs]}
    balanced = [r for r in rows if r['comparison_scope'] == 'balanced_40']
    result = {'schema': 'aag.comparison-findings.v1', 'status': 'actual_results' if rows else 'awaiting_authorized_execution',
              'plan_sha256': plan['plan_sha256'], 'per_model': {m: metrics([r for r in balanced if r['model_id'] == m]) for m in plan['models']},
              'per_capability': {s: {m: metrics([r for r in balanced if r['model_id'] == m and r['stratum'] == s]) for m in plan['models']} for s in sorted({t['stratum'] for t in plan['tasks'] if t['scope'] == 'balanced_40'})},
              'demonstration': {m: metrics([r for r in rows if r['comparison_scope'] == 'demonstration_only' and r['model_id'] == m]) for m in plan['models']},
              'shared_image_groups': plan['shared_image_groups'], 'interpretation': plan['interpretation'],
              'manual_findings': {k: 'Not assessed; requires actual responses and original evidence review.' for k in ['physical_vs_virtual', 'correct_vs_misleading_AR', 'geometry_alignment', 'optical_uncertainty', 'multi_image', 'temporal', 'false_positives', 'missed_faults', 'causal_error_analysis']}}
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['preview', 'execute', 'report'])
    p.add_argument('--models', nargs='+', default=['openai:gpt-5.4-mini', 'gemini:gemini-3.8-flash'])
    p.add_argument('--plan', type=Path, default=ROOT / 'Evaluation/comparison_40_plus_proof_02.json')
    p.add_argument('--output', type=Path, default=ROOT / 'Results/comparisons/comparison_02')
    p.add_argument('--max-output-tokens', type=int, default=2000)
    p.add_argument('--authorize-paid', action='store_true')
    p.add_argument('--max-requests', type=int, default=0)
    p.add_argument('--max-cost-usd', type=float, default=0)
    args = p.parse_args(); catalog = Catalog()
    if args.action == 'preview':
        plan = build(catalog, args.models, args.max_output_tokens)
        if args.plan.exists() and read(args.plan) != plan:
            raise ValueError('Existing plan differs. Choose a new --plan revision.')
        args.plan.parent.mkdir(parents=True, exist_ok=True); args.plan.write_text(json.dumps(plan, indent=2), encoding='utf-8')
        print(json.dumps({k: plan[k] for k in ['status', 'models', 'requests', 'balanced_tasks', 'demonstration_tasks', 'planning_estimate_usd', 'estimate_assumptions', 'plan_sha256']}, indent=2))
    else:
        plan = read(args.plan); check_plan(plan, catalog)
        if args.action == 'execute':
            if args.models != plan['models']:
                raise ValueError('Execution --models must exactly match the approved plan.')
            print(json.dumps(execute(plan, catalog, args.output, authorize_paid=args.authorize_paid, max_requests=args.max_requests, max_cost_usd=args.max_cost_usd), indent=2))
        result = report(plan, args.output)
        # Report may be prepared without creating an execution ledger.
        target = ROOT / 'Reports/comparison_findings_02.json'
        target.write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(str(target))


if __name__ == '__main__':
    main()
