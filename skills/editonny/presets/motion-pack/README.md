# Premium motion pack (any brand)

The overlay system approved on SuperGeeks × Colégio Miguel Couto (2026-11-18), turned into a library. Colours come from the project's `video-design-system.yaml` (roles `accent`, `text-dark`, `caption-highlight`, `glitch`, `success`, `secondary`). Logos and fonts come from `motion_plan.json` → `brand`. What happens when comes from the per-video `motion_plan.json`.

```bash
python3 <EDITONNY>/presets/motion-pack/motion_pack.py --project <PROJECT> --plan <EDIT>/motion_plan.json --design-system <ROOT>/video-design-system.yaml
cd <PROJECT> && python3 build.py compose && python3 build.py hf snapshot --at <lock times> --no-end --describe false --output snapshots
```

## The system (non-negotiable)

- **One visual language:**
  - a signal rail reveals a word and becomes its accent underline;
  - inspection corners lock onto real objects;
  - display type with **one** accent word;
  - Mono labels are typed in.
- **Every beat changes state** (reveal, lock, assemble, roll, count, validate, draw, sweep). No two neighbouring beats use the same device.
- **Titles land and hold still.**
  - No floating, breathing or slow scale after landing.
  - Exits are shorter than entrances.
  - Arrivals use `expo.out`. UI never bounces.
- **Never over a face**, the speaker's or a child's. Text goes above the head or low over bodies and tables.
- **Safe zone on 1080×1920:**
  - every word inside x 140–940 and y 170–1632;
  - captions in a fixed row at y ≈ 1240–1310.
  - Check with the gate: a box outside fails.
- **Returning to the speaker:** always a **punch-in cut** on the strong word. Use two fullscreen blocks: zoom 1.0→1.03, then 1.14→1.18.
- **Banned (rejected by the client):**
  - ring/circle gauges;
  - warp-speed streaks;
  - a permanent HUD;
  - lower-third "PPT" cards;
  - pills duplicating a logo already visible in the footage;
  - thick outlined captions over people;
  - the same entrance on every title.

## Beat types (`motion_plan.json` → `beats[]`)

All times are seconds on the cut, except `at` inside a beat, which is seconds from the beat's start.

| type | use for | params |
|---|---|---|
| `scan_title` | hook word (first 0–3 s) | `text`, `label`, `size` (≤128 for 8 letters), `top` |
| `doodle_burst` | creativity / ideas | `tag`, `hand`, `bulb:[x,y]`, `tag_pos:[x,y]` (place away from faces) |
| `lock_tag` | point at an object in the footage | `box:[x,y,w,h]`, `tag`, `label`, `tag_pos` |
| `assemble` | two-word concept (course, product) | `words:[plain, accent]`, `label`, `top` |
| `roll_range` | ranges ("2º ao 5º ano") | `first`, `rolls[]`, `mid`, `label`, `unit` |
| `circuit_tech` | technology / computing / robotics | `label` (≤ 20 chars) |
| `count_blocks` | percentages, numbers | `value`, `suffix`, `word`, `segments` |
| `terminal_list` | lists of skills/benefits on spoken words | `command`, `items:[{text, at}]` |
| `prism_word` | abstract value words (innovation, preparation…); chain two for "X e Y" | `text`, `size` (≤150 for 8 letters, ≈102 for 10), `out`, `seed`, `top` |
| `iris` | transition into the end card (0.4 s, ends on the last spoken word) | — |
| `space_endcard` | brand outro, 3–3.5 s held after speech | `title:[plain, accent]`, `sub`, `title_size` (≤74), `orbit_icons`, `logo`, `partner`, `partner_plate` (true for dark logos on the dark card) |

Place each beat on measured words from `transcripts/cut.json`; a beat may anticipate its word by ≤ 0.15 s. Captions hide automatically during beats that repeat the spoken words.

## Approval workflow (what made this client say "ficou muito top")

1. **Plan the beats** from the transcript: one beat per key phrase, about every 3–6 s. The hook beat comes in the first second.
2. **Build and snapshot each beat at its lock moment.** Send the contact sheet and ask for approval **before any full render**. Fix and resend only what was rejected.
3. **Render once.** Review it at 1 fps yourself and run the gate. Fix safe-zone findings.
4. **Send a light preview (< 30 MB)** of that exact file and ask: "Do you approve this render for export?" Approval of stills is not approval of the render. A file that changes (even by a few pixels) needs a new OK, unless the user explicitly pre-approves the change ("export directly").
5. **Record the approval** (`workspace reference`), re-run the gate, `workspace export`, then `publish_final.py`.

## Lessons from the Angelus and Múltiplos runs (keep for the next videos)

- **Opening title width:** `scan_title` with 10 letters must be `size ≤ 100`, otherwise it crosses x 140–940 and the gate fails. 8 letters: ≤ 128.
- **Dark partner logos** (navy text on the dark end card): use `partner_plate: true` (white rounded plate).
- **Cut length drift:** after `waveform_cut` edge refinements the cut can be a few frames shorter than planned. Re-read `cut_timeline.json` and align the last blocks, the `iris` and the `space_endcard` to the real end (cut end + hold 3.5 s) before composing.
- **Audio longer than video:** keep the music bed's `dur` equal to the video length, and if the render's audio is still a few ms longer, trim only the audio tail with `ffmpeg -c:v copy -t <video duration>`. Re-record the review and the user's approval for the new file.
- **Gate vs footage text:** signs, shirts and boards in the recorded footage are filtered by comparing with `cut.mp4` (fuzzy match, ±3 s, tolerance 0.2 s around b-roll blocks). Changing any engine `.py` changes `engineHash`, so re-run `workspace review` and `workspace reference` for the unchanged candidate before the final gate.
- **Render two videos sequentially** with a script (one Chrome at a time on 8 GB): ~5.5 min each; the whole round (2 videos) took ~25 min including previews.
