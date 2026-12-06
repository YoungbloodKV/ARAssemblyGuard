# Local Unreal generation project

Run from this directory with your licensed UE 5.6.1 installation. Install requirements.txt in a local Python environment, then run `python Scripts/task_factory.py plan --environment industrial --count 1 --seed 20261204 --ar misaligned`. Use `run` with `--ue-root YOUR_ENGINE_ROOT` for genuine new rendering; review every candidate before `publish`. No cloud GPU is required. See Documentation/UNREAL_GENERATION.md.

The 55 measured factory asset dependencies and all available project Python source are included. No C++ Source directory existed in the supplied checkpoint; none was removed. Engine files and raw Fab meshes are omitted. Historical external-asset workflows require separate licensed assets and must not publish restricted Electrical Wire evidence. This source project does not include the hosted benchmark; copy a newly reviewed import and merge its registry entry into the separate app when authorized.
