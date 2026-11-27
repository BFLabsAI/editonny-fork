#!/usr/bin/env python3
"""Cut b-roll windows from the raw takes into upright 1080x1920 clips for a HyperFrames project.

plan.tsv (tab-separated, one row per cutaway, times in seconds):
    <take id>   <in-point inside the take>   <block start on the cut>   <block end on the cut>
Each clip is written as <out>/br_<take id>.mp4 and is 0.3 s longer than its block (safety tail).

Usage:
    python3 prepare_broll.py --plan assets/broll/plan.tsv --src-dir "<folder with the raw clips>" --out assets/broll
        [--name-pattern "IMG_{id}.MOV"] [--fps 30000/1001]
Encoder: VideoToolbox on macOS, libx264 elsewhere (the same rule the engine uses).
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from pathlib import Path


def encoder_args() -> list[str]:
    color = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    if sys.platform == 'darwin':
        return ['-c:v', 'h264_videotoolbox', '-q:v', '72', '-profile:v', 'high', *color]
    return ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', *color]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--plan', required=True, type=Path)
    ap.add_argument('--src-dir', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--name-pattern', default='IMG_{id}.MOV')
    ap.add_argument('--fps', default='30000/1001')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for row in csv.reader(a.plan.read_text(encoding='utf-8').splitlines(), delimiter='\t'):
        if not row or row[0].startswith('#'):
            continue
        take, t_in, start, end = row[0], float(row[1]), float(row[2]), float(row[3])
        src = a.src_dir / a.name_pattern.format(id=take)
        if not src.is_file():
            raise SystemExit(f'Take not found: {src}')
        dur = round(end - start + 0.3, 2)
        out = a.out / f'br_{take}.mp4'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t_in}', '-t', f'{dur}', '-i', str(src), '-an',
               '-vf', f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={a.fps},format=yuv420p',
               *encoder_args(), str(out)]
        subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
        print(f'{out.name}  in {t_in}s  {dur}s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
