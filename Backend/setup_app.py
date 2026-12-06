"""Run explicitly through SETUP; uses the active Python to create an isolated venv."""
import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if sys.version_info<(3,10):raise SystemExit('Python 3.10 or newer is required. Install Python from python.org, then rerun SETUP.')
venv=root/'.venv-app';python=venv/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
if not python.exists():subprocess.check_call([sys.executable,'-m','venv',str(venv)])
subprocess.check_call([str(python),'-m','pip','install','-r',str(root/'requirements.txt')])
print('Setup complete. Run START.bat or DEMO.bat. API keys are optional.')
