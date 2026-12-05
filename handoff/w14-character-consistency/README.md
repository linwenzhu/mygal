# W14 · Character consistency minimal asset pack (sanitized evidence)

Fixed test character S0_TEST_B; non-production; all assets `test_only: true`, `license_status: pending`. Color sprites, raw 792x1408 outputs and Ren'Py screenshots stay local (paths in `manifest.yaml` under `local_only`); this repo holds metadata, metrics, logs, masks, silhouettes and reproducible scripts.

## What was reused (no regeneration)

W14-A required reuse of W13 native outputs before generating anything new. All four pack assets were reused from W13 and verified present by size/SHA256:

| Asset | Source (W13) | Provenance | Quality |
|---|---|---|---|
| W14_B_NEUTRAL_500x760 | `B_clothed` natural | VNCCS native Emotions on clothed VNCCS base | generated |
| W14_B_SMILE_500x760 | `B_clothed` smile | same base/pose/outfit | generated |
| W14_B_ANGRY_500x760 | `B_clothed` angry | same base/pose/outfit | generated |
| W14_B_POSE_HIP_500x760 | QI2 Additional Poses output | static pose reference (not Pose Studio); bottom/center aligned | partial |

No new generation was needed: the pack already covers same-outfit neutral + two expression differentials + one different pose (4 assets, W14-A target 4-5).

## Standardization (W14-B)

- Canvas 500x760 RGBA, bottom-center anchored.
- Expression group shares one base and pose; frozen face-edit mask `masks/W14_frozen_face_edit_mask_500x760.png` (sha256 `e2bcee42...`, coverage 0.1291) is recorded.
- Metrics (`metrics/W14_metrics.json`):
  - smile / angry: changed outside frozen mask **0.0000%** (target <= 0.1%), alpha diff **0**, bbox/anchor offsets **0**.
  - pose: aligned by translate (20, -4); residual bottom **0 px**, horizontal center **-0.5 px** (target <= 2 px).
- Objective position metrics are not an identity/aesthetic proof; author review remains required.

## Ren'Py scene (W14-C)

Independent temporary project (`work/w14-experiment/renpy/w14_scene`, runtime structure from Ren'Py 8.6.2 SDK; production game untouched). Sequence: neutral -> smile -> angry -> neutral -> different pose -> neutral, fixed room background and standing transform, automatic screenshots.

Frame check (`logs/W14_renpy_frames.json`):
- sprite bbox is identical `[631,99,975,871]` for neutral/smile/angry and both return-to-neutral frames -> **no whole-body jumping**;
- neutral at start vs return-to-neutral after expressions and after pose: **pixel identical (0 diff px)**;
- pose frame bbox `[695,86,911,871]`: bottom matches (871), horizontal center matches (803);
- no head/feet clipping (bbox inside 1600x900 canvas).

Local previews: `work/w14-experiment/previews/W14_renpy_switch_contact_sheet.png`, `W14_renpy_full_sequence_sheet.png`, `W14_switch.gif`.

## Repro

```
# metrics (Python venv with numpy/Pillow)
F:\MyGal-AI\work\venv\Scripts\python.exe scripts\w14_metrics_v2.py

# Ren'Py scene (SDK console python; quits automatically after screenshots)
F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\lib\py3-windows-x86_64\python.exe ^
  F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\renpy.py ^
  F:\MyGal-AI\work\w14-experiment\renpy\w14_scene
```

## Environment

RTX 3060 Laptop 6GB, driver 561.09 (CUDA 12.6). No driver/CUDA/torch change this round; no new large download. Reused W13 outputs, no W13 temporary kernel fallback needed for the export/metrics/Ren'Py steps.

## Checksums

`checksums.sha256` covers every file in this directory (self-verified 0 mismatch).
