# editonny-fork (BF Labs)

A fork of [soumatheusgomes/editonny](https://github.com/soumatheusgomes/editonny) (MIT). Work lives on branch `fast`; `main` follows upstream. It turns **raw phone footage + a brief** into a **premium vertical video** (Reels/TikTok/Shorts, 9:16), keeping everything editonny guarantees (cuts measured on the speech, faithful captions, nothing added without a request, the user approves each step, the export is verified), and adds:

- **speed** (hardware encode on Mac, Groq transcription, timing log);
- **brand setup** (interview → brand files that every video reads);
- a **premium motion library** (11 beat types, brand colours, safe-zone rules);
- the **approval process** refined on real client videos (stills → render → preview → gate → export).

The repo holds the **framework only**. Client data (footage, logos, keys, exports) stays in each video project; `examples/supergeeks/` is a complete, approved reference of what a finished brand looks like.

## Start a new video project (about 5 minutes)

```bash
git clone https://github.com/BFLabsAI/editonny-fork.git && cd editonny-fork && git checkout fast
uv sync --locked --directory skills/editonny/engine
scripts/new_video_project.sh ~/Videos/new-company --hyperframes
scripts/benchmark_machine.sh        # optional: how fast is this machine? (see "Mac vs Linux VPS")
```

1. Put the Groq key in `~/Videos/new-company/.env` (`GROQ_API_KEY=...`, never committed).
2. Drop the raw clips in `~/Videos/new-company/00-brutos-<client>/`.
3. Open Claude Code in `~/Videos/new-company/` and paste the prompt from [docs/PROMPT-NOVO-PROJETO.md](docs/PROMPT-NOVO-PROJETO.md).

## What the agent asks first, and what it generates

**First (once per brand), if the project has no `MOTION.md` + `video-design-system.yaml`:**
1. `brand-setup`, only if the brand has a website: asks for **the URL**, reads the site's real CSS and writes `design/brand-design-system.md` (fonts, weights, colours, radii, shadows, easings, counted from the CSS).
2. `brand-intake` (always), two batches:
   - *Batch 1:* brand name + what it does · who watches · what is promoted and the real link · the first-second feeling (calm, premium, playful, urgent, technical, warm, bold) · where it is published and which aspect ratios.
   - *Batch 2:* colours (hex), fonts, **logo files** · 3–5 **reference frames** (`examples/`) · caption style · pace · music/SFX taste · b-roll rules and rules about people · colour intent and transitions · **five things the videos must never do**. Anything unknown becomes `ASK ME`; it never guesses.
3. `visual-style-direction` only for brand films / series / multi-video campaigns.

It writes, in the project root: `brand.md`, `MOTION.md` (prose rules), `video-design-system.yaml` (machine contract with the same ids), `design/…`, and the read-first rule in `CLAUDE.md` and `AGENTS.md`. Logos need transparent backgrounds (it makes them if you only have JPG/PNG on white).

**Then, per video:** it inspects the clips you point at and shows a **settings card** (goal, clips and order, image, format, language, captions, cleanup, audio and music, visuals, review/delivery). Nothing is cut until you answer.

**After your OK**, with no further questions until a blocking defect:

| Step | Output (inside `01-generated-assets/<job>/`) |
|---|---|
| Transcribe (Groq, audio only) | `project/v001/edit/transcripts/*.json` |
| Cut: best take of each line, on the waveform | `edit/edl.json`, `edit/cut.mp4`, `edit/verify/cut_report.json` |
| Contact sheets of every b-roll take; b-roll windows | `project/assets/broll/br_*.mp4` (+ `plan.tsv`) |
| Motion plan from the measured words | `edit/motion_plan.json` → `compositions/scenes/mp-*.html` |
| Music bed under the voice | `assets/music/bed.m4a` |
| **Stills of every beat → you approve** | `snapshots*/contact-sheet*.jpg` |
| Full render (HyperFrames) + own 1 fps review | `renders/final-v*.mp4` |
| **Light preview (< 30 MB) → you approve that exact file** | `renders/preview-v*.mp4` |
| Quality gate (text in safe zone, loudness −14 LUFS, geometry, decode…) → export | `exports/*-final.mp4` |
| Publish | `03-final-output/<dd>:<mm>-<title>/…mp4` |

## What is in the repo

| Path | What |
|---|---|
| `skills/editonny/` | The editing skill (engine + router). The **router section at the top of `SKILL.md`** is the fork's entry point |
| `skills/editonny/presets/motion-pack/` | Premium motion library: `motion_pack.py`, beat types, system rules, banned devices, lessons learned |
| `skills/editonny/presets/presenter-broll.md` | The structure of a "presenter + b-roll" announcement |
| `skills/brand-setup`, `brand-intake`, `visual-style-direction` | Brand setup skills (adapted, MIT) |
| `scripts/video/` | `prepare_broll.py`, `build_music_bed.py`, `assemble_project.py` (see its README) |
| `scripts/new_video_project.sh` · `scripts/benchmark_machine.sh` · `skills/editonny/scripts/publish_final.py` | Project bootstrap · machine speed test · delivery to `03-final-output` |
| `examples/supergeeks/` | A complete approved brand (design system, MOTION.md, three motion plans). Use as a model, do not copy its colours |
| `docs/PLANO-EDITONNY-FORK.md` | Optimisation plan and its measured results |

## Engine changes (all pass upstream's test suites)

| Area | Change | Effect |
|---|---|---|
| Encode | VideoToolbox on macOS (calibrated by VMAF to x264 CRF 18); libx264/x265 elsewhere; `EDITONNY_ENCODER=software` forces it | ~5× faster on a Mac |
| Transcription | Groq `whisper-large-v3-turbo`; only 16 kHz mono audio leaves the machine; all local guards still run; local Whisper as fallback | 2 min of speech in ~4 s |
| Timing | `EDITONNY_TIMING=<file>.jsonl` logs seconds per helper | — |
| b-roll | `src_in` / `mediaStart` in-points | — |
| Native route | `palette` brand colours, music bed (`sounds[].type: "music"`), plate captions + keywords, end card without CTA | — |
| Quality gate | Text that is already in the footage (signs, shirts, boards) is told apart from our overlays | no false failures |

## Mac vs Linux VPS (what carries over)

| Piece | Mac (Apple Silicon) | Ubuntu VPS |
|---|---|---|
| Transcription | Groq (network) | **same speed** (network) |
| Video encode | hardware (VideoToolbox) | **software libx264/x265** — the fork switches by itself; slower per core; scales with vCPUs |
| HyperFrames render (headless Chrome) | 1 worker on 8 GB; GPU capture | auto workers with 24 GB (more parallel Chromes), but **no GPU capture** |
| OCR in the gate | Apple Vision | Tesseract (+ Portuguese data) |
| Local Whisper fallback | MLX | faster-whisper (CPU) |

Run `scripts/benchmark_machine.sh` on both machines and compare; it prints the encode times, which encoder the fork picks and a HyperFrames synthetic render time. On Ubuntu also run `python3 skills/editonny/scripts/editonny.py doctor` and follow `skills/editonny/references/setup.md` for the Chrome and Tesseract packages. An NVIDIA GPU would allow `h264_nvenc`, which is **not implemented** in the fork yet.

## Rules the agent follows (details in the router and the motion-pack README)

- Never modify raw footage. Never commit `.env` or client files.
- Settings card first; wait for an explicit reply. Stills approved before any render. Preview of the exact file approved before export. A changed file needs a new OK.
- Safe zone on 1080×1920: text inside x 140–940, y 170–1632; never over a face.
- 8 GB machines: at most 2 heavy processes at a time; render one video at a time.

## Keeping up with upstream

```bash
git fetch upstream && git checkout main && git merge --ff-only upstream/main && git checkout fast && git rebase main
```

(`git remote add upstream https://github.com/soumatheusgomes/editonny.git` once.) Run the unit and integration tests before using it on a job.
