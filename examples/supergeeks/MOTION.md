# MOTION — SuperGeeks (vídeos para colégios parceiros)

Read in full before editing or animating. Machine twin: `video-design-system.yaml` (same ids). Sources: CSS of supergeeks.com.br (`01-generated-assets/design/brand-design-system.md`), logo files, user's site prints. The reference video only defines the **structure** (her speech underneath + b-roll of the kids), not the look.

Master look: **"Geek energy, premium finish"** — clean white/navy base, one confident red, fast purposeful motion, and a short RGB-glitch accent that comes from the brand's own banner. Interactive and dynamic, never messy.

## [colors]
- `color-red` #ED2124 — the brand colour: the brand word, keyword plates, progress lines, end card. Max ~15% of frame area.
- `color-red-dark` #E21216 — pressed/shadow side of red elements.
- `color-navy` #1B212F — dark text on light plates, dark end-card background.
- `color-white` #FFFFFF — caption text, light plates.
- `color-blue` #428CE8 — secondary accent only (info chips, the "In-School" tag); never competes with red in the same element.
- `color-caption-highlight` #FFFC00 — the spoken keyword in captions (CSS glitch yellow; readable on any footage).
- `color-glitch-cyan` #00FFFC / `color-glitch-magenta` #FC00FF — only as the 2–4 frame RGB-split offset on glitch moments.
- `color-success` #2BC016 — check marks in lists.

## [typography]
- `type-display` Montserrat 900, sentence case or UPPER for 1–3 word punches; 120–170 px at 1080 w; tracking 0; line-height 1.0.
- `type-caption` Montserrat 800, as spoken, 64–72 px at 1080 w, white with soft dark shadow (0 4px 12px rgba(0,0,0,.45)) + 3 px navy outline.
- `type-label` Montserrat 700, 40–48 px, for chips and lower thirds.
- `type-support` Nunito 700 (fallback Montserrat 600) for small supporting lines only.
- Brand word "SuperGeeks" always in red when typed; the logo itself is never retyped.

## [motion]
- Frame rate: source (29.97 / 60). Easing: `ease-primary` = ease-in-out (CSS ×190) for moves; `ease-pop` = fast ease-out with ≤8% overshoot for text pops; `ease-loop` = linear, only for ambient loops.
- Timing: enter 200–300 ms (CSS .2s/.3s), hold until the idea is spoken + 0.4 s, exit 150–200 ms. Kinetic words land on the measured word (may anticipate ≤ 0.15 s).
- Talking-head shots get a slow push-in 3–6% per shot or a quick 8–12% punch-in on emphasis words (max one punch per sentence).
- Handmade: none. Feels digital/geek, not hand-drawn.

## [texture]
Clean digital finish. Optional subtle scanline/matrix accent only on the glitch moments; no film grain, no VHS on her.

## [captions]
`cap-sg` (revised 2026-11-18 after client feedback "legenda grossa por cima de pessoas"): Montserrat 800, 52 px, white, on a translucent navy plate sized to the text (rgba(17,22,34,.42)), no thick outline; fixed row at y ≈ 1240–1310 (below faces, above the Instagram UI); 2–3 words; keyword in `color-caption-highlight`. Hidden while a kinetic title shows the same words.

## [motion_system]
One system, not decorations: a cyan signal rail that reveals a word and becomes its red underline; inspection corners that lock onto a real object in the footage; Montserrat 900 titles with one red word; Mono labels typed in. Every beat changes state (scan, lock, assemble, roll, count, validate, fragments) and no two beats use the same device. Titles land and hold still; exits shorter than entrances; `expo.out` arrivals, no bounce. Never over a face. One signature moment per video (logo assembling on the end card). No permanent HUD, no lower-third cards. Reference implementation (approved v3): `01-generated-assets/miguel-couto/sg_scenes_v3.py` (fork copy: `examples/supergeeks/legacy/scenes/sg_scenes.py`).
Client-approved v3 beats: punch-in cut on a strong word whenever we return to the presenter; creativity = bulb drawing on and lighting up with hand-drawn doodles; technology = cyan circuit traces into a chip + robot + </>; 100% = counter + 10 lighting segments + red underline (never a ring gauge — client rejected it); inovação = light-beam reveal with prism fill and particle burst, placed low; transition to the end = starry iris from the centre (no warp streaks — rejected); end card = space (nebulae, stars, planet with ring, orbit with icons around the SuperGeeks logo, × , school logo, UNIVERSO MAKER) — client: "excelente".

## [safe_areas]
Instagram Reels 1080×1920: keep text inside x 140–940, y 230–1530 (editonny default guidance; verify against the current app UI before claiming).

## [deliverables]
`out-9x16` 1080×1920 for Reels — the only format (typed).

## [rhythm]
Fast: average shot 1.5–3 s, b-roll cutaways 1.5–3.5 s; pauses over 0.25 s are removed unless intentional; hold 0.6–1.0 s after a reveal; open on her face for 2–3 s; never a static shot over 4 s without a motion beat.

## [audio]
Voice normalised to −14 LUFS, true peak ≤ −1 dBTP. Music is part of the standing SuperGeeks request (typed): **kids music with an upbeat, techy beat**, clearly audible — about 8 dB under the voice (client: "não vi música" at −13 dB), intro/outro swells only where she is not speaking; licensed/CC0 tracks only, choice confirmed per video. SFX: soft whooshes/pops on motion beats only if requested.

## [broll]
Sources: the client folder's takes only (school-supplied). Cover 35–55% of screen time; 1.5–3.5 s each; matched to what she says. People: kids shown in positive, active moments; no close-up on a crying/upset child; footage use authorised by the schools (typed).

## [color]
Natural, true-to-source. Grading only on request (never automatic); no HDR→SDR conversion unless asked.

## [transitions]
Allowed: hard cut (default), punch-in cut, quick zoom-through (`transition-zoom`), short RGB-glitch (`transition-glitch`, ≤ 6 frames, max 3 per video), whip on b-roll changes. Forbidden: dissolves on speech, spins, page curls, film burn, flashes/strobe.

## [never]
- `never-1` Distort, recolour or retype the logo.
- `never-2` Show a child in an unflattering or distressing moment.
- `never-3` Cover her face or a child's face with text/graphics.
- `never-4` Flash/strobe above 3 per second.
- `never-5` Let music or effects compete with her voice (music always ducked; SFX only when asked).

## [scenes]
Catalog picks that fit this system (apply only when the brief/edit calls for them): `text-pop`, `text-spring`, `text-impact`, `text-red-word`, `text-chromatic`, `text-color-glitch`, `text-typewriter` (code feel), `completed-checklist` / `glass-list` (skills list), `pointer-underline`, `pointer-highlighter`, `transition-glitch`, `transition-zoom`, `entrance-zoom-one`, `call-to-action`. Custom: logo intro and end card "SuperGeeks × <colégio>" (no CTA). School logo background: Angelus any; Miguel Couto dark (navy) only; Múltiplos Educar light (white) only.

## [example]
Announcement, 50 s:
1. 0.0–0.8 s — logo icon pops in centre over a red wipe, glitch 3 frames, wipes to her.
2. 0.8–3.0 s — her on camera, push-in; kinetic "NOVIDADE" in Montserrat 900 above her head, red plate.
3. 3–6 s — b-roll: kids building, 2 quick cuts on word beats; captions keep running.
4. 6–12 s — her: "SuperGeeks" lands as red word + logo icon chip; lower third "Curso Maker · 2º ao 5º ano" in navy/white.
5. 12–22 s — b-roll montage on "criando projetos reais", zoom-through transition once.
6. 22–30 s — skills list (raciocínio lógico · foco · pensamento crítico) ticks in one by one with green checks, synced to speech.
7. 30–42 s — her + b-roll alternating every 2–3 s; one punch-in on "inovação".
8. 42–50 s — end card on navy: SuperGeeks horizontal logo (on-dark) × school name, "Bem-vindos ao Universo Maker", hold 1.5 s.

## [direction]
Deep visual direction not run (day-to-day project).

## Open questions (ASK ME)
Confirm the five "never" rules · pick the music track per video.
