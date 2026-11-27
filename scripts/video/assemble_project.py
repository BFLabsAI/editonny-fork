#!/usr/bin/env python3
"""Fill a HyperFrames project's project.json with the fork's premium standard.

Reads the brand from video-design-system.yaml, the cutaways from the b-roll plan and the speaker stretches, and writes:
  palette (brand colours), captions (plate look, 52 px, fixed row, brand keywords), corrections, blocks
  (punch-in cut on every return to the speaker + evidence blocks for the b-roll), the music bed, endHold,
  endCard disabled (the motion pack draws the end card).
The motion scenes themselves come from presets/motion-pack/motion_pack.py (run it after this).

Usage:
    python3 assemble_project.py --project <PROJECT> --design-system <video-design-system.yaml> \\
        --broll-plan <PROJECT>/assets/broll/plan.tsv --speaker "0:3.7,15.8:18.9,..." \\
        --music assets/music/bed.m4a --music-length 48.7 --cut-end 45.21 \\
        [--keywords "novidade,Maker,..."] [--corrections '{"Supervix": "Acme"}'] [--end-hold 3.5]

--speaker: comma-separated "start:end" stretches where she is on screen. A stretch of 1.6 s or more is split in two
blocks (zoom 1.0→1.03, then a punch-in 1.15→1.18 for the last 35 %); shorter ones get one block 1.12→1.15.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def mix(hex_color: str, with_white: float) -> str:
    h = hex_color.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: round(v + (255 - v) * with_white)
    return f'#{f(r):02X}{f(g):02X}{f(b):02X}'


def palette_from_yaml(path: Path) -> dict:
    import yaml  # noqa: PLC0415  (available in the engine's uv environment)
    ds = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    role = {}
    for c in ds.get('colors') or []:
        role.setdefault(str(c.get('role')), str(c.get('hex')))
    need = ('accent', 'text-dark', 'caption-highlight', 'success')
    missing = [k for k in need if k not in role]
    if missing:
        raise SystemExit(f'video-design-system.yaml has no colour with role {missing}; run brand-intake first')
    accent, ink, hl, ok = role['accent'], role['text-dark'], role['caption-highlight'], role['success']
    return {'paper': '#FFFFFF', 'ink': ink, 'accent': accent, 'red': accent, 'green': ok, 'button': accent,
            'onAccent': '#FFFFFF', 'onGreen': '#FFFFFF', 'onRed': '#FFFFFF', 'onBase': '#FFFFFF',
            'captionOutline': ink, 'highlight': hl, 'base': accent, 'line': mix(accent, .88),
            'background': f'background-color:{ink};background-image:radial-gradient(120% 70% at 50% 30%,{mix(ink, .12)} 0%,{ink} 65%)',
            'backgroundText': '#FFFFFF', 'shadow': '0 14px 34px rgba(0,0,0,.35)'}


def speaker_blocks(spec: str) -> list[dict]:
    out = []
    for part in spec.split(','):
        a, b = (float(x) for x in part.split(':'))
        if b - a >= 1.6:
            cut = round(a + (b - a) * 0.65, 2)
            out += [dict(scene='fullscreen', start=a, end=cut, zoom=1.0, zoomEnd=1.03),
                    dict(scene='fullscreen', start=cut, end=b, zoom=1.15, zoomEnd=1.18)]
        else:
            out.append(dict(scene='fullscreen', start=a, end=b, zoom=1.12, zoomEnd=1.15))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--design-system', required=True, type=Path)
    ap.add_argument('--broll-plan', required=True, type=Path)
    ap.add_argument('--speaker', required=True)
    ap.add_argument('--music', default='assets/music/bed.m4a')
    ap.add_argument('--music-length', type=float, required=True)
    ap.add_argument('--cut-end', type=float, required=True, help='duration of edit/cut.mp4 (see cut_timeline.json)')
    ap.add_argument('--keywords', default='')
    ap.add_argument('--corrections', default='{}')
    ap.add_argument('--end-hold', type=float, default=3.5)
    ap.add_argument('--plate', default='rgba(27,33,47,.55)')
    a = ap.parse_args()

    cfg_path = a.project / 'project.json'
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    cfg['palette'] = palette_from_yaml(a.design_system)
    cfg['endHold'] = a.end_hold
    cfg.setdefault('captions', {}).update(look='plate', fontSize=52, top=1240, plate=a.plate)
    if a.keywords:
        cfg['captions']['keywords'] = [k.strip() for k in a.keywords.split(',') if k.strip()]
    cfg['corrections'] = json.loads(a.corrections)
    evidence = []
    for row in csv.reader(a.broll_plan.read_text(encoding='utf-8').splitlines(), delimiter='\t'):
        if row and not row[0].startswith('#'):
            evidence.append(dict(scene='evidence', start=float(row[2]), end=float(row[3]), file=f'assets/broll/br_{row[0]}.mp4', mediaStart=0))
    cfg['blocks'] = sorted(speaker_blocks(a.speaker) + evidence, key=lambda b: b['start'])
    cfg['sounds'] = [dict(file=a.music, at=0, sourcePeak=0, sourceStart=0, dur=a.music_length, volume=1.0, type='music', note='music bed')]
    cfg.setdefault('endCard', {})['enabled'] = False
    covered = sorted((b['start'], b['end']) for b in cfg['blocks'])
    gaps = [(x[1], y[0]) for x, y in zip(covered, covered[1:]) if y[0] - x[1] > 0.05]
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(cfg["blocks"])} blocks ({len(evidence)} b-roll) · palette from {a.design_system.name} · music {a.music}')
    if gaps:
        print('WARNING gaps between blocks (check speaker stretches):', [(round(x, 2), round(y, 2)) for x, y in gaps])
    if abs(covered[-1][1] - a.cut_end) > 0.1:
        print(f'WARNING last block ends at {covered[-1][1]} but the cut ends at {a.cut_end}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
