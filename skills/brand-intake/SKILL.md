---
name: brand-intake
description: The project setup step for the editonny fork. A short two-batch interview plus 3 to 5 reference frames becomes brand.md (who the brand is, offer, assets, prohibitions), MOTION.md (prose rules for colour, type, timing, motion, captions, safe areas, rhythm, audio, b-roll, colour intent, transitions) and video-design-system.yaml (the same rules as a machine contract), plus a read-first rule in CLAUDE.md and AGENTS.md. Use at the start of any video project, or when someone says "set up my brand", "brand intake", "onboard me", "build my video design system", "write my MOTION.md", "make it look like my brand", or drops a batch of brand frames into chat.
---

# Brand intake

Adapted for the editonny fork from `brand-intake` by Charlie Hills (MIT, see `LICENSE-upstream.md`). Expanded from motion graphics to full video editing.

`editonny` and every preset of this fork read the files this skill writes. Without them, the agent picks its own colours, type, caption look and pacing. Run this once per brand.

## Order of the setup phase

1. `brand-setup` (optional): only when the brand has a website. Writes `design/brand-design-system.md`.
2. **`brand-intake`** (this skill, always).
3. `visual-style-direction` (optional, deep mode): only for brand films, series or multi-video campaigns. Deepens the same contract.

If `design/brand-design-system.md` exists, read it before asking anything.

## Start straight away

When someone asks for this, your first message is the Batch 1 questions, in the user's language. No summary of the skill, no preamble.

## Step 1: The interview, in two batches

**Batch 1.** Ask these together, then wait:

1. What is the brand called, and what do you do, in one line?
2. Who is it for? One sentence on the person watching.
3. What do you sell or promote in your videos? The offer, product or newsletter, with its real link.
4. What should people feel in the first second? Pick up to three: calm, premium, playful, urgent, technical, warm, bold.
5. Where do the videos go, and in which shapes? (Instagram Reels, TikTok, YouTube Shorts, YouTube; 9:16, 16:9, 1:1, 4:5.)

**Batch 2.** Then ask these, and wait:

6. Your colours as hex codes, your font names, and your logo files (SVG or PNG, attached). No hex codes? Say "sample them from my site" and give the link.
   - **If `design/brand-design-system.md` exists, skip the hex and font part.** Show the extracted colours and fonts in one short list and ask only for corrections and the logo files.
7. 3 to 5 reference frames: screenshots of videos you like, from your own work or others. Put them in a folder called `examples/`.
8. **Captions:** how should they look? Style, position (lower third, centre, upper third, clear of the face), maximum words per line, and whether a word lights up as it is spoken (none, active word, keywords).
9. **Pace:** calm, medium or fast cutting? How long can a pause last before it should go? After a reveal or key line, how long should the shot hold?
10. **Sound:** when you ask for music or sound effects, what style? Anything you never want? (Loudness target stays -14 LUFS unless you say otherwise.)
11. **B-roll and people:** which sources are allowed (your own footage, licensed stock, screen recordings, generated), how much of the screen time at most, and any rule about showing people?
12. **Colour and transitions:** how should the image feel (e.g. natural skin, slightly warm)? Which transitions are fine and which are banned?
13. Five things your videos must never do.

If an answer is blank, ask for it once more, then move on. **Never fill a gap with a guess**: what is not known becomes `ASK ME` in every output file.

Platform safe areas are asked only if the user knows them; otherwise they stay `ASK ME` until measured from the platform's current UI. Never invent percentages.

## Value precedence

When sources disagree: **typed by the user > extracted from CSS (brand-setup) > sampled from the reference frames**. Record the source of every value. Sampled hex codes drift a few points off a JPEG; use typed or CSS values wherever they exist.

## Step 2: Write `brand.md`

Save it in the project root, under 300 words:

```markdown
# Brand

## Name and what we do
## Audience
## What we promote (with the real link)
## The feeling
## Where it goes
Platforms and aspect ratios
## Assets
Colours (hex, with source: typed / css / frames), fonts, logo file names
## Never
```

## Step 3: Write `MOTION.md` from the frames and answers

Read every frame in `examples/`, then write `MOTION.md`, the prose any agent reads before editing or animating. Each section starts with its stable id in brackets, the same id used in `video-design-system.yaml`.

```
Write one file called MOTION.md that any AI can read before it edits or animates anything for me. It must cover:

1. [colors] Every colour as a hex code, and what each one is for
2. [typography] The fonts and the type sizes (at 1080 px width)
3. [motion] Timing: how things come in, how long they hold, how they leave; frame rate, easing, anything that makes it feel handmade
4. [texture] Texture and finish
5. [captions] Caption style, position, maximum words per line, highlight behaviour, background treatment
6. [safe_areas] Safe areas per platform
7. [deliverables] Aspect ratios and resolutions delivered
8. [rhythm] Cut cadence, average shot length, pause tolerance, hold after reveals
9. [audio] Music style and SFX policy when requested, loudness target
10. [broll] Allowed b-roll sources, maximum share of screen time, rules about people
11. [color] Colour and grading intent (applied only on request, never automatically)
12. [transitions] Allowed and forbidden transitions
13. [never] Five things my videos must never do, named plainly
14. [example] One example, described shot by shot, of it done right

Work only from the frames and my answers. Where you cannot tell, write ASK ME rather than guessing.
```

Mixed frames give mixed looks. If the frames hold several looks, name each one and ask which to use, or which look goes with which job.

## Step 4: Write `video-design-system.yaml`

Fill the schema in `references/video-design-system.schema.yaml` and save it as `video-design-system.yaml` in the project root.

- The ids must match `MOTION.md` exactly. A section in one file without its twin in the other is a failure.
- Unknowns are the literal string `ASK ME`, and each is listed once under `open_questions`.
- Keep the safety rules in the schema header: this file describes how things look **when used**; it never authorises music, SFX, grading, scenes or camera motion. Those still need an explicit request in each edit. Grading policy is always `on_request`. Rhythm values guide choices between pauses and takes; cuts still follow speech.

Show the user both `MOTION.md` and the YAML before saving. Colours in `brand.md` win over colours sampled from a frame.

## Step 5: Add the read-first rule to `CLAUDE.md` and `AGENTS.md`

Create each file if it does not exist (project root), and add this block word for word to **both**, so Claude Code, Codex and OpenCode all load it:

```
Before designing, generating or animating anything, read MOTION.md in full.

Every colour, font, timing and motion value comes from that file.

The file sets the look, not the ambition. When I say go all out, go all out.

If something I ask for is not covered there, ask me rather than choosing for yourself.

When you have finished, check your own frames against MOTION.md, fix what fails, and only then show me.
```

Then add this second block right after it, kept separate so the original text stays intact:

```
Tools and presets read the same rules from video-design-system.yaml. Its ids match MOTION.md. If the two disagree, stop and ask me which is right.
```

If a block is already present, do not duplicate it.

## What was learned the hard way (upstream notes)

- **Mixed frames give mixed looks.** Pick one master look, or name which look goes with which job.
- **The ambition line is not optional.** Without "the file sets the look, not the ambition", results come out far too polite.
- **ASK ME is a feature.** With the file in place, a one-line prompt stops and asks before building. That is the file working.
- **Sampled hex codes drift.** Use typed hex codes wherever they exist.

## Hand off

Tell the user `brand.md`, `MOTION.md`, `video-design-system.yaml` and the CLAUDE.md/AGENTS.md rules are in place, and list any `ASK ME` items still open. Then:

- for a brand film, series or multi-video campaign, offer `visual-style-direction` (deep mode);
- otherwise, the next step is editing with `editonny`.

Until `MOTION.md` and `video-design-system.yaml` both exist, no edit may call its result on-brand.
