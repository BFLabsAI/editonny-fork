#!/usr/bin/env python3
"""SuperGeeks motion pack v3 — richer illustrated beats (client brief 2026-11-18).

Keeps v2's system (signal rail, red underline, Mono labels, titles that land still) and adds
illustration: hand-drawn doodles for creativity, circuit traces + robot for technology, a ring
gauge for "100% prática", a light-sweep for "inovação", a warp into space and a premium space end
card with orbits and planets. Deterministic (seeded PRNG), no loops, never over faces.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sg_scenes_v2 as v2  # noqa: E402

RED, NAVY, YEL, CY, MG, GRN, BLUE = '#ED2124', '#1B212F', '#FFFC00', '#00FFFC', '#FC00FF', '#2BC016', '#428CE8'

DOODLE_CSS = """
#{i}-root svg.d path,#{i}-root svg.d circle,#{i}-root svg.d rect,#{i}-root svg.d line,#{i}-root svg.d polyline,#{i}-root svg.d polygon{{
  fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1;
  filter:drop-shadow(0 3px 6px rgba(0,0,0,.45))}}
#{i}-root .hand{{position:absolute;font-family:Caveat,cursive;font-weight:700;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.5)}}
"""


def svg(cls, x, y, w, h, inner, vb=None, extra=''):
    vb = vb or f'0 0 {w} {h}'
    return f'<svg class="{cls}" style="position:absolute;left:{x}px;top:{y}px;overflow:visible{extra}" width="{w}" height="{h}" viewBox="{vb}">{inner}</svg>'


def P(d, extra=''):
    return f'<path pathLength="1" d="{d}" {extra}/>'


# ---- icons (strokes, pathLength=1 so draw-on works with dashoffset 1 -> 0)
BULB = (P('M60 150 C20 120 10 70 40 38 C70 6 130 6 160 38 C190 70 180 120 140 150 L132 182 L68 182 Z')
        + P('M74 204 L126 204') + P('M84 226 L116 226') + P('M84 118 L100 150 L116 118'))
GEAR = ('<circle pathLength="1" cx="60" cy="60" r="34"/><circle pathLength="1" cx="60" cy="60" r="12"/>'
        + ''.join(P(f'M{60 + 34 * math.cos(a):.1f} {60 + 34 * math.sin(a):.1f} L{60 + 52 * math.cos(a):.1f} {60 + 52 * math.sin(a):.1f}')
                  for a in [k * math.pi / 4 for k in range(8)]))
STAR = P('M50 4 L62 38 L98 38 L69 60 L80 96 L50 74 L20 96 L31 60 L2 38 L38 38 Z')
SPIRAL = P('M60 60 C60 50 74 50 74 62 C74 78 50 80 46 62 C42 40 72 32 86 50 C102 72 84 100 60 100 C30 100 16 72 24 48')
PENCIL = P('M20 110 L30 80 L96 14 L116 34 L50 100 Z') + P('M86 24 L106 44') + P('M20 110 L44 104')
ROBOT = (P('M30 50 L130 50 L130 140 L30 140 Z') + P('M80 50 L80 22') + '<circle pathLength="1" cx="80" cy="16" r="8"/>'
         + '<circle pathLength="1" cx="56" cy="88" r="12"/><circle pathLength="1" cx="104" cy="88" r="12"/>' + P('M56 118 L104 118')
         + P('M30 92 L12 92') + P('M130 92 L148 92'))
CHIP = (P('M40 40 L120 40 L120 120 L40 120 Z') + P('M62 62 L98 62 L98 98 L62 98 Z')
        + ''.join(P(f'M{x} 40 L{x} 20') + P(f'M{x} 120 L{x} 140') for x in (58, 80, 102))
        + ''.join(P(f'M40 {y} L20 {y}') + P(f'M120 {y} L140 {y}') for y in (58, 80, 102)))
CODE = P('M40 20 L10 60 L40 100') + P('M120 20 L150 60 L120 100') + P('M92 14 L68 106')


def draw_all(sel, t, dur=.5, stagger=.04):
    return (f'  tl.to(q("{sel} path, {sel} circle"), {{strokeDashoffset: 0, duration: {dur}, ease: "power2.inOut", stagger: {stagger}}}, {t});\n')


def build(project: Path):
    entries = v2.build(project)                     # v2 beats we keep (novidade, maker, anos, skills)
    keep = {'sg-novidade', 'sg-maker', 'sg-anos', 'sg-skills'}
    out = project / 'compositions' / 'scenes'
    for e in list(entries):
        if Path(e['file']).stem not in keep:
            (project / e['file']).unlink(missing_ok=True)
            entries.remove(e)

    def add(i, start, end, body, script, css='', hides=True, name=None):
        html = v2.scene(i, round(end - start, 3), body, script, DOODLE_CSS.format(i=i) + css)
        (out / f'{i}.html').write_text(html, encoding='utf-8')
        entries.append({'file': f'compositions/scenes/{i}.html', 'start': start, 'end': end, 'name': name or i, 'hidesCaptions': hides})

    # ---------- CRIATIVIDADE (5.40–8.20) over the kid with the claw: ideas burst out of the project
    rays = ''.join(f'<div class="ray" style="position:absolute;left:780px;top:300px;width:6px;height:120px;border-radius:3px;background:{YEL};'
                   f'transform-origin:3px 0;transform:rotate({a}deg) translateY(150px);box-shadow:0 0 14px {YEL}"></div>' for a in range(0, 360, 30))
    add('sg-criativo', 5.40, 8.20,
        f'<div id="glow" style="position:absolute;left:600px;top:120px;width:360px;height:360px;border-radius:50%;'
        f'background:radial-gradient(circle,rgba(255,252,0,.75) 0%,rgba(255,252,0,.25) 40%,transparent 70%)"></div>'
        + rays
        + svg('d bulb', 680, 170, 200, 240, BULB)
        + svg('d ic1', 70, 640, 120, 120, GEAR) + svg('d ic2', 880, 560, 100, 100, STAR) + svg('d ic3', 860, 900, 130, 120, SPIRAL)
        + svg('d ic4', 60, 960, 130, 120, PENCIL) + svg('d ic5', 560, 130, 100, 100, STAR, extra=';transform:scale(.6)')
        + '<div class="hand" id="idea" style="left:610px;top:450px;font-size:96px;transform:rotate(-6deg)">ideias!</div>'
        + f'<div id="ct" style="position:absolute;left:150px;top:1090px"><div style="background:{RED};color:#fff;font-weight:900;font-size:76px;line-height:1;'
          f'padding:12px 24px 14px;border-radius:14px;box-shadow:0 14px 34px rgba(237,33,36,.35)">+CRIATIVO</div></div>',
        """  tl.fromTo(q("#glow"), {opacity: 0, scale: .3}, {opacity: 1, scale: 1, duration: .5, ease: "expo.out"}, .35);
""" + draw_all('.bulb', .0, .45, .05) + """  tl.fromTo(q(".ray"), {opacity: 0, scaleY: 0}, {opacity: 1, scaleY: 1, duration: .3, ease: "expo.out", stagger: .015}, .38);
  tl.to(q(".bulb path"), {stroke: "#FFFC00", duration: .12}, .4);
""" + draw_all('.ic1', .55, .45) + draw_all('.ic2', .7, .4) + draw_all('.ic3', .85, .5) + draw_all('.ic4', 1.0, .45) + draw_all('.ic5', 1.1, .35) + """
  tl.fromTo(q("#idea"), {clipPath: "inset(0 100% 0 0)"}, {clipPath: "inset(0 0% 0 0)", duration: .45, ease: "power2.out"}, .6);
  tl.fromTo(q("#ct"), {clipPath: "inset(0 100% 0 0)", x: -20}, {clipPath: "inset(0 0% 0 0)", x: 0, duration: .4, ease: "expo.out"}, .75);
  tl.to(q("svg.d, #idea, .ray, #glow"), {opacity: 0, duration: .18, ease: "power2.in"}, 2.55);
  tl.to(q("#ct"), {clipPath: "inset(0 0 0 100%)", duration: .18, ease: "power3.in"}, 2.55);""")

    # ---------- TECNOLOGIA (18.80–21.00) over the boy assembling: circuit traces converge on a chip, robot waves
    traces = ''
    for k, (y, side) in enumerate([(820, 'l'), (900, 'r'), (980, 'l'), (1060, 'r'), (760, 'r'), (1120, 'l')]):
        if side == 'l':
            d = f'M0 {y} L{180 + k * 10} {y} L{260 + k * 6} {950 + (y - 950) // 3} L420 {950 + (y - 950) // 4}'
        else:
            d = f'M1080 {y} L{900 - k * 10} {y} L{820 - k * 6} {950 + (y - 950) // 3} L660 {950 + (y - 950) // 4}'
        traces += f'<path class="tr" pathLength="1" d="{d}" style="fill:none;stroke:{CY};stroke-width:5;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1;filter:drop-shadow(0 0 8px {CY})"/>'
        traces += f'<circle class="pulse" r="9" fill="#fff" style="filter:drop-shadow(0 0 10px {CY});offset-path:path(\'{d}\');offset-distance:0%;opacity:0"/>'
    add('sg-tech', 18.80, 21.00,
        f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">{traces}</svg>'
        + svg('d chip', 460, 870, 160, 160, CHIP)
        + svg('d robot', 840, 1000, 160, 160, ROBOT) + svg('d code', 60, 1010, 160, 120, CODE)
        + '<div class="lab" id="tl1" style="top:1150px;font-size:36px;color:#fff"></div>',
        """  tl.to(q(".tr"), {strokeDashoffset: 0, duration: .55, ease: "power2.inOut", stagger: .05}, 0);
  tl.fromTo(q(".pulse"), {opacity: 1, offsetDistance: "0%"}, {offsetDistance: "100%", duration: .6, ease: "power1.in", stagger: .05, immediateRender: false}, .45);
  tl.to(q(".pulse"), {opacity: 0, duration: .1}, 1.15);
""" + draw_all('.chip', .55, .5, .02) + """  tl.to(q(".chip path"), {stroke: "#00FFFC", duration: .1}, 1.1);
""" + draw_all('.robot', .75, .5) + draw_all('.code', .9, .4) + """  tl.fromTo(q(".robot"), {rotation: 0}, {rotation: 8, duration: .18, ease: "sine.inOut", yoyo: true, repeat: 3, transformOrigin: "50% 100%"}, 1.3);
  typeIn("#tl1", "CÓDIGO + ROBÓTICA", .85, 34);
  tl.to(q("svg, #tl1"), {opacity: 0, duration: .16, ease: "power2.in"}, 2.0);""")

    # ---------- 100% PRÁTICA (21.00–23.00) over her punch-in: number counts, 10 segments light up, word lands
    segs = ''.join(f'<div class="sg" style="position:absolute;left:{232 + k * 62}px;top:470px;width:50px;height:34px;border-radius:8px;'
                   f'background:rgba(255,255,255,.22)"></div>' for k in range(10))
    add('sg-pratica', 21.00, 23.00,
        '<div class="t" id="pc" style="top:270px;font-size:176px"><span id="pn">0</span><span class="r">%</span></div>'
        + segs
        + '<div class="t" id="pw" style="top:530px;font-size:96px">PRÁTICA</div>'
        + '<div class="ul" id="pu" style="left:330px;width:420px;top:640px;transform-origin:50% 50%"></div>',
        """  var o = {n: 0};
  tl.fromTo(q("#pc"), {opacity: 0, filter: "blur(10px)"}, {opacity: 1, filter: "blur(0px)", duration: .18, ease: "power2.out"}, 0);
  tl.to(o, {n: 100, duration: .8, ease: "power2.inOut", onUpdate: function () { var el = document.querySelector(q("#pn")); if (el) el.textContent = Math.round(o.n); }}, .06);
  tl.fromTo(q(".sg"), {opacity: 0, y: 14}, {opacity: 1, y: 0, duration: .12, ease: "power2.out", stagger: .025}, 0);
  tl.to(q(".sg"), {backgroundColor: "#ED2124", boxShadow: "0 0 16px rgba(237,33,36,.65)", duration: .06, stagger: .078}, .1);
  tl.fromTo(q("#pw"), {clipPath: "inset(0 0 100% 0)", y: 24}, {clipPath: "inset(0 0 0% 0)", y: 0, duration: .36, ease: "expo.out"}, .86);
  tl.fromTo(q("#pu"), {scaleX: 0}, {scaleX: 1, duration: .32, ease: "expo.out"}, 1.0);
  tl.to(q("#pc, .sg, #pw, #pu"), {opacity: 0, duration: .14, ease: "power2.in"}, 1.85);""")

    # ---------- INOVAÇÃO → PREPARAÇÃO, lower, over bodies: light beam sweeps the word, prism fill, burst; the first hands over to the second
    def prism_word(sid, start, end, word, size, out_at, seed):
        rng = random.Random(seed)
        dots = ''.join(f'<div class="sp" style="position:absolute;left:{540 + rng.randint(-60, 60)}px;top:{1060 + rng.randint(-30, 30)}px;width:{s}px;height:{s}px;border-radius:50%;'
                       f'background:{rng.choice([YEL, CY, "#fff", RED])}" data-x="{rng.randint(-460, 460)}" data-y="{rng.randint(-300, 260)}"></div>'
                       for s in [rng.randint(8, 16) for _ in range(26)])
        add(sid, start, end,
            dots
            + '<div id="beam" style="position:absolute;left:-300px;top:960px;width:260px;height:260px;'
              'background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);transform:skewX(-20deg);mix-blend-mode:screen;opacity:0"></div>'
            + f'<div class="t" id="iw" style="top:{1000 + (150 - size) // 2}px;font-size:{size}px;background:linear-gradient(90deg,#fff 0%,{YEL} 30%,#fff 50%,{CY} 75%,#fff 100%);'
              f'background-size:300% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 8px 24px rgba(0,0,0,.5))">{word}</div>'
            + f'<div class="ul" id="iu" style="left:230px;width:620px;top:1172px;transform-origin:50% 50%"></div>',
            """  tl.fromTo(q("#iw"), {clipPath: "inset(0 100% 0 0)"}, {clipPath: "inset(0 0% 0 0)", duration: .45, ease: "power3.inOut"}, .02);
  tl.fromTo(q("#beam"), {x: 0, opacity: .9}, {x: 1500, duration: .5, ease: "power3.inOut"}, .02);
  tl.fromTo(q("#iw"), {backgroundPosition: "100% 0"}, {backgroundPosition: "0% 0", duration: 1.6, ease: "power1.inOut"}, .1);
  document.querySelectorAll(q(".sp")).forEach(function (el, k) {
    tl.fromTo(el, {x: 0, y: 0, opacity: 0, scale: .2}, {x: +el.dataset.x, y: +el.dataset.y, opacity: 1, scale: 1, duration: .7, ease: "expo.out"}, .38 + k * .006);
    tl.to(el, {opacity: 0, duration: .4, ease: "power1.in"}, 1.0 + k * .01);
  });
  tl.fromTo(q("#iu"), {scaleX: 0}, {scaleX: 1, duration: .36, ease: "expo.out"}, .45);
  tl.to(q("#iw"), {clipPath: "inset(0 0 0 100%)", duration: .2, ease: "power3.in"}, OUT);
  tl.to(q("#iu"), {scaleX: 0, duration: .16, ease: "power3.in"}, OUT);""".replace('OUT', str(out_at)))

    prism_word('sg-inovacao', 29.40, 31.10, 'INOVAÇÃO', 150, 1.48, 7)
    prism_word('sg-preparacao', 31.05, 33.10, 'PREPARAÇÃO', 102, 1.82, 9)

    # ---------- IRIS (44.85–45.25) — a starry circle opens from the centre and becomes the end card
    rng = random.Random(11)
    st2 = ''.join(f'<div style="position:absolute;left:{rng.randint(0, 1080)}px;top:{rng.randint(0, 1920)}px;width:{s}px;height:{s}px;border-radius:50%;background:#fff;opacity:{rng.choice([.4, .7, 1])}"></div>'
                  for s in [rng.choice([2, 3, 3, 4]) for _ in range(90)])
    add('sg-warp', 44.85, 45.25,
        f'<div id="iris" style="position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 40%,#1d2640 0%,#0d1220 60%,#05070d 100%);clip-path:circle(0% at 50% 45%)">{st2}</div>'
        f'<div id="ring" style="position:absolute;left:540px;top:864px;width:0;height:0;border-radius:50%;box-shadow:0 0 0 4px {CY},0 0 30px 6px rgba(0,255,252,.6)"></div>',
        """  tl.to(q("#iris"), {clipPath: "circle(120% at 50% 45%)", duration: .38, ease: "power3.in"}, .02);
  tl.fromTo(q("#ring"), {width: 0, height: 0, x: 0, y: 0, opacity: 1}, {width: 2400, height: 2400, x: -1200, y: -1200, opacity: 0, duration: .38, ease: "power3.in"}, .02);""",
        hides=False)

    # ---------- END CARD (45.21–48.71) — premium space: nebula, starfield, orbits, planets, logos
    rng = random.Random(21)
    stars = ''.join(f'<div class="st" style="position:absolute;left:{rng.randint(0, 1080)}px;top:{rng.randint(0, 1920)}px;width:{s}px;height:{s}px;border-radius:50%;'
                    f'background:#fff;opacity:{rng.choice([.35, .55, .8, 1])}"></div>' for s in [rng.choice([2, 2, 3, 3, 4, 5]) for _ in range(150)])
    orbit_icons = [(GEAR, 120, 120), (ROBOT, 160, 160), (BULB, 200, 240), (CODE, 160, 120)]
    icons = ''.join(f'<div class="oi" id="oi{k}" style="position:absolute;left:540px;top:560px;width:0;height:0">'
                    f'<svg class="d oic" style="position:absolute;left:-36px;top:-36px;overflow:visible" width="72" height="72" viewBox="0 0 {w} {h}">{ic}</svg></div>'
                    for k, (ic, w, h) in enumerate(orbit_icons))
    sg_slices = ''.join(f'<div class="ls" id="ls{k}" style="position:absolute;inset:0;clip-path:inset({k * 12.5}% 0 {87.5 - k * 12.5}% 0)">'
                        f'<img src="assets/sg-logo-dark.png" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain"/></div>' for k in range(8))
    add('sg-end', 45.21, 48.71,
        '<div id="world" style="position:absolute;inset:0">'
        '<div id="neb1" style="position:absolute;left:-200px;top:-150px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(237,33,36,.45),transparent 65%)"></div>'
        '<div id="neb2" style="position:absolute;left:400px;top:1100px;width:1000px;height:1000px;border-radius:50%;background:radial-gradient(circle,rgba(66,140,232,.45),transparent 65%)"></div>'
        '<div id="neb3" style="position:absolute;left:150px;top:500px;width:800px;height:500px;border-radius:50%;background:radial-gradient(ellipse,rgba(0,255,252,.12),transparent 70%)"></div>'
        + stars
        + f'<div id="pl1" style="position:absolute;left:-90px;top:1380px;width:320px;height:320px;border-radius:50%;'
          f'background:radial-gradient(circle at 35% 30%,#ff6b6e,{RED} 45%,#7a0d10 100%);box-shadow:0 0 60px rgba(237,33,36,.5)"></div>'
        + '<div id="pl1r" style="position:absolute;left:-200px;top:1500px;width:540px;height:90px;border-radius:50%;border:6px solid rgba(255,252,0,.75);transform:rotate(-14deg)"></div>'
        + f'<div id="pl2" style="position:absolute;left:880px;top:250px;width:120px;height:120px;border-radius:50%;'
          f'background:radial-gradient(circle at 35% 30%,#fffbb0,{YEL} 50%,#9a8f00 100%);box-shadow:0 0 40px rgba(255,252,0,.45)"></div>'
        + '<div id="orb1" style="position:absolute;left:90px;top:440px;width:900px;height:240px;border-radius:50%;border:3px solid rgba(0,255,252,.45);transform:rotate(-8deg)"></div>'
        + '<div id="orb2" style="position:absolute;left:150px;top:470px;width:780px;height:180px;border-radius:50%;border:2px dashed rgba(255,255,255,.35);transform:rotate(6deg)"></div>'
        + '</div>'
        + icons
        + f'<div style="position:absolute;left:190px;top:440px;width:700px;height:238px">{sg_slices}'
          '<img id="lsfull" src="assets/sg-logo-dark.png" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;opacity:0"/></div>'
        + f'<svg id="ex" style="position:absolute;left:505px;top:745px" width="70" height="70" viewBox="0 0 100 100"><path d="M20 20L80 80M80 20L20 80" stroke="{RED}" stroke-width="13" stroke-linecap="round" fill="none" stroke-dasharray="86" stroke-dashoffset="86"/></svg>'
        + '<img id="ecm" src="assets/cmc-logo.png" style="position:absolute;left:300px;top:840px;width:480px;height:300px;object-fit:contain;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))"/>'
        + '<div class="t" id="eu" style="top:1244px;font-size:74px;text-shadow:0 0 30px rgba(0,255,252,.35),0 8px 28px rgba(0,0,0,.5)">UNIVERSO <span class="r">MAKER</span></div>'
        + '<div class="ul" id="euu" style="left:330px;width:420px;top:1362px;transform-origin:50% 50%"></div>'
        + '<div class="lab" id="es" style="top:1400px;font-size:40px;color:#FFFC00;letter-spacing:2px"></div>',
        """  tl.fromTo(q("#world"), {scale: 1.25, opacity: 0}, {scale: 1, opacity: 1, duration: 1.1, ease: "expo.out"}, 0);
  tl.fromTo(q("#neb1"), {x: -40}, {x: 40, duration: 3.5, ease: "none"}, 0);
  tl.fromTo(q("#neb2"), {x: 40}, {x: -40, duration: 3.5, ease: "none"}, 0);
  tl.fromTo(q("#pl1"), {x: -80, rotation: 0}, {x: 0, rotation: 20, duration: 3.5, ease: "power2.out"}, 0);
  tl.fromTo(q("#pl1r"), {x: -80}, {x: 0, duration: 3.5, ease: "power2.out"}, 0);
  tl.fromTo(q("#pl2"), {y: -40, scale: .7}, {y: 0, scale: 1, duration: 3.5, ease: "power2.out"}, 0);
  tl.fromTo(q("#orb1, #orb2"), {scale: .4, opacity: 0}, {scale: 1, opacity: 1, duration: .8, ease: "expo.out", stagger: .08}, .15);
  var S = document.querySelectorAll(q(".st"));
  S.forEach(function (el, k) { var o = +el.style.opacity; tl.to(el, {opacity: o * .25, duration: .2}, .4 + (k * 37 % 300) / 100); tl.to(el, {opacity: o, duration: .2}, .6 + (k * 37 % 300) / 100); });
  var SX = [-380, 300, -240, 420, -300, 260, -420, 340];
  for (var k = 0; k < 8; k++) tl.fromTo(q("#ls" + k), {x: SX[k], opacity: 0}, {x: 0, opacity: 1, duration: .42, ease: "expo.out"}, .25 + k * .03);
  tl.set(q("#lsfull"), {opacity: 1}, .25 + 7 * .03 + .43);
  tl.set(q(".ls"), {opacity: 0}, .25 + 7 * .03 + .44);
  var A0 = [200, 290, 20, 110];
  for (var j = 0; j < 4; j++) {
    var p = {a: A0[j]}, el = document.querySelector(q("#oi" + j));
    (function (p, el) {
      tl.to(p, {a: p.a + 140, duration: 3.2, ease: "none", onUpdate: function () {
        var r = p.a * Math.PI / 180; if (el) gsap.set(el, {x: 450 * Math.cos(r), y: 120 * Math.sin(r) - 30 * Math.cos(r)});
      }}, .3);
    })(p, el);
  }
  tl.to(q(".oic path, .oic circle"), {strokeDashoffset: 0, duration: .5, ease: "power2.inOut", stagger: .01}, .45);
  tl.to(q("#ex path"), {strokeDashoffset: 0, duration: .3, ease: "power2.inOut"}, .75);
  tl.fromTo(q("#ecm"), {opacity: 0, scale: 1.15, filter: "blur(10px)"}, {opacity: 1, scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out"}, .85);
  tl.fromTo(q("#eu"), {clipPath: "inset(0 0 100% 0)", y: 24}, {clipPath: "inset(0 0 0% 0)", y: 0, duration: .45, ease: "expo.out"}, 1.15);
  tl.fromTo(q("#euu"), {scaleX: 0}, {scaleX: 1, duration: .35, ease: "expo.out"}, 1.4);
  typeIn("#es", "> sejam bem-vindos_", 1.55, 32);""",
        css=f"#sg-end-root{{background:radial-gradient(120% 70% at 50% 40%,#1d2640 0%,#0d1220 60%,#05070d 100%)}}\n"
            f"#sg-end-root svg.d.oic path,#sg-end-root svg.d.oic circle{{stroke:{CY};stroke-width:9}}",
        name='End card · Universo Maker')
    return entries


if __name__ == '__main__':
    print(json.dumps(build(Path(sys.argv[1])), ensure_ascii=False))
