"""Container readiness: require the validated catalog, not just an HTTP listener."""
import json
import sys
from urllib.request import urlopen
from Backend.dataset_contract import EXPECTED_TASKS


def verify(payload):
    return (payload.get('status') == 'ok'
            and payload.get('application') == 'ARAssemblyGuard Studio'
            and isinstance(payload.get('tasks'), int)
            and payload['tasks'] == EXPECTED_TASKS
            and payload.get('warnings') == [])


def main():
    try:
        with urlopen('http://127.0.0.1:8000/api/health', timeout=3) as response:
            return 0 if verify(json.load(response)) else 1
    except Exception:
        return 1


if __name__ == '__main__':
    sys.exit(main())
