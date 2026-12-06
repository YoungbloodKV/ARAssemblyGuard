import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from Backend import launcher

class LauncherEnvironmentTests(unittest.TestCase):
    def test_file_survives_new_shell_and_normalizes_model_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'private.env';path.write_text('OPENAI_API_KEY="fixture-one"\nOPENAI_MODEL=gpt-5.4-mini\nGEMINI_API_KEY=fixture-two\nGEMINI_MODEL=gemini-3.8-flash\nUNRELATED=ignored\n')
            with patch.dict(os.environ,{'AAG_CREDENTIALS_FILE':str(path),'OPENAI_MODELS':'stale'},clear=True):
                env=launcher.launch_environment()
            self.assertEqual(env['OPENAI_API_KEY'],'fixture-one');self.assertEqual(env['OPENAI_MODELS'],'gpt-5.4-mini')
            self.assertEqual(env['GEMINI_MODELS'],'gemini-3.8-flash');self.assertNotIn('UNRELATED',env)
            self.assertNotEqual(launcher.configuration_fingerprint(env,'nonce'),launcher.configuration_fingerprint({**env,'OPENAI_API_KEY':'changed'},'nonce'))
    def test_bad_quote_does_not_expose_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'private.env';path.write_text('OPENAI_API_KEY="private-fixture\n')
            with patch.dict(os.environ,{'AAG_CREDENTIALS_FILE':str(path)}):
                with self.assertRaises(RuntimeError) as e:launcher.launch_environment()
            self.assertNotIn('private-fixture',str(e.exception))
    def test_missing_file_preserves_explicit_environment(self):
        with patch.dict(os.environ,{'AAG_CREDENTIALS_FILE':'not-existing-env-file','OPENAI_API_KEY':'fixture','OPENAI_MODELS':'gpt-5.4-mini'}):
            self.assertEqual(launcher.launch_environment()['OPENAI_API_KEY'],'fixture')
