"""Explicit expected distribution counts; original development catalog stays 138."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'Dataset/publication_policy.json'
POLICY=json.loads(path.read_text()) if path.exists() else {}
EXPECTED_TASKS=POLICY.get('eligible_tasks',138)
EXPECTED_IMAGES=POLICY.get('eligible_images',144)
EXPECTED_CHECKS=POLICY.get('offline_checks',302)
EXPECTED_THUMBNAILS=POLICY.get('active_thumbnails',120)
