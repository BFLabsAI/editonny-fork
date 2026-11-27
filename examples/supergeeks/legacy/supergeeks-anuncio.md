> Historical note from the first SuperGeeks videos. The generic version of this preset is `skills/editonny/presets/presenter-broll.md`.

# Preset: SuperGeeks school-partnership announcement (9:16, premium)

Load only when the router picks this preset. Visual values (colours, fonts, caption look, safe areas, rhythm) come from the project's `MOTION.md` / `video-design-system.yaml`; this file sets structure and method, never the look.

## Footage model
- Each client folder (`00-brutos-*/<client>/`) has **one main clip with her complete speech** (usually the longest; may contain retakes, countdowns and off-camera chatter) and many **takes**: kids building maker projects, classrooms, corridors, extra presenter shots.
- The voice of the main clip runs under the whole video. Takes are cutaways over it; their own audio is muted unless asked.
- Confirm the main clip in the settings card (show the duration-ranked candidates), never assume silently.

## Cut (speech first)
1. Transcribe the main clip (Groq, audio only; local fallback). Vocabulary prompt: `SuperGeeks, Maker`, the school name, grade names (Infantil 4, 2º ao 5º ano).
2. The main clip usually holds several attempts of the same script. For each sentence pick the **last complete, fluent take**, cut on the waveform, drop countdowns ("1, 2, 3, valendo"), questions to the crew and discussion. Never join two attempts mid-sentence unless the join is clean on the waveform and keeps the meaning.
3. Target 40–60 s unless the brief says otherwise. Confirm the final script order in the card when the clip has alternative versions of a line (e.g. a different grade range): ask which version is correct.

## B-roll (takes over the voice)
- Contact-sheet every take (1 frame / 2 s) and log: what happens, best 2–4 s window (`src_in`), faces/kids visible, motion quality, rotation.
- Cover roughly 35–55 % of screen time with takes. Open and close on her (hook and sign-off on camera); keep the first 2–3 s on her face.
- Place a take where the speech names it ("criando projetos reais" → kids building; "raciocínio lógico" → a kid solving). Each take 1.5–3.5 s; hard cuts on word boundaries; no take reused unless the footage runs out.
- Implement as `inserts` (`type: full`, `src`, `src_in`, `start`, `end`, `sfx: none`) in `edit_data.json`; inserts are video-only, her voice continues.
- Prefer steady, well-exposed windows; skip shaky or blurry seconds. Never show a child in an unflattering or distressing moment.

## Premium motion layer
Build it with the brand-agnostic [motion pack](motion-pack/README.md); the approved SuperGeeks plan is `examples/supergeeks/motion_plan.miguel-couto.json` in the repo root.

### Original notes (standing request: interactive, dynamic, lettering — an upsell piece)
The user asked (2026-11-18) for every SuperGeeks video to be highly interactive: dynamic cuts, movement, motion and lettering. Propose this full layer in the card by default (still listed so it is accepted), following MOTION.md [example] and [scenes]. Music/SFX remain a separate ⚠️ question.
- **Logo intro / end card:** SuperGeeks logo (`00-brutos-*/design-assets/`), clean animated reveal ≤1.2 s, end card "SuperGeeks + <school>" held ≥1.5 s. Logos are never distorted or recoloured.
- **Kinetic keywords:** 3–5 key phrases (e.g. "100% prática", "raciocínio lógico · foco · pensamento crítico") as animated type, one idea at a time, aligned to the measured word (may anticipate ≤0.15 s).
- **Lower third:** name/role or school name once, early.
- **Subtle camera life on talking-head shots:** slow push-in 3–6 % per shot, never on b-roll that already moves.
- Use catalog scenes (`editonny.py catalog`) before building custom ones. Max one decorative motion on screen at a time; captions stay readable.
- Music/SFX: **off unless the brief asks** (editonny rule). If the brief says premium/energetic, put "music?" as a ⚠️ choice in the card instead of adding it.

## Captions
Faithful, 2–3 words per group, keyword highlight per `MOTION.md` [captions]; kept clear of faces and of kinetic text.

## Delivery
`exports/` in the job, then `scripts/publish_final.py` into `03-final-output/<dd>:<mm>-<client-slug>/` with the MP4 (and SRT if requested).
