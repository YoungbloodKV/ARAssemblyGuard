# Runnable demonstration and recording guide

Revision 02 update: see [multi-model comparison and current execution instructions](COMPARATIVE_EVALUATION_02.md). Historical pilot results below remain unchanged; no comparative paid run has been executed.

## Five-minute offline judge path

Run `DEMO.bat`. The nine-stop guide starts with matched no-AR/correct/incorrect AR and progresses through a real model success, target-identification failure, ghost over missing hardware, mechanical virtual assembly, PCB faults, multi-view evidence, a timestamped saved response and format normalization. Use Next/Previous, Pause/Resume, Restart and Exit. Autoplay is optional at 25 seconds per stop.

Compare images and zoom to original pixels. Reveal the independent reference. Saved responses are labelled as saved evaluations; stops without evaluated predictions explicitly say so. Click Validate benchmark to execute checks and inspect passed/failed results. Open History to confirm six actual model runs and known/unknown costs.

## Genuine end-to-end recording sequence

1. On a UE 5.6.1 workstation, save/close existing editor work. Run `GENERATE.bat plan --environment industrial --count 1 --seed 20261206 --ar rotated` and show the planned configuration.
2. Run the same command with `run` instead of `plan`, supplying `--ue-root`. Keep Unreal open and unminimized. Record the real scene preparation and asynchronous capture progress. Do not present cached frames as fresh generation.
3. Show the new run's `runtime/execution.json`, actual `records`, candidate `model_inputs.json` and independently calculated `ground_truth`.
4. Review all full-resolution evidence. Record any uncertainty. Fill the hash-bound review with the actual reviewer and notes. Run `GENERATE.bat publish --request <printed-request-path>` only if every task is answerable.
5. Restart START/STOP and select the newly imported task in Explore. Its evidence and reference should match the export.
6. Switch to the guided demo's OPT_012 or History and explicitly say “saved GPT-5.4 mini evaluation.” Show reference verification and normalized/strict scoring.
7. Run Validate benchmark and show the report; explain the small pilot's limits.

No video was fabricated or generated. A screen-recording file is not included; this is the actual runnable workflow and recording script. New live model requests require separate paid authorization. A cached resume demonstration must say “resuming verified completed captures,” not “new rendering.”

## Submission-slide content map

The official 11-slide template was not found; do not substitute a fabricated official template. Suggested content for the supplied template when obtained:

1. Project and Track 2 objective.
2. Physical/virtual inspection problem.
3. Two execution modes and architecture.
4. Environment and capability coverage.
5. Seeded factory and independent controls.
6. Ground truth and visual validation gate.
7. Dataset counts and exclusions.
8. Six actual model findings and separate scores.
9. Reproducibility, mutation tests and limitations.
10. Live/offline demonstration and deployment.
11. Contribution, future evaluation and declarations.
