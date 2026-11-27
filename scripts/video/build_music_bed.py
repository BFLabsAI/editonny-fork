#!/usr/bin/env python3
"""Build the music bed: audible under the voice, swelling only after the last spoken word.

Measures the track's mean level, then sets it `--under-db` dBFS (mean) while she speaks and `--swell-db` louder
from `--voice-end` (0.5 s ramp). Fades in 0.3 s and out over the last 1.1 s. Output is AAC (.m4a), exactly
`--length` seconds, ready for project.json -> sounds[{"type": "music", "file": ..., "dur": <length>}].

Usage:
    python3 build_music_bed.py --music track.mp3 --out assets/music/bed.m4a --length 48.7 --voice-end 45.2
        [--start 15] [--under-db -18.3] [--swell-db 8.5]
Defaults are the levels the client approved (≈ 8 dB under the voice).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def mean_db(path: Path, seconds: float = 30.0, skip: float = 5.0) -> float:
    r = subprocess.run(['ffmpeg', '-v', 'info', '-ss', str(skip), '-t', str(seconds), '-i', str(path), '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'mean_volume:\s*(-?[0-9.]+) dB', r.stderr)
    if not m:
        raise SystemExit('Could not measure the track level')
    return float(m.group(1))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--music', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--length', required=True, type=float, help='video length in seconds (cut + end hold)')
    ap.add_argument('--voice-end', required=True, type=float, help='second when the last spoken word ends')
    ap.add_argument('--start', type=float, default=15.0, help='where to start inside the track')
    ap.add_argument('--under-db', type=float, default=-18.3)
    ap.add_argument('--swell-db', type=float, default=8.5)
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'raw.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.start), '-t', str(a.length + 0.3), '-i', str(a.music), '-ac', '2', '-ar', '48000', str(raw)], check=True)
        gain = a.under_db - mean_db(raw)
        ramp_end = a.voice_end + 0.5
        vol = (f"volume='if(lt(t,{a.voice_end}),pow(10,{gain:.2f}/20),pow(10,({gain:.2f}+{a.swell_db}*min(1,(t-{a.voice_end})/0.5))/20))':eval=frame,"
               f"afade=t=in:d=0.3,afade=t=out:st={a.length - 1.1:.2f}:d=1.1")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', vol, '-t', f'{a.length}', '-c:a', 'aac', '-b:a', '192k', str(a.out)], check=True)
    print(f'{a.out}  gain {gain:+.1f} dB  length {a.length}s  swell after {a.voice_end}s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
