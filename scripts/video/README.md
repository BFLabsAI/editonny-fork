# scripts/video — the repeatable parts of the pipeline

Used between the cut and the render. Each script has `--help` and runs on macOS or Linux (VideoToolbox is used only on macOS).

| Script | Does |
|---|---|
| `prepare_broll.py` | `plan.tsv` (take · in-point · block start · block end) → upright 1080×1920 clips `br_<take>.mp4` |
| `build_music_bed.py` | Track → AAC bed ≈ 8 dB under the voice, swelling after the last word, exact video length |
| `assemble_project.py` | Writes `project.json`: brand palette (from `video-design-system.yaml`), plate captions + keywords, corrections, evidence blocks, **punch-in cut on every return to the speaker**, music, end hold |

After `assemble_project.py`: `presets/motion-pack/motion_pack.py` (scenes) → `build.py compose` → `build.py hf snapshot …` (stills for approval) → `build.py hf render`.

Run them from `skills/editonny/engine` with `uv run python ../../../scripts/video/<script>.py …` so PyYAML (used by `assemble_project.py`) is available.
