# Reproducibility and manual corrections

The generated December 4 proof uses seed 20261204 and immutable run ID `gen_31647d80ffaaf900`. Its three original captures show no AR, registered A07 geometry and a seeded displacement. Measured position error is 35.82316155928914 cm in the incorrect view; scale and orientation errors are zero. The ghost is cloned from 21 actual A07 mesh actors. The final isolated level contains 2,202 actors; the base setup's earlier count of 1,590 precedes virtual/extension construction.

The editor audit applies the identical plan twice and compares actual physical, virtual, optical and camera records plus calculated answers. A second seed, 20261205, changes actual background and virtual positions. Directional lighting leaves measured physical state unchanged. Baseline reset and save succeed. These are scene-state checks, not claims of bit-identical rendering. Full results: `Evidence/Factory/runtime/reproducibility.json` in the package, or the generated run's `runtime/reproducibility.json` in the workspace.

Corrections made during integration:

1. Legacy scalar/list answer contracts were adapted explicitly without editing original references.
2. Controlled wrapper normalization and two documented fault aliases were added as separate diagnostics; strict scores remain intact.
3. Windows virtual-environment redirector PID differed from actual server PID. The launcher now records the live server PID only after its random instance token matches, and STOP verifies both.
4. Initial Unreal nested command-line quoting failed to dispatch the bootstrap. The first proof was run through the editor console; the corrected launcher is separately checked with cached resume.
5. Three ambiguous AR4 tasks remain excluded. No reference was changed to accept an uncertain image or model error.
6. No decorative homepage photograph was supplied. A gradient fallback is used, and no external photograph licence is invented.

## Historic M_Surface exception

`Content/ARAssemblyGuard/Stage5A/Materials/M_Surface.uasset` changed before the earlier resumed checkpoint, during the observed November 28 editor shutdown save.

- Initial SHA-256: `3cad7bbfd0a0fd9d3ce1c176997c17772fa446b670f5adcb8872a09474ccd7b5`
- Resumed/current SHA-256: `d4507de474bef470f081d568a167d97740544d2d775bcdc910cd3e14b235838a`
- Evidence: `Saved/Logs/ARAssemblyGuard-backup-2026.11.28-23.49.38.log`, lines 12225–12228; observed save 2026-11-28 23:49:30 UTC.

The cause is not proven. Automatic spline-material usage is a possible explanation, not an established fact. The resumed version was preserved rather than silently restored. Subsequent preservation checks use that acknowledged version. The December 4 generation and post-audit checks verify 1,242 protected files, including the original canonical data, unchanged.
