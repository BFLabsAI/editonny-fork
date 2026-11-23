# editonny-fork (BF Labs)

This is a fork of [soumatheusgomes/editonny](https://github.com/soumatheusgomes/editonny) (MIT). Work happens on branch `fast`; `main` follows upstream. It turns a talking-head recording plus b-roll into a premium vertical video, with everything editonny guarantees:
- cuts measured on the speech;
- faithful captions;
- nothing added without a request;
- the user approves every step;
- the export is verified.

It adds speed, a brand setup, a reusable premium motion system and the approval process we refined with a real client (SuperGeeks × Colégio Miguel Couto, Nov 2026).

## What is in here

| Path | What |
|---|---|
| `skills/editonny/` | The editing skill (engine + router). Read the **editonny-fork router** at the top of `SKILL.md` first. |
| `skills/editonny/presets/motion-pack/` | **Premium motion library** (11 beat types), its system rules, banned devices and the approval workflow |
| `skills/editonny/presets/` | Preset index and the SuperGeeks announcement preset |
| `skills/brand-setup/` | Reads a brand's website CSS into a values-only design-system file |
| `skills/brand-intake/` | Interview + reference frames → `brand.md`, `MOTION.md`, `video-design-system.yaml`, CLAUDE.md/AGENTS.md read-first rule |
| `skills/visual-style-direction/` | Deep visual-direction mode for films and campaigns (merges into the same YAML) |
| `examples/supergeeks/` | A complete, client-approved brand: design system, MOTION.md (with rejected devices), the motion plan of the delivered video |
| `docs/PLANO-EDITONNY-FORK.md` | The optimisation plan and its execution status |

## Fork changes to the engine (all tested against upstream's suites)

| Area | Change | Result |
|---|---|---|
| Encode | VideoToolbox by default on macOS, calibrated by VMAF to x264 CRF 18; libx fallback with `EDITONNY_ENCODER=software` | ~6× faster |
| Transcription | Groq `whisper-large-v3-turbo` backend. Only 16 kHz mono audio leaves the Mac; all local guards still run; local Whisper fallback | 2-min clip in 3.7 s instead of 140 s |
| Timing | `EDITONNY_TIMING=<file>.jsonl` logs seconds per helper | — |
| b-roll | `src_in` (compose route) and `mediaStart` (native route) in-points | — |
| Native route | `palette` brand colours, music bed (`sounds[].type: "music"`), `captions.look: "plate"` + `fontSize` + `top` + `keywords`, end card without CTA, bigger co-brand logos | — |
| Quality gate | Footage text (wall signs, shirts, whiteboards) is told apart from our overlays; overlays still must sit in the safe zone | — |
| Delivery | `scripts/publish_final.py` → `<project>/03-final-output/<dd>:<mm>-<title>/` | — |

## Start a new video project (30 seconds)

```bash
git clone https://github.com/BFLabsAI/editonny-fork.git && cd editonny-fork && git checkout fast
uv sync --locked --directory skills/editonny/engine
scripts/new_video_project.sh ~/Videos/new-company --hyperframes
```

Put the Groq key in `~/Videos/new-company/.env`, drop the raw clips in `00-brutos-<client>/`, open Claude Code in that folder and say, for example: *"Edit the video of <client> with the editonny-fork repo. Follow FORK.md. Here is the brief: …"*.

The detailed setup below is what the script does.

## Setup on a new machine / for a new company

1. Clone the repo and switch to the `fast` branch.
2. Install system tools:
   ```bash
   brew install ffmpeg uv node
   ```
3. Install the engine's Python dependencies:
   ```bash
   uv sync --locked --directory skills/editonny/engine
   ```
4. Link the skills into the video project (or install with `install.py`). Example:
   ```bash
   mkdir -p <video-project>/.claude/skills && for s in editonny brand-setup brand-intake visual-style-direction; do ln -sfn "$PWD/skills/$s" "<video-project>/.claude/skills/$s"; done
   ```
5. Install the HyperFrames agent skills: `hyperframes`, `hyperframes-cli`, `hyperframes-registry` and `media-use`.
   ```bash
   npx hyperframes@0.8.179 skills
   ```
6. Put `GROQ_API_KEY=...` in a `.env` file in the video project root. Never commit it; `.env` is gitignored.
7. Run the diagnostic:
   ```bash
   python3 skills/editonny/scripts/editonny.py doctor
   ```

**Video project layout** (recommended):
- `00-brutos-<client>/<shoot>/` holds the raw footage and is never modified.
- `01-generated-assets/` holds every generated file.
- `03-final-output/<dd>:<mm>-<title>/` gets one folder per delivered video.

## The process (per brand, then per video)

1. **Brand setup, once per brand:**
   - run `brand-setup` if the brand has a site;
   - always run `brand-intake`;
   - this writes `MOTION.md` and `video-design-system.yaml`, plus logos with transparent backgrounds.
2. **Settings card**, as in editonny. It lists the selected clips (include clips that only carry script audio), music (always a confirmed choice) and the motion layer. Wait for an explicit OK.
3. **Transcribe** with Groq, at most 2 heavy processes at a time. Then cut the best take of each line on the waveform, verify the cut, run audit_cut, face_layout and align_words.
4. **Map the b-roll:** one contact row per take at 1 fps, then choose in-points and build evidence blocks. Phone/script footage under the voice must be 100% covered.
5. **Write `motion_plan.json`** with the beat library, add punch-in blocks on every return to the speaker, and add plate captions and the music bed.
6. **Approval loop:**
   1. send stills of every beat and get an OK;
   2. render once and do your own 1 fps review plus the gate;
   3. send a light preview of that exact file and get an OK;
   4. `workspace reference`, then the gate, `workspace export` and `publish_final.py`.

## Keeping up with upstream

```bash
git fetch upstream && git checkout main && git merge --ff-only upstream/main && git checkout fast && git rebase main
```

Then run the engine and unit test suites before using it on a job.
