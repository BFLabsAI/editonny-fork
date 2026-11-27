# Preset: presenter + b-roll announcement (9:16, premium)

For partner/school/brand announcements where **one person speaks the whole video** and **b-roll takes** cover about half of the screen time. This is the structure the SuperGeeks videos used (see `examples/supergeeks/`). Colours, fonts, caption look, safe areas and rhythm come from the project's `MOTION.md` / `video-design-system.yaml`; this file sets structure and method, never the look. Motion comes from the [motion pack](motion-pack/README.md).

## Footage model
- Each shoot has **one or more clips with the full speech** (often several attempts, countdowns, crew chatter) and many **takes** (people at work, the place, close-ups).
- Some clips may only carry **script audio** (phone with the script on screen, camera pointing at the floor): include them in the settings card as audio-only sources; their image is always covered by b-roll.
- The speaker's voice runs under the whole video. Takes are cutaways; their own audio is muted unless asked.
- Show the duration-ranked candidates in the settings card; never assume the main clip silently.

## Cut (speech first)
1. Transcribe every speech clip (Groq, audio only; local fallback; vocabulary prompt: brand, place names, product names). Two heavy processes at a time on an 8 GB machine.
2. For each sentence of the script pick the **last complete, fluent take**; cut on the waveform; drop countdowns, crew questions and discussion. Read the script from a phone clip if there is one. Never join two attempts mid-sentence unless the join is clean on the waveform and keeps the meaning.
3. 40–60 s unless the brief says otherwise. If the clips hold different versions of a line (e.g. a different age range), ask which one is correct.
4. Fix `EDGE-IN-SPEECH` flags by moving the start into a pause; fix level flags with `gain_db`; re-render the cut; run `verify_cut`, `audit_cut`, `face_layout`, `align_words`.

## B-roll
- One contact row per take (1 fps); log what happens, the best 2–4 s window, faces, motion quality.
- Cover 35–55 % of screen time. Open and close on the speaker. Place a take where the speech names it. Each cutaway 1.5–3.5 s; hard cuts on word boundaries; no take reused unless footage runs out.
- Write `assets/broll/plan.tsv` and run `scripts/video/prepare_broll.py`; `scripts/video/assemble_project.py` turns it into evidence blocks, plus a punch-in cut on every return to the speaker.
- Never show a child (or anyone) in an unflattering or distressing moment.

## Motion, captions, music, delivery
Follow the motion pack README (beats, safe zone, banned devices, approval loop), plate captions with brand keywords, a music bed built with `scripts/video/build_music_bed.py`, and `scripts/publish_final.py` into `03-final-output/<dd>:<mm>-<title>/`.
