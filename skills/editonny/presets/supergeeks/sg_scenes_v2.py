#!/usr/bin/env python3
"""SuperGeeks motion pack v2 — custom HyperFrames scenes for the Colégio Miguel Couto edit.

One system, not decorations (MOTION.md + hyperframes + motion-director craft rules):
- signal rail: a thin cyan line that sweeps to reveal a word, then becomes its red underline (relay);
- inspection corners: brackets that lock onto a real object in the footage;
- type: Montserrat 900 white, one red accent word; Mono labels as small tracked caps;
- every beat performs a state change (scan-reveal, lock, assemble, count, validate, roll);
- each beat uses a different device; titles land and hold still; exits shorter than entrances;
- one signature moment: the logo assembling from slices on the end card.
Everything above y=1632 (bottom 15%) and below y=170; no loops, transforms/clip only.
"""
import json
import sys
from pathlib import Path

RED, NAVY, YEL, CY, MG, GRN = '#ED2124', '#1B212F', '#FFFC00', '#00FFFC', '#FC00FF', '#2BC016'

BASE_CSS = """
#{i}-root{{position:absolute;inset:0;overflow:hidden;font-family:Montserrat,sans-serif}}
#{i}-root .t{{position:absolute;left:0;width:1080px;text-align:center;font-weight:900;white-space:nowrap;line-height:1;color:#fff;
  text-shadow:0 8px 28px rgba(0,0,0,.45),0 2px 6px rgba(0,0,0,.35)}}
#{i}-root .r{{color:{RED}}}
#{i}-root .lab{{position:absolute;left:0;width:1080px;text-align:center;font-family:Mono,monospace;font-weight:700;font-size:34px;
  letter-spacing:4px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
#{i}-root .rail{{position:absolute;height:6px;border-radius:3px;background:{CY};box-shadow:0 0 18px {CY},0 0 4px #fff}}
#{i}-root .ul{{position:absolute;height:12px;border-radius:6px;background:{RED}}}
#{i}-root .corner{{position:absolute;width:64px;height:64px;border:0 solid #fff}}
"""


def scene(i, dur, body, script, css=''):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><title>SuperGeeks · {i}</title></head>
<body>
<template id="{i}-template">
<style>{BASE_CSS.format(i=i, CY=CY, RED=RED)}{css}</style>
<div id="{i}-root" data-composition-id="{i}" data-width="1080" data-height="1920" data-duration="{dur}">
{body}
</div>
<script>
(function () {{
  var D = {dur};
  window.__timelines = window.__timelines || {{}};
  var tl = gsap.timeline({{ paused: true }});
  function q(s) {{ return "#{i}-root " + s; }}
  function typeIn(sel, text, t, cps) {{
    var o = {{n: 0}};
    tl.set(q(sel), {{textContent: ""}}, 0);
    tl.to(o, {{n: text.length, duration: text.length / (cps || 30), ease: "none", onUpdate: function () {{
      var el = document.querySelector(q(sel)); if (el) el.textContent = text.slice(0, Math.round(o.n));
    }}}}, t);
  }}
  function scanReveal(text, rail, ul, t, h) {{
    tl.fromTo(q(rail), {{opacity: 0, y: 0, scaleX: .2}}, {{opacity: 1, scaleX: 1, duration: .12, ease: "power2.out"}}, t);
    tl.to(q(rail), {{y: h, duration: .42, ease: "power3.inOut"}}, t + .06);
    tl.fromTo(q(text), {{clipPath: "inset(0 0 100% 0)"}}, {{clipPath: "inset(0 0 0% 0)", duration: .42, ease: "power3.inOut"}}, t + .06);
    tl.to(q(rail), {{opacity: 0, duration: .1}}, t + .5);
    tl.fromTo(q(ul), {{scaleX: 0}}, {{scaleX: 1, duration: .38, ease: "expo.out"}}, t + .46);
  }}
{script}
  tl.to({{}}, {{ duration: D }}, 0);
  window.__timelines["{i}"] = tl;
}})();
</script>
</template>
</body></html>
"""


def corners(prefix, x, y, w, h, color='#fff', stroke=7):
    spec = [('tl', x, y, 'top', 'left'), ('tr', x + w - 64, y, 'top', 'right'),
            ('bl', x, y + h - 64, 'bottom', 'left'), ('br', x + w - 64, y + h - 64, 'bottom', 'right')]
    return ''.join(f'<div class="corner {prefix}" id="{prefix}-{k}" style="left:{cx}px;top:{cy}px;border-{a}-width:{stroke}px;border-{b}-width:{stroke}px;border-color:{color}"></div>'
                   for k, cx, cy, a, b in spec)


def build(project: Path):
    out = project / 'compositions' / 'scenes'
    for old in out.glob('sg-*.html'):
        old.unlink()
    entries = []

    def add(i, start, end, body, script, css='', hides=True, name=None):
        (out / f'{i}.html').write_text(scene(i, round(end - start, 3), body, script, css), encoding='utf-8')
        entries.append({'file': f'compositions/scenes/{i}.html', 'start': start, 'end': end,
                        'name': name or i, 'hidesCaptions': hides})

    # 1 · HOOK — scan reveal, rail lands as underline, label types above
    add('sg-novidade', 0.1, 2.7,
        '<div class="lab" id="nl" style="top:250px"></div>'
        '<div class="t" id="nt" style="top:300px;font-size:156px">NOVIDADE</div>'
        '<div class="rail" id="nr" style="left:120px;width:840px;top:300px"></div>'
        '<div class="ul" id="nu" style="left:250px;width:580px;top:474px;transform-origin:0 50%"></div>',
        """  typeIn("#nl", "// NO COLÉGIO MIGUEL COUTO", .0, 40);
  scanReveal("#nt", "#nr", "#nu", .12, 165);
  tl.to(q("#nt"), {clipPath: "inset(0 0 100% 0)", duration: .2, ease: "power3.in"}, 2.36);
  tl.to(q("#nu"), {scaleX: 0, transformOrigin: "100% 50%", duration: .18, ease: "power3.in"}, 2.36);
  tl.to(q("#nl"), {opacity: 0, duration: .12}, 2.4);""", hides=False)

    # 2 · LOCK — inspection corners close onto the kid's claw, tag attaches
    bx, by, bw, bh = 100, 150, 430, 330
    add('sg-criativo', 5.55, 7.95,
        corners('cc', bx, by, bw, bh) +
        f'<div id="ct" style="position:absolute;left:60px;top:{by + bh + 22}px">'
        f'<div style="background:{RED};color:#fff;font-weight:900;font-size:62px;line-height:1;padding:12px 22px 14px;border-radius:14px;box-shadow:0 14px 34px rgba(237,33,36,.35)">+CRIATIVO</div></div>'
        f'<div class="lab" id="cl" style="left:{bx}px;width:600px;top:{by - 52}px;text-align:left;font-size:28px;color:{CY}"></div>',
        f"""  var C = [["#cc-tl", -60, -60], ["#cc-tr", 60, -60], ["#cc-bl", -60, 60], ["#cc-br", 60, 60]];
  for (var k = 0; k < 4; k++) tl.fromTo(q(C[k][0]), {{x: C[k][1] * 2.2, y: C[k][2] * 2.2, opacity: 0}}, {{x: 0, y: 0, opacity: 1, duration: .45, ease: "expo.out"}}, .02);
  tl.to(q(".cc"), {{borderColor: "{CY}", duration: .08}}, .46);
  typeIn("#cl", "PROJETO_DETECTADO", .3, 46);
  tl.fromTo(q("#ct"), {{clipPath: "inset(0 100% 0 0)"}}, {{clipPath: "inset(0 0% 0 0)", duration: .38, ease: "expo.out"}}, .55);
  tl.to(q(".cc"), {{opacity: 0, scale: 1.25, duration: .16, ease: "power3.in"}}, 2.2);
  tl.to(q("#ct"), {{clipPath: "inset(0 0 0 100%)", duration: .18, ease: "power3.in"}}, 2.18);
  tl.to(q("#cl"), {{opacity: 0, duration: .1}}, 2.2);""")

    # 3 · ASSEMBLE — "CURSO" from the left, "MAKER" from the right
    add('sg-maker', 12.5, 14.35,
        '<div class="lab" id="ml" style="top:930px;color:#00FFFC"></div>'
        '<div class="t" id="m1" style="top:980px;font-size:120px">CURSO</div>'
        '<div class="t r" id="m2" style="top:1100px;font-size:150px;text-shadow:0 10px 30px rgba(0,0,0,.35)">MAKER</div>',
        """  typeIn("#ml", "<curso_maker />", .0, 44);
  tl.fromTo(q("#m1"), {x: -700, filter: "blur(14px)"}, {x: 0, filter: "blur(0px)", duration: .5, ease: "expo.out"}, .12);
  tl.fromTo(q("#m2"), {x: 700, filter: "blur(14px)"}, {x: 0, filter: "blur(0px)", duration: .5, ease: "expo.out"}, .2);
  tl.to(q("#m1"), {x: 640, filter: "blur(10px)", duration: .22, ease: "power3.in"}, 1.6);
  tl.to(q("#m2"), {x: -640, filter: "blur(10px)", duration: .22, ease: "power3.in"}, 1.62);
  tl.to(q("#ml"), {opacity: 0, duration: .1}, 1.62);""")

    # 4 · ROLL — 2º → 5º like a slot, then the range locks
    rolls = ''.join(f'<div style="height:170px;line-height:170px">{n}º</div>' for n in (2, 3, 4, 5))
    add('sg-anos', 14.45, 16.12,
        '<div class="lab" id="al" style="top:250px">TURMAS</div>'
        '<div id="ar" style="position:absolute;left:0;width:1080px;top:300px;display:flex;justify-content:center;align-items:center;gap:28px">'
        '<div class="t" style="position:static;width:auto;font-size:150px">2º</div>'
        '<div class="t" style="position:static;width:auto;font-size:72px">AO</div>'
        f'<div style="height:170px;overflow:hidden"><div id="roll" class="t r" style="position:static;width:auto;font-size:150px">{rolls}</div></div></div>'
        '<div class="ul" id="au" style="left:300px;width:480px;top:490px;transform-origin:0 50%"></div>'
        '<div class="lab" id="ano" style="top:520px;font-size:44px">ANO</div>',
        """  tl.fromTo(q("#ar"), {opacity: 0, filter: "blur(10px)"}, {opacity: 1, filter: "blur(0px)", duration: .2, ease: "power2.out"}, 0);
  tl.fromTo(q("#roll"), {y: 0}, {y: -510, duration: .62, ease: "power3.inOut"}, .1);
  tl.fromTo(q("#au"), {scaleX: 0}, {scaleX: 1, duration: .32, ease: "expo.out"}, .7);
  tl.fromTo(q("#ano"), {clipPath: "inset(0 50% 0 50%)"}, {clipPath: "inset(0 0% 0 0%)", duration: .3, ease: "expo.out"}, .78);
  tl.to(q("#ar, #au, #ano, #al"), {opacity: 0, duration: .14, ease: "power2.in"}, 1.5);""", hides=False)

    # 5 · COUNT — 0→100 %, the strip fills and becomes the underline
    add('sg-pratica', 20.95, 22.95,
        '<div class="t" id="pc" style="top:280px;font-size:176px"><span id="pn">0</span><span class="r">%</span></div>'
        '<div id="pt" style="position:absolute;left:250px;top:478px;width:580px;height:12px;border-radius:6px;background:rgba(255,255,255,.28)"></div>'
        '<div class="ul" id="pb" style="left:250px;width:580px;top:478px;transform-origin:0 50%"></div>'
        '<div class="t" id="pw" style="top:514px;font-size:92px">PRÁTICA</div>',
        """  var o = {n: 0};
  tl.fromTo(q("#pc"), {opacity: 0}, {opacity: 1, duration: .08}, 0);
  tl.to(o, {n: 100, duration: .75, ease: "power2.out", onUpdate: function () { var el = document.querySelector(q("#pn")); if (el) el.textContent = Math.round(o.n); }}, .04);
  tl.fromTo(q("#pb"), {scaleX: 0}, {scaleX: 1, duration: .75, ease: "power2.out"}, .04);
  tl.fromTo(q("#pw"), {clipPath: "inset(100% 0 0 0)", y: 30}, {clipPath: "inset(0% 0 0 0)", y: 0, duration: .32, ease: "expo.out"}, .72);
  tl.to(q("#pc, #pt, #pb, #pw"), {opacity: 0, duration: .14, ease: "power2.in"}, 1.84);""")

    # 6 · VALIDATE — terminal shell/core; each skill types on its word and gets OK
    rows = ''.join(f'<div style="display:flex;align-items:center;justify-content:space-between;height:86px;border-top:2px solid rgba(255,255,255,.08)">'
                   f'<span style="font-family:Mono,monospace;font-weight:700;font-size:44px;color:#fff"><span style="color:{CY}">&gt;</span> <span id="sk{k}t"></span></span>'
                   f'<span id="sk{k}s" style="font-family:Mono,monospace;font-weight:700;font-size:30px;padding:6px 14px;border-radius:10px;color:#fff;background:{GRN}">OK</span></div>'
                   for k in range(3))
    add('sg-skills', 25.75, 29.35,
        '<div id="sh" style="position:absolute;left:96px;top:240px;width:888px;border-radius:30px;padding:2px;'
        'background:linear-gradient(160deg,rgba(255,255,255,.35),rgba(255,255,255,.04) 40%,rgba(0,255,252,.25));box-shadow:0 24px 60px rgba(0,0,0,.45)">'
        '<div style="border-radius:28px;padding:26px 34px 10px;background:rgba(17,22,34,.9);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)">'
        f'<div style="display:flex;align-items:center;gap:12px;font-family:Mono,monospace;font-size:28px;color:#8fa0bf;margin-bottom:10px">'
        f'<span style="width:16px;height:16px;border-radius:50%;background:{RED}"></span><span style="width:16px;height:16px;border-radius:50%;background:{YEL}"></span>'
        f'<span style="width:16px;height:16px;border-radius:50%;background:{GRN}"></span>&nbsp;<span id="skh"></span></div>{rows}</div></div>',
        """  tl.fromTo(q("#sh"), {clipPath: "inset(0 0 100% 0 round 30px)", y: 20}, {clipPath: "inset(0 0 0% 0 round 30px)", y: 0, duration: .45, ease: "expo.out"}, 0);
  typeIn("#skh", "supergeeks --skills", .12, 40);
  var T = [.23, 1.70, 2.73], L = ["pensamento_crítico", "raciocínio_lógico", "concentração"];
  for (var k = 0; k < 3; k++) {
    tl.set(q("#sk" + k + "s"), {opacity: 0, scale: .5}, 0);
    typeIn("#sk" + k + "t", L[k], T[k], 46);
    tl.to(q("#sk" + k + "s"), {opacity: 1, scale: 1, duration: .2, ease: "expo.out"}, T[k] + L[k].length / 46 + .05);
  }
  tl.to(q("#sh"), {clipPath: "inset(100% 0 0 0 round 30px)", duration: .22, ease: "power3.in"}, 3.36);""", hides=False)

    # 7 · FRAGMENTS — "INOVAÇÃO" assembles from slices with an RGB offset
    slices = ''.join(f'<div class="sl" id="sl{k}" style="position:absolute;inset:0;clip-path:inset({k * 20}% 0 {80 - k * 20}% 0)">'
                     f'<div class="t" style="top:300px;font-size:156px">INOVAÇÃO</div></div>' for k in range(5))
    ghosts = (f'<div id="gc" class="t" style="top:300px;font-size:156px;color:{CY};mix-blend-mode:screen;opacity:0;text-shadow:none">INOVAÇÃO</div>'
              f'<div id="gm" class="t" style="top:300px;font-size:156px;color:{MG};mix-blend-mode:screen;opacity:0;text-shadow:none">INOVAÇÃO</div>')
    add('sg-inovacao', 29.7, 31.6,
        ghosts + slices + '<div class="ul" id="iu" style="left:230px;width:620px;top:474px;transform-origin:50% 50%"></div>',
        """  var X = [-420, 380, -300, 460, -360];
  for (var k = 0; k < 5; k++) tl.fromTo(q("#sl" + k), {x: X[k], opacity: 0}, {x: 0, opacity: 1, duration: .34, ease: "expo.out"}, .02 + k * .035);
  tl.fromTo(q("#gc"), {opacity: .9, x: -22}, {opacity: 0, x: 0, duration: .2, ease: "steps(5)"}, .3);
  tl.fromTo(q("#gm"), {opacity: .9, x: 22}, {opacity: 0, x: 0, duration: .2, ease: "steps(5)"}, .3);
  tl.fromTo(q("#iu"), {scaleX: 0}, {scaleX: 1, duration: .36, ease: "expo.out"}, .42);
  for (var j = 0; j < 5; j++) tl.to(q("#sl" + j), {x: -X[j] * .6, opacity: 0, duration: .18, ease: "power3.in"}, 1.62 + j * .015);
  tl.to(q("#iu"), {scaleX: 0, duration: .16, ease: "power3.in"}, 1.62);""")

    # 9 · RELAY — "UNIVERSO MAKER", then a navy band floods the frame into the end card
    add('sg-universo', 43.85, 45.25,
        f'<div id="flood" style="position:absolute;left:0;width:1080px;top:956px;height:8px;background:{NAVY};transform-origin:50% 50%;box-shadow:0 0 22px {CY}"></div>',
        """  tl.fromTo(q("#flood"), {scaleX: 0}, {scaleX: 1, duration: .3, ease: "power3.inOut"}, .9);
  tl.to(q("#flood"), {scaleY: 250, duration: .22, ease: "power3.in"}, 1.16);""", hides=False)

    # 10 · END CARD — logo assembles from slices (signature), × draws, school settles, lockup lands
    sg_slices = ''.join(f'<div class="ls" id="ls{k}" style="position:absolute;inset:0;clip-path:inset({k * 12.5}% 0 {87.5 - k * 12.5}% 0)">'
                        f'<img src="assets/sg-logo-dark.png" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain"/></div>' for k in range(8))
    add('sg-end', 45.21, 48.21,
        '<div id="eg"></div><div id="er"></div>'
        f'<div style="position:absolute;left:170px;top:400px;width:740px;height:252px">{sg_slices}</div>'
        f'<svg id="ex" style="position:absolute;left:500px;top:705px" width="80" height="80" viewBox="0 0 100 100"><path d="M20 20L80 80M80 20L20 80" stroke="{RED}" stroke-width="13" stroke-linecap="round" fill="none" stroke-dasharray="86" stroke-dashoffset="86"/></svg>'
        '<img id="ecm" src="assets/cmc-logo.png" style="position:absolute;left:290px;top:820px;width:500px;height:312px;object-fit:contain"/>'
        '<div class="t" id="eu" style="top:1250px;font-size:96px">UNIVERSO <span class="r">MAKER</span></div>'
        '<div class="ul" id="euu" style="left:340px;width:400px;top:1372px;transform-origin:50% 50%"></div>'
        '<div class="lab" id="es" style="top:1410px;font-size:40px;color:#FFFC00;letter-spacing:2px"></div>',
        """  tl.fromTo(q("#eg"), {opacity: 0}, {opacity: 1, duration: .3}, 0);
  tl.fromTo(q("#er"), {scaleX: 0}, {scaleX: 1, duration: .5, ease: "expo.out"}, 0);
  var SX = [-380, 300, -240, 420, -300, 260, -420, 340];
  for (var k = 0; k < 8; k++) tl.fromTo(q("#ls" + k), {x: SX[k], opacity: 0}, {x: 0, opacity: 1, duration: .42, ease: "expo.out"}, .12 + k * .03);
  tl.to(q("#ex path"), {strokeDashoffset: 0, duration: .3, ease: "power2.inOut"}, .6);
  tl.fromTo(q("#ecm"), {opacity: 0, scale: 1.12, filter: "blur(10px)"}, {opacity: 1, scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out"}, .72);
  tl.fromTo(q("#eu"), {clipPath: "inset(0 0 100% 0)", y: 24}, {clipPath: "inset(0 0 0% 0)", y: 0, duration: .45, ease: "expo.out"}, 1.0);
  tl.fromTo(q("#euu"), {scaleX: 0}, {scaleX: 1, duration: .35, ease: "expo.out"}, 1.25);
  typeIn("#es", "> sejam bem-vindos_", 1.4, 32);""",
        css=f"""
#sg-end-root{{background:radial-gradient(110% 60% at 50% 38%,#25304a 0%,{NAVY} 58%,#0e131d 100%)}}
#sg-end-root #eg{{position:absolute;left:-30%;right:-30%;top:1500px;height:900px;transform:perspective(700px) rotateX(64deg);transform-origin:50% 0;
  background-image:linear-gradient(rgba(0,255,252,.28) 2px,transparent 2px),linear-gradient(90deg,rgba(0,255,252,.28) 2px,transparent 2px);background-size:96px 96px}}
#sg-end-root #er{{position:absolute;left:0;right:0;top:1497px;height:5px;background:linear-gradient(90deg,transparent,{CY},transparent);box-shadow:0 0 20px {CY}}}
""", name='End card SuperGeeks × CMC')
    return entries


if __name__ == '__main__':
    print(json.dumps(build(Path(sys.argv[1])), ensure_ascii=False))
