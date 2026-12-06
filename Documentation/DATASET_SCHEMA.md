# Dataset schema and evidence isolation

The active canonical folder is `Dataset/Unified/Stage7_AR_Revision_04`. `manifest.json` contains opaque task IDs, ordered image associations, ground-truth paths, provenance and image SHA-256 hashes. `model_inputs.json` contains only task IDs, opaque image paths, questions, fictional rules, response instructions and timestamps when recorded. There is no reference-answer field in model inputs.

Ground truth lives in `ground_truth/<opaque_id>.json`. Original legacy records remain unchanged. AR4 and generated records include measured physical and virtual geometry, intended scope, reference derivation, camera state, material/visibility state, generation seed/configuration and visual review. Fields absent in older records remain null/unrecorded; the application does not invent environment, difficulty or AR taxonomy.

The studio maps legacy scalar/list answers to an explicit `answer` object for its JSON response contract, while retaining the original reference. `Backend/catalog.py` validates image association and integrity before exposing records. Reviewed generated revisions are registered separately in `Dataset/imports.json`, with manifest and ground-truth hashes.

Provider evidence uses a strict allowlist: question, necessary rules, response format, timestamps and image bytes. Internal IDs/family labels, hidden state, seeds, reference answers, reviews and filenames are not included in the actual model request. Human researchers can explicitly reveal ground truth through the verification route. This is a local research application, not an adversarially isolated evaluation server for agents allowed to browse its reference endpoints.

The broad historic environment distribution contains inconsistent names and 36 records without an adapted environment. Statistics preserve those distinctions instead of relabeling them speculatively. Counts in `Reports/final_checkpoint.json` are calculated from the loaded catalog.
