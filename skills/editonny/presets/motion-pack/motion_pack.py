#!/usr/bin/env python3
"""editonny-fork premium motion pack — brand-agnostic HyperFrames overlay scenes.

The approved SuperGeeks × Colégio Miguel Couto standard (2026-11-18), turned into a library any brand can use.
Colours, fonts and logos come from the project's brand files; what happens when comes from a per-video
`motion_plan.json`. See README.md in this folder for the plan format and the approval workflow.

Usage:
  python3 motion_pack.py --project <PROJECT> --plan <motion_plan.json> [--design-system <video-design-system.yaml>]
Writes compositions/scenes/mp-*.html and replaces the mp-* entries in project.json "scenes" (catalog scenes stay).

System (every beat follows it): a signal rail that reveals a word and becomes its accent underline; inspection
corners that lock onto a real object; display type with one accent word; Mono labels typed in; every beat changes
state; no two neighbouring beats use the same device; titles land and hold still; exits shorter than entrances;
expo.out arrivals, no bounce; never over a face; content inside x 140–940 and y 170–1632 on 1080×1920.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

DEFAULT_BRAND = {
    'accent': '#ED2124', 'ink': '#1B212F', 'highlight': '#FFFC00', 'signal': '#00FFFC', 'glitch': '#FC00FF',
    'success': '#2BC016', 'secondary': '#428CE8', 'display': 'Montserrat', 'mono': 'Mono', 'hand': 'Caveat',
    'logo_primary': 'assets/brand-logo-dark.png', 'logo_icon': 'assets/brand-icon.png', 'logo_partner': '',
}
ROLE_KEYS = {'accent': 'accent', 'text-dark': 'ink', 'caption-highlight': 'highlight', 'glitch': 'signal',
             'success': 'success', 'secondary': 'secondary'}


# --------------------------------------------------------------------------- brand

def load_brand(design_system: Path | None, overrides: dict | None) -> dict:
    brand = dict(DEFAULT_BRAND)
    if design_system and design_system.is_file():
        try:
            import yaml  # noqa: PLC0415
            ds = yaml.safe_load(design_system.read_text(encoding='utf-8')) or {}
        except Exception:  # noqa: BLE001 - yaml missing or invalid: keep defaults, plan overrides still apply
            ds = {}
        glitch_seen = 0
        for c in ds.get('colors') or []:
            role, hexv = str(c.get('role', '')), str(c.get('hex', ''))
            if not re.fullmatch(r'#[0-9A-Fa-f]{6}', hexv):
                continue
            if role == 'glitch':
                brand['signal' if glitch_seen == 0 else 'glitch'] = hexv
                glitch_seen += 1
            elif role in ROLE_KEYS:
                brand[ROLE_KEYS[role]] = hexv
    brand.update({k: v for k, v in (overrides or {}).items() if v})
    return brand


# --------------------------------------------------------------------------- scene shell

def base_css(i, b):
    return f"""
#{i}-root{{position:absolute;inset:0;overflow:hidden;font-family:{b['display']},sans-serif}}
#{i}-root .t{{position:absolute;left:0;width:1080px;text-align:center;font-weight:900;white-space:nowrap;line-height:1;color:#fff;
  text-shadow:0 8px 28px rgba(0,0,0,.45),0 2px 6px rgba(0,0,0,.35)}}
#{i}-root .r{{color:{b['accent']}}}
#{i}-root .lab{{position:absolute;left:0;width:1080px;text-align:center;font-family:{b['mono']},monospace;font-weight:700;font-size:34px;
  letter-spacing:4px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
#{i}-root .rail{{position:absolute;height:6px;border-radius:3px;background:{b['signal']};box-shadow:0 0 18px {b['signal']},0 0 4px #fff}}
#{i}-root .ul{{position:absolute;height:12px;border-radius:6px;background:{b['accent']}}}
#{i}-root .corner{{position:absolute;width:64px;height:64px;border:0 solid #fff}}
#{i}-root svg.d path,#{i}-root svg.d circle{{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;stroke-linejoin:round;
  stroke-dasharray:1;stroke-dashoffset:1;filter:drop-shadow(0 3px 6px rgba(0,0,0,.45))}}
#{i}-root .hand{{position:absolute;font-family:{b['hand']},cursive;font-weight:700;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.5)}}
"""


def scene(i, dur, body, script, b, css=''):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><title>motion-pack · {i}</title></head>
<body>
<template id="{i}-template">
<style>{base_css(i, b)}{css}</style>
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
{script}
  tl.to({{}}, {{ duration: D }}, 0);
  window.__timelines["{i}"] = tl;
}})();
</script>
</template>
</body></html>
"""


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def js(s):
    return json.dumps(str(s), ensure_ascii=False)


def P(d):
    return f'<path pathLength="1" d="{d}"/>'


def svg(cls, x, y, w, h, inner, extra=''):
    return f'<svg class="{cls}" style="position:absolute;left:{x}px;top:{y}px;overflow:visible{extra}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'


def draw_all(sel, t, dur=.5, stagger=.04):
    return f'  tl.to(q("{sel} path, {sel} circle"), {{strokeDashoffset: 0, duration: {dur}, ease: "power2.inOut", stagger: {stagger}}}, {t});\n'


ICONS = {
    'bulb': ((200, 240), P('M60 150 C20 120 10 70 40 38 C70 6 130 6 160 38 C190 70 180 120 140 150 L132 182 L68 182 Z') + P('M74 204 L126 204') + P('M84 226 L116 226') + P('M84 118 L100 150 L116 118')),
    'gear': ((120, 120), '<circle pathLength="1" cx="60" cy="60" r="34"/><circle pathLength="1" cx="60" cy="60" r="12"/>' + ''.join(
        P(f'M{60 + 34 * math.cos(a):.1f} {60 + 34 * math.sin(a):.1f} L{60 + 52 * math.cos(a):.1f} {60 + 52 * math.sin(a):.1f}') for a in [k * math.pi / 4 for k in range(8)])),
    'star': ((100, 100), P('M50 4 L62 38 L98 38 L69 60 L80 96 L50 74 L20 96 L31 60 L2 38 L38 38 Z')),
    'spiral': ((130, 120), P('M60 60 C60 50 74 50 74 62 C74 78 50 80 46 62 C42 40 72 32 86 50 C102 72 84 100 60 100 C30 100 16 72 24 48')),
    'pencil': ((130, 120), P('M20 110 L30 80 L96 14 L116 34 L50 100 Z') + P('M86 24 L106 44') + P('M20 110 L44 104')),
    'robot': ((160, 160), P('M30 50 L130 50 L130 140 L30 140 Z') + P('M80 50 L80 22') + '<circle pathLength="1" cx="80" cy="16" r="8"/>'
              + '<circle pathLength="1" cx="56" cy="88" r="12"/><circle pathLength="1" cx="104" cy="88" r="12"/>' + P('M56 118 L104 118') + P('M30 92 L12 92') + P('M130 92 L148 92')),
    'chip': ((160, 160), P('M40 40 L120 40 L120 120 L40 120 Z') + P('M62 62 L98 62 L98 98 L62 98 Z')
             + ''.join(P(f'M{x} 40 L{x} 20') + P(f'M{x} 120 L{x} 140') for x in (58, 80, 102)) + ''.join(P(f'M40 {y} L20 {y}') + P(f'M120 {y} L140 {y}') for y in (58, 80, 102))),
    'code': ((160, 120), P('M40 20 L10 60 L40 100') + P('M120 20 L150 60 L120 100') + P('M92 14 L68 106')),
}


# --------------------------------------------------------------------------- beats
# Every beat returns (body, script, css). Times inside a beat are seconds from its own start.

def beat_scan_title(b, p):
    """Signal rail sweeps down and reveals a title; it lands as the accent underline; a Mono label types above."""
    size, top = int(p.get('size', 128)), int(p.get('top', 300))
    out = float(p['end']) - float(p['start']) - .34
    body = (f'<div class="lab" id="nl" style="top:{top - 50}px"></div>'
            f'<div class="t" id="nt" style="top:{top}px;font-size:{size}px">{esc(p["text"])}</div>'
            f'<div class="rail" id="nr" style="left:120px;width:840px;top:{top}px"></div>'
            f'<div class="ul" id="nu" style="left:250px;width:580px;top:{top + int(size * 1.12)}px;transform-origin:0 50%"></div>')
    script = f"""  typeIn("#nl", {js(p.get('label', ''))}, .0, 30);
  tl.fromTo(q("#nr"), {{opacity: 0, y: 0, scaleX: .2}}, {{opacity: 1, scaleX: 1, duration: .12, ease: "power2.out"}}, .12);
  tl.to(q("#nr"), {{y: {int(size * 1.06)}, duration: .42, ease: "power3.inOut"}}, .18);
  tl.fromTo(q("#nt"), {{clipPath: "inset(0 0 100% 0)"}}, {{clipPath: "inset(0 0 0% 0)", duration: .42, ease: "power3.inOut"}}, .18);
  tl.to(q("#nr"), {{opacity: 0, duration: .1}}, .62);
  tl.fromTo(q("#nu"), {{scaleX: 0}}, {{scaleX: 1, duration: .38, ease: "expo.out"}}, .58);
  tl.to(q("#nt"), {{clipPath: "inset(0 0 100% 0)", duration: .2, ease: "power3.in"}}, {out});
  tl.to(q("#nu"), {{scaleX: 0, transformOrigin: "100% 50%", duration: .18, ease: "power3.in"}}, {out});
  tl.to(q("#nl"), {{opacity: 0, duration: .12}}, {out + .04});"""
    return body, script, ''


def beat_doodle_burst(b, p):
    """Creativity: a bulb draws on and lights up, rays, hand-drawn doodles around the edges, handwritten word, accent tag."""
    bx, by = p.get('bulb', [680, 170])
    tag = p.get('tag', '+CRIATIVO')
    tx, ty = p.get('tag_pos', [150, 1090])
    hand = p.get('hand', 'ideias!')
    out = float(p['end']) - float(p['start']) - .25
    cx, cy = bx + 100, by + 130
    rays = ''.join(f'<div class="ray" style="position:absolute;left:{cx}px;top:{cy}px;width:6px;height:120px;border-radius:3px;background:{b["highlight"]};'
                   f'transform-origin:3px 0;transform:rotate({a}deg) translateY(150px);box-shadow:0 0 14px {b["highlight"]}"></div>' for a in range(0, 360, 30))
    doodles = [('gear', 70, 640), ('star', 880, 560), ('spiral', 860, 900), ('pencil', 60, 960)]
    body = (f'<div id="glow" style="position:absolute;left:{cx - 180}px;top:{cy - 180}px;width:360px;height:360px;border-radius:50%;'
            f'background:radial-gradient(circle,{b["highlight"]}bf 0%,{b["highlight"]}40 40%,transparent 70%)"></div>' + rays
            + svg('d bulb', bx, by, 200, 240, ICONS['bulb'][1])
            + ''.join(svg(f'd ic{k}', x, y, *ICONS[n][0], ICONS[n][1]) for k, (n, x, y) in enumerate(doodles))
            + f'<div class="hand" id="idea" style="left:{bx - 70}px;top:{by + 280}px;font-size:96px;transform:rotate(-6deg)">{esc(hand)}</div>'
            + f'<div id="ct" style="position:absolute;left:{tx}px;top:{ty}px"><div style="background:{b["accent"]};color:#fff;font-weight:900;font-size:76px;line-height:1;'
              f'padding:12px 24px 14px;border-radius:14px;box-shadow:0 14px 34px rgba(0,0,0,.35)">{esc(tag)}</div></div>')
    script = ('  tl.fromTo(q("#glow"), {opacity: 0, scale: .3}, {opacity: 1, scale: 1, duration: .5, ease: "expo.out"}, .35);\n'
              + draw_all('.bulb', .0, .45, .05)
              + '  tl.fromTo(q(".ray"), {opacity: 0, scaleY: 0}, {opacity: 1, scaleY: 1, duration: .3, ease: "expo.out", stagger: .015}, .38);\n'
              + f'  tl.to(q(".bulb path"), {{stroke: "{b["highlight"]}", duration: .12}}, .4);\n'
              + ''.join(draw_all(f'.ic{k}', .55 + k * .15, .45) for k in range(len(doodles)))
              + f"""  tl.fromTo(q("#idea"), {{clipPath: "inset(0 100% 0 0)"}}, {{clipPath: "inset(0 0% 0 0)", duration: .45, ease: "power2.out"}}, .6);
  tl.fromTo(q("#ct"), {{clipPath: "inset(0 100% 0 0)", x: -20}}, {{clipPath: "inset(0 0% 0 0)", x: 0, duration: .4, ease: "expo.out"}}, .75);
  tl.to(q("svg.d, #idea, .ray, #glow"), {{opacity: 0, duration: .18, ease: "power2.in"}}, {out});
  tl.to(q("#ct"), {{clipPath: "inset(0 0 0 100%)", duration: .18, ease: "power3.in"}}, {out});""")
    return body, script, ''


def beat_lock_tag(b, p):
    """Inspection corners close onto a real object in the footage; a Mono label types; an accent tag attaches."""
    x, y, w, h = p.get('box', [100, 150, 430, 330])
    tx, ty = p.get('tag_pos', [150, y + h + 22])
    out = float(p['end']) - float(p['start']) - .22
    spec = [('tl', x, y, 'top', 'left'), ('tr', x + w - 64, y, 'top', 'right'), ('bl', x, y + h - 64, 'bottom', 'left'), ('br', x + w - 64, y + h - 64, 'bottom', 'right')]
    corners = ''.join(f'<div class="corner cc" id="cc-{k}" style="left:{cx}px;top:{cy}px;border-{a}-width:7px;border-{c}-width:7px;border-color:#fff"></div>' for k, cx, cy, a, c in spec)
    body = (corners + f'<div id="ct" style="position:absolute;left:{tx}px;top:{ty}px"><div style="background:{b["accent"]};color:#fff;font-weight:900;font-size:62px;line-height:1;padding:12px 22px 14px;border-radius:14px">{esc(p.get("tag", ""))}</div></div>'
            f'<div class="lab" id="cl" style="left:{x}px;width:600px;top:{y - 52}px;text-align:left;font-size:28px;color:{b["signal"]}"></div>')
    script = f"""  var C = [["#cc-tl", -60, -60], ["#cc-tr", 60, -60], ["#cc-bl", -60, 60], ["#cc-br", 60, 60]];
  for (var k = 0; k < 4; k++) tl.fromTo(q(C[k][0]), {{x: C[k][1] * 2.2, y: C[k][2] * 2.2, opacity: 0}}, {{x: 0, y: 0, opacity: 1, duration: .45, ease: "expo.out"}}, .02);
  tl.to(q(".cc"), {{borderColor: "{b['signal']}", duration: .08}}, .46);
  typeIn("#cl", {js(p.get('label', 'OBJETO_DETECTADO'))}, .3, 46);
  tl.fromTo(q("#ct"), {{clipPath: "inset(0 100% 0 0)"}}, {{clipPath: "inset(0 0% 0 0)", duration: .38, ease: "expo.out"}}, .55);
  tl.to(q(".cc"), {{opacity: 0, scale: 1.25, duration: .16, ease: "power3.in"}}, {out});
  tl.to(q("#ct"), {{clipPath: "inset(0 0 0 100%)", duration: .18, ease: "power3.in"}}, {out});
  tl.to(q("#cl"), {{opacity: 0, duration: .1}}, {out});"""
    return body, script, ''


def beat_assemble(b, p):
    """Two words fly in from opposite sides and lock; a code-style label types above."""
    w1, w2 = p['words']
    top = int(p.get('top', 980))
    out = float(p['end']) - float(p['start']) - .25
    body = (f'<div class="lab" id="ml" style="top:{top - 50}px;color:{b["signal"]}"></div>'
            f'<div class="t" id="m1" style="top:{top}px;font-size:120px">{esc(w1)}</div>'
            f'<div class="t r" id="m2" style="top:{top + 120}px;font-size:150px;text-shadow:0 10px 30px rgba(0,0,0,.35)">{esc(w2)}</div>')
    script = f"""  typeIn("#ml", {js(p.get('label', ''))}, .0, 44);
  tl.fromTo(q("#m1"), {{x: -700, filter: "blur(14px)"}}, {{x: 0, filter: "blur(0px)", duration: .5, ease: "expo.out"}}, .12);
  tl.fromTo(q("#m2"), {{x: 700, filter: "blur(14px)"}}, {{x: 0, filter: "blur(0px)", duration: .5, ease: "expo.out"}}, .2);
  tl.to(q("#m1"), {{x: 640, filter: "blur(10px)", duration: .22, ease: "power3.in"}}, {out});
  tl.to(q("#m2"), {{x: -640, filter: "blur(10px)", duration: .22, ease: "power3.in"}}, {out + .02});
  tl.to(q("#ml"), {{opacity: 0, duration: .1}}, {out + .02});"""
    return body, script, ''


def beat_roll_range(b, p):
    """A range: the first value stays, the last one rolls like a slot machine and locks; label below."""
    first, rolls, mid, label, unit = p['first'], p['rolls'], p.get('mid', 'AO'), p.get('label', ''), p.get('unit', '')
    out = float(p['end']) - float(p['start']) - .17
    roll = ''.join(f'<div style="height:170px;line-height:170px">{esc(r)}</div>' for r in rolls)
    body = (f'<div class="lab" id="al" style="top:250px">{esc(label)}</div>'
            '<div id="ar" style="position:absolute;left:0;width:1080px;top:300px;display:flex;justify-content:center;align-items:center;gap:28px">'
            f'<div class="t" style="position:static;width:auto;font-size:150px">{esc(first)}</div>'
            f'<div class="t" style="position:static;width:auto;font-size:72px">{esc(mid)}</div>'
            f'<div style="height:170px;overflow:hidden"><div id="roll" class="t r" style="position:static;width:auto;font-size:150px">{roll}</div></div></div>'
            '<div class="ul" id="au" style="left:300px;width:480px;top:490px;transform-origin:0 50%"></div>'
            f'<div class="lab" id="ano" style="top:520px;font-size:44px">{esc(unit)}</div>')
    script = f"""  tl.fromTo(q("#ar"), {{opacity: 0, filter: "blur(10px)"}}, {{opacity: 1, filter: "blur(0px)", duration: .2, ease: "power2.out"}}, 0);
  tl.fromTo(q("#roll"), {{y: 0}}, {{y: {-170 * (len(rolls) - 1)}, duration: .62, ease: "power3.inOut"}}, .1);
  tl.fromTo(q("#au"), {{scaleX: 0}}, {{scaleX: 1, duration: .32, ease: "expo.out"}}, .7);
  tl.fromTo(q("#ano"), {{clipPath: "inset(0 50% 0 50%)"}}, {{clipPath: "inset(0 0% 0 0%)", duration: .3, ease: "expo.out"}}, .78);
  tl.to(q("#ar, #au, #ano, #al"), {{opacity: 0, duration: .14, ease: "power2.in"}}, {out});"""
    return body, script, ''


def beat_count_blocks(b, p):
    """A number counts up while N segments light up in the accent colour; the word lands with the underline."""
    value, suffix, word, n = int(p.get('value', 100)), p.get('suffix', '%'), p.get('word', ''), int(p.get('segments', 10))
    out = float(p['end']) - float(p['start']) - .15
    left = 540 - (n * 62 - 12) // 2
    segs = ''.join(f'<div class="sg" style="position:absolute;left:{left + k * 62}px;top:470px;width:50px;height:34px;border-radius:8px;background:rgba(255,255,255,.22)"></div>' for k in range(n))
    body = (f'<div class="t" id="pc" style="top:270px;font-size:176px"><span id="pn">0</span><span class="r">{esc(suffix)}</span></div>' + segs
            + f'<div class="t" id="pw" style="top:530px;font-size:96px">{esc(word)}</div><div class="ul" id="pu" style="left:330px;width:420px;top:640px;transform-origin:50% 50%"></div>')
    script = f"""  var o = {{n: 0}};
  tl.fromTo(q("#pc"), {{opacity: 0, filter: "blur(10px)"}}, {{opacity: 1, filter: "blur(0px)", duration: .18, ease: "power2.out"}}, 0);
  tl.to(o, {{n: {value}, duration: .8, ease: "power2.inOut", onUpdate: function () {{ var el = document.querySelector(q("#pn")); if (el) el.textContent = Math.round(o.n); }}}}, .06);
  tl.fromTo(q(".sg"), {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: .12, ease: "power2.out", stagger: .025}}, 0);
  tl.to(q(".sg"), {{backgroundColor: "{b['accent']}", boxShadow: "0 0 16px {b['accent']}a6", duration: .06, stagger: {.78 / n:.3f}}}, .1);
  tl.fromTo(q("#pw"), {{clipPath: "inset(0 0 100% 0)", y: 24}}, {{clipPath: "inset(0 0 0% 0)", y: 0, duration: .36, ease: "expo.out"}}, .86);
  tl.fromTo(q("#pu"), {{scaleX: 0}}, {{scaleX: 1, duration: .32, ease: "expo.out"}}, 1.0);
  tl.to(q("#pc, .sg, #pw, #pu"), {{opacity: 0, duration: .14, ease: "power2.in"}}, {out});"""
    return body, script, ''


def beat_terminal_list(b, p):
    """Terminal shell/core card; each item types on its spoken word (at = seconds from beat start) and gets OK."""
    items = p['items']
    out = float(p['end']) - float(p['start']) - .24
    rows = ''.join(f'<div style="display:flex;align-items:center;justify-content:space-between;height:86px;border-top:2px solid rgba(255,255,255,.08)">'
                   f'<span style="font-family:{b["mono"]},monospace;font-weight:700;font-size:44px;color:#fff"><span style="color:{b["signal"]}">&gt;</span> <span id="sk{k}t"></span></span>'
                   f'<span id="sk{k}s" style="font-family:{b["mono"]},monospace;font-weight:700;font-size:30px;padding:6px 14px;border-radius:10px;color:#fff;background:{b["success"]}">OK</span></div>'
                   for k in range(len(items)))
    body = ('<div id="sh" style="position:absolute;left:120px;top:240px;width:840px;border-radius:30px;padding:2px;'
            f'background:linear-gradient(160deg,rgba(255,255,255,.35),rgba(255,255,255,.04) 40%,{b["signal"]}40);box-shadow:0 24px 60px rgba(0,0,0,.45)">'
            '<div style="border-radius:28px;padding:26px 34px 10px;background:rgba(17,22,34,.9);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)">'
            f'<div style="display:flex;align-items:center;gap:12px;font-family:{b["mono"]},monospace;font-size:28px;color:#8fa0bf;margin-bottom:10px">'
            f'<span style="width:16px;height:16px;border-radius:50%;background:{b["accent"]}"></span><span style="width:16px;height:16px;border-radius:50%;background:{b["highlight"]}"></span>'
            f'<span style="width:16px;height:16px;border-radius:50%;background:{b["success"]}"></span>&nbsp;<span id="skh"></span></div>{rows}</div></div>')
    script = (f'  tl.fromTo(q("#sh"), {{clipPath: "inset(0 0 100% 0 round 30px)", y: 20}}, {{clipPath: "inset(0 0 0% 0 round 30px)", y: 0, duration: .45, ease: "expo.out"}}, 0);\n'
              f'  typeIn("#skh", {js(p.get("command", "$ run"))}, .12, 40);\n'
              + ''.join(f'  tl.set(q("#sk{k}s"), {{opacity: 0, scale: .5}}, 0);\n  typeIn("#sk{k}t", {js(it["text"])}, {it["at"]}, 46);\n'
                        f'  tl.to(q("#sk{k}s"), {{opacity: 1, scale: 1, duration: .2, ease: "expo.out"}}, {float(it["at"]) + len(it["text"]) / 46 + .05:.2f});\n' for k, it in enumerate(items))
              + f'  tl.to(q("#sh"), {{clipPath: "inset(100% 0 0 0 round 30px)", duration: .22, ease: "power3.in"}}, {out});')
    return body, script, ''


def beat_circuit_tech(b, p):
    """Technology: circuit traces draw in from the edges with light pulses into a chip; robot and </> draw on; label types."""
    out = float(p['end']) - float(p['start']) - .2
    traces = ''
    for k, (y, side) in enumerate([(820, 'l'), (900, 'r'), (980, 'l'), (1060, 'r'), (760, 'r'), (1120, 'l')]):
        if side == 'l':
            d = f'M0 {y} L{180 + k * 10} {y} L{260 + k * 6} {950 + (y - 950) // 3} L420 {950 + (y - 950) // 4}'
        else:
            d = f'M1080 {y} L{900 - k * 10} {y} L{820 - k * 6} {950 + (y - 950) // 3} L660 {950 + (y - 950) // 4}'
        traces += f'<path class="tr" pathLength="1" d="{d}" style="fill:none;stroke:{b["signal"]};stroke-width:5;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1;filter:drop-shadow(0 0 8px {b["signal"]})"/>'
        traces += f'<circle class="pulse" r="9" fill="#fff" style="filter:drop-shadow(0 0 10px {b["signal"]});offset-path:path(\'{d}\');offset-distance:0%;opacity:0"/>'
    body = (f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">{traces}</svg>'
            + svg('d chip', 460, 870, 160, 160, ICONS['chip'][1]) + svg('d robot', 780, 1000, 160, 160, ICONS['robot'][1]) + svg('d code', 150, 1010, 160, 120, ICONS['code'][1])
            + '<div class="lab" id="tl1" style="top:1150px;font-size:36px;color:#fff"></div>')
    script = ('  tl.to(q(".tr"), {strokeDashoffset: 0, duration: .55, ease: "power2.inOut", stagger: .05}, 0);\n'
              '  tl.fromTo(q(".pulse"), {opacity: 1, offsetDistance: "0%"}, {offsetDistance: "100%", duration: .6, ease: "power1.in", stagger: .05, immediateRender: false}, .45);\n'
              '  tl.to(q(".pulse"), {opacity: 0, duration: .1}, 1.15);\n'
              + draw_all('.chip', .55, .5, .02) + f'  tl.to(q(".chip path"), {{stroke: "{b["signal"]}", duration: .1}}, 1.1);\n'
              + draw_all('.robot', .75, .5) + draw_all('.code', .9, .4)
              + '  tl.fromTo(q(".robot"), {rotation: 0}, {rotation: 8, duration: .18, ease: "sine.inOut", yoyo: true, repeat: 3, transformOrigin: "50% 100%"}, 1.3);\n'
              + f'  typeIn("#tl1", {js(p.get("label", "CÓDIGO + ROBÓTICA"))}, .85, 34);\n'
              + f'  tl.to(q("svg, #tl1"), {{opacity: 0, duration: .16, ease: "power2.in"}}, {out});')
    return body, script, ''


def beat_prism_word(b, p):
    """A light beam sweeps a word in (low, over bodies), prism gradient fill, particle burst, accent underline."""
    word, size = p['text'], int(p.get('size', 150))
    top = int(p.get('top', 1000))
    out = float(p.get('out', float(p['end']) - float(p['start']) - .22))
    rng = random.Random(int(p.get('seed', 7)))
    dots = ''.join(f'<div class="sp" style="position:absolute;left:{540 + rng.randint(-60, 60)}px;top:{top + 60 + rng.randint(-30, 30)}px;width:{s}px;height:{s}px;border-radius:50%;'
                   f'background:{rng.choice([b["highlight"], b["signal"], "#fff", b["accent"]])}" data-x="{rng.randint(-460, 460)}" data-y="{rng.randint(-300, 260)}"></div>'
                   for s in [rng.randint(8, 16) for _ in range(26)])
    body = (dots + f'<div id="beam" style="position:absolute;left:-300px;top:{top - 40}px;width:260px;height:260px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);transform:skewX(-20deg);mix-blend-mode:screen;opacity:0"></div>'
            + f'<div class="t" id="iw" style="top:{top + (150 - size) // 2}px;font-size:{size}px;background:linear-gradient(90deg,#fff 0%,{b["highlight"]} 30%,#fff 50%,{b["signal"]} 75%,#fff 100%);'
              f'background-size:300% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 8px 24px rgba(0,0,0,.5))">{esc(word)}</div>'
            + f'<div class="ul" id="iu" style="left:230px;width:620px;top:{top + 172}px;transform-origin:50% 50%"></div>')
    script = f"""  tl.fromTo(q("#iw"), {{clipPath: "inset(0 100% 0 0)"}}, {{clipPath: "inset(0 0% 0 0)", duration: .45, ease: "power3.inOut"}}, .02);
  tl.fromTo(q("#beam"), {{x: 0, opacity: .9}}, {{x: 1500, duration: .5, ease: "power3.inOut"}}, .02);
  tl.fromTo(q("#iw"), {{backgroundPosition: "100% 0"}}, {{backgroundPosition: "0% 0", duration: 1.6, ease: "power1.inOut"}}, .1);
  document.querySelectorAll(q(".sp")).forEach(function (el, k) {{
    tl.fromTo(el, {{x: 0, y: 0, opacity: 0, scale: .2}}, {{x: +el.dataset.x, y: +el.dataset.y, opacity: 1, scale: 1, duration: .7, ease: "expo.out"}}, .38 + k * .006);
    tl.to(el, {{opacity: 0, duration: .4, ease: "power1.in"}}, 1.0 + k * .01);
  }});
  tl.fromTo(q("#iu"), {{scaleX: 0}}, {{scaleX: 1, duration: .36, ease: "expo.out"}}, .45);
  tl.to(q("#iw"), {{clipPath: "inset(0 0 0 100%)", duration: .2, ease: "power3.in"}}, {out});
  tl.to(q("#iu"), {{scaleX: 0, duration: .16, ease: "power3.in"}}, {out});"""
    return body, script, ''


def beat_iris(b, p):
    """Transition into the end card: a starry circle opens from the centre with a signal-coloured ring."""
    rng = random.Random(11)
    st2 = ''.join(f'<div style="position:absolute;left:{rng.randint(0, 1080)}px;top:{rng.randint(0, 1920)}px;width:{s}px;height:{s}px;border-radius:50%;background:#fff;opacity:{rng.choice([.4, .7, 1])}"></div>'
                  for s in [rng.choice([2, 3, 3, 4]) for _ in range(90)])
    body = (f'<div id="iris" style="position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 40%,#1d2640 0%,#0d1220 60%,#05070d 100%);clip-path:circle(0% at 50% 45%)">{st2}</div>'
            f'<div id="ring" style="position:absolute;left:540px;top:864px;width:0;height:0;border-radius:50%;box-shadow:0 0 0 4px {b["signal"]},0 0 30px 6px {b["signal"]}99"></div>')
    script = """  tl.to(q("#iris"), {clipPath: "circle(120% at 50% 45%)", duration: .38, ease: "power3.in"}, .02);
  tl.fromTo(q("#ring"), {width: 0, height: 0, x: 0, y: 0, opacity: 1}, {width: 2400, height: 2400, x: -1200, y: -1200, opacity: 0, duration: .38, ease: "power3.in"}, .02);"""
    return body, script, ''


def beat_space_endcard(b, p):
    """Premium space end card: nebulae, twinkling stars, a ringed planet, a moon, an orbit with brand icons around the
    primary logo (assembles from slices — the signature moment), ×, partner logo, title with accent word, typed sub."""
    title, accent = p.get('title', ['UNIVERSO', 'MAKER'])
    sub = p.get('sub', '> sejam bem-vindos_')
    logo, partner = p.get('logo', b['logo_primary']), p.get('partner', b['logo_partner'])
    rng = random.Random(21)
    stars = ''.join(f'<div class="st" style="position:absolute;left:{rng.randint(0, 1080)}px;top:{rng.randint(0, 1920)}px;width:{s}px;height:{s}px;border-radius:50%;background:#fff;opacity:{rng.choice([.35, .55, .8, 1])}"></div>'
                    for s in [rng.choice([2, 2, 3, 3, 4, 5]) for _ in range(150)])
    icons = ''.join(f'<div class="oi" id="oi{k}" style="position:absolute;left:540px;top:560px;width:0;height:0">'
                    f'<svg class="d oic" style="position:absolute;left:-36px;top:-36px;overflow:visible" width="72" height="72" viewBox="0 0 {ICONS[n][0][0]} {ICONS[n][0][1]}">{ICONS[n][1]}</svg></div>'
                    for k, n in enumerate(p.get('orbit_icons', ['gear', 'robot', 'bulb', 'code'])))
    n_icons = len(p.get('orbit_icons', ['gear', 'robot', 'bulb', 'code']))
    slices = ''.join(f'<div class="ls" id="ls{k}" style="position:absolute;inset:0;clip-path:inset({k * 12.5}% 0 {87.5 - k * 12.5}% 0)">'
                     f'<img src="{esc(logo)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain"/></div>' for k in range(8))
    partner_html = (f'<svg id="ex" style="position:absolute;left:505px;top:745px" width="70" height="70" viewBox="0 0 100 100"><path d="M20 20L80 80M80 20L20 80" stroke="{b["accent"]}" stroke-width="13" stroke-linecap="round" fill="none" stroke-dasharray="86" stroke-dashoffset="86"/></svg>'
                    + (f'<div id="ecm" style="position:absolute;left:270px;top:860px;width:540px;height:270px;border-radius:36px;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center">'
                     f'<img src="{esc(partner)}" style="width:470px;height:220px;object-fit:contain"/></div>' if p.get('partner_plate') else
                     f'<img id="ecm" src="{esc(partner)}" style="position:absolute;left:300px;top:840px;width:480px;height:300px;object-fit:contain;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))"/>')) if partner else ''
    body = ('<div id="world" style="position:absolute;inset:0">'
            f'<div id="neb1" style="position:absolute;left:-200px;top:-150px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,{b["accent"]}73,transparent 65%)"></div>'
            f'<div id="neb2" style="position:absolute;left:400px;top:1100px;width:1000px;height:1000px;border-radius:50%;background:radial-gradient(circle,{b["secondary"]}73,transparent 65%)"></div>'
            f'<div style="position:absolute;left:150px;top:500px;width:800px;height:500px;border-radius:50%;background:radial-gradient(ellipse,{b["signal"]}1f,transparent 70%)"></div>'
            + stars
            + f'<div id="pl1" style="position:absolute;left:-90px;top:1380px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ffffff55,{b["accent"]} 45%,#00000088 100%);box-shadow:0 0 60px {b["accent"]}80"></div>'
            + f'<div id="pl1r" style="position:absolute;left:-200px;top:1500px;width:540px;height:90px;border-radius:50%;border:6px solid {b["highlight"]}bf;transform:rotate(-14deg)"></div>'
            + f'<div id="pl2" style="position:absolute;left:880px;top:250px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ffffffaa,{b["highlight"]} 50%,#00000066 100%);box-shadow:0 0 40px {b["highlight"]}73"></div>'
            + f'<div id="orb1" style="position:absolute;left:90px;top:440px;width:900px;height:240px;border-radius:50%;border:3px solid {b["signal"]}73;transform:rotate(-8deg)"></div>'
            + '<div id="orb2" style="position:absolute;left:150px;top:470px;width:780px;height:180px;border-radius:50%;border:2px dashed rgba(255,255,255,.35);transform:rotate(6deg)"></div></div>'
            + icons
            + f'<div style="position:absolute;left:190px;top:440px;width:700px;height:238px">{slices}<img id="lsfull" src="{esc(logo)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;opacity:0"/></div>'
            + partner_html
            + f'<div class="t" id="eu" style="top:1244px;font-size:{int(p.get("title_size", 74))}px;text-shadow:0 0 30px {b["signal"]}59,0 8px 28px rgba(0,0,0,.5)">{esc(title)} <span class="r">{esc(accent)}</span></div>'
            + '<div class="ul" id="euu" style="left:330px;width:420px;top:1362px;transform-origin:50% 50%"></div>'
            + f'<div class="lab" id="es" style="top:1400px;font-size:40px;color:{b["highlight"]};letter-spacing:2px"></div>')
    script = (f"""  tl.fromTo(q("#world"), {{scale: 1.25, opacity: 0}}, {{scale: 1, opacity: 1, duration: 1.1, ease: "expo.out"}}, 0);
  tl.fromTo(q("#neb1"), {{x: -40}}, {{x: 40, duration: D, ease: "none"}}, 0);
  tl.fromTo(q("#neb2"), {{x: 40}}, {{x: -40, duration: D, ease: "none"}}, 0);
  tl.fromTo(q("#pl1"), {{x: -80, rotation: 0}}, {{x: 0, rotation: 20, duration: D, ease: "power2.out"}}, 0);
  tl.fromTo(q("#pl1r"), {{x: -80}}, {{x: 0, duration: D, ease: "power2.out"}}, 0);
  tl.fromTo(q("#pl2"), {{y: -40, scale: .7}}, {{y: 0, scale: 1, duration: D, ease: "power2.out"}}, 0);
  tl.fromTo(q("#orb1, #orb2"), {{scale: .4, opacity: 0}}, {{scale: 1, opacity: 1, duration: .8, ease: "expo.out", stagger: .08}}, .15);
  document.querySelectorAll(q(".st")).forEach(function (el, k) {{ var o = +el.style.opacity; tl.to(el, {{opacity: o * .25, duration: .2}}, .4 + (k * 37 % 300) / 100); tl.to(el, {{opacity: o, duration: .2}}, .6 + (k * 37 % 300) / 100); }});
  var SX = [-380, 300, -240, 420, -300, 260, -420, 340];
  for (var k = 0; k < 8; k++) tl.fromTo(q("#ls" + k), {{x: SX[k], opacity: 0}}, {{x: 0, opacity: 1, duration: .42, ease: "expo.out"}}, .25 + k * .03);
  tl.set(q("#lsfull"), {{opacity: 1}}, .89);
  tl.set(q(".ls"), {{opacity: 0}}, .9);
  var A0 = [200, 290, 20, 110, 65, 245];
  for (var j = 0; j < {n_icons}; j++) {{
    (function (p, el) {{
      tl.to(p, {{a: p.a + 140, duration: D - .3, ease: "none", onUpdate: function () {{
        var r = p.a * Math.PI / 180; if (el) gsap.set(el, {{x: 450 * Math.cos(r), y: 120 * Math.sin(r) - 30 * Math.cos(r)}});
      }}}}, .3);
    }})({{a: A0[j]}}, document.querySelector(q("#oi" + j)));
  }}
  tl.to(q(".oic path, .oic circle"), {{strokeDashoffset: 0, duration: .5, ease: "power2.inOut", stagger: .01}}, .45);
"""
              + ('  tl.to(q("#ex path"), {strokeDashoffset: 0, duration: .3, ease: "power2.inOut"}, .75);\n'
                 '  tl.fromTo(q("#ecm"), {opacity: 0, scale: 1.15, filter: "blur(10px)"}, {opacity: 1, scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out"}, .85);\n' if partner else '')
              + f"""  tl.fromTo(q("#eu"), {{clipPath: "inset(0 0 100% 0)", y: 24}}, {{clipPath: "inset(0 0 0% 0)", y: 0, duration: .45, ease: "expo.out"}}, 1.15);
  tl.fromTo(q("#euu"), {{scaleX: 0}}, {{scaleX: 1, duration: .35, ease: "expo.out"}}, 1.4);
  typeIn("#es", {js(sub)}, 1.55, 32);""")
    css = (f'#ID-root{{background:radial-gradient(120% 70% at 50% 40%,#1d2640 0%,#0d1220 60%,#05070d 100%)}}\n'
           f'#ID-root svg.d.oic path,#ID-root svg.d.oic circle{{stroke:{b["signal"]};stroke-width:9}}')
    return body, script, css


BEATS = {'scan_title': beat_scan_title, 'doodle_burst': beat_doodle_burst, 'lock_tag': beat_lock_tag, 'assemble': beat_assemble,
         'roll_range': beat_roll_range, 'count_blocks': beat_count_blocks, 'terminal_list': beat_terminal_list,
         'circuit_tech': beat_circuit_tech, 'prism_word': beat_prism_word, 'iris': beat_iris, 'space_endcard': beat_space_endcard}
# Captions stay on for these (the beat does not repeat the spoken words or sits away from the caption row)
KEEP_CAPTIONS = {'scan_title', 'roll_range', 'terminal_list', 'iris'}


def build(project: Path, plan: dict, brand: dict) -> list[dict]:
    out = project / 'compositions' / 'scenes'
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('mp-*.html'):
        old.unlink()
    entries = []
    for n, beat in enumerate(plan['beats']):
        kind = beat['type']
        if kind not in BEATS:
            raise SystemExit(f'Unknown beat type {kind!r}. Use one of: {", ".join(BEATS)}')
        i = f'mp-{n:02d}-{kind.replace("_", "-")}'
        dur = round(float(beat['end']) - float(beat['start']), 3)
        body, script, css = BEATS[kind](brand, beat)
        (out / f'{i}.html').write_text(scene(i, dur, body, script, brand, css.replace('ID-root', f'{i}-root')), encoding='utf-8')
        entries.append({'file': f'compositions/scenes/{i}.html', 'start': float(beat['start']), 'end': float(beat['end']),
                        'name': beat.get('name', i), 'hidesCaptions': beat.get('hidesCaptions', kind not in KEEP_CAPTIONS)})
    return entries


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--plan', required=True, type=Path)
    ap.add_argument('--design-system', type=Path, default=None)
    a = ap.parse_args()
    plan = json.loads(a.plan.read_text(encoding='utf-8'))
    brand = load_brand(a.design_system, plan.get('brand'))
    entries = build(a.project, plan, brand)
    cfg_path = a.project / 'project.json'
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    cfg['scenes'] = [s for s in cfg.get('scenes', []) if not str(s.get('file', '')).split('/')[-1].startswith(('mp-', 'sg-'))] + entries
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(entries)} motion-pack scenes written; project.json updated')
    return 0


if __name__ == '__main__':
    sys.exit(main())
