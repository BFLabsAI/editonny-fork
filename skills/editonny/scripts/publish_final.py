#!/usr/bin/env python3
"""editonny-fork: place an exported final into the project's final-output folder.

After `workspace export` publishes into the job's exports/, this hard-links (or copies
when linking is impossible) the final video and its sidecars into
<final-root>/<pattern>/, one subfolder per video, never overwriting anything.

Usage:
  python3 publish_final.py --final-root /path/03-final-output --title "acme school announcement" \
      /path/exports/title-v001-final.mp4 [/path/exports/title-v001-final.srt ...]
Pattern default: "{dd}:{mm}-{title}" (the user's chosen folder naming); --pattern overrides it.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path


def slug(text: str) -> str:
    text = re.sub(r'[\\/\0]+', '-', text.strip())
    return re.sub(r'\s+', '-', text).strip('-.') or 'video'


def unique(path: Path) -> Path:
    if not path.exists():
        return path
    for n in range(2, 1000):
        candidate = path.with_name(f'{path.name}-{n:02d}')
        if not candidate.exists():
            return candidate
    raise SystemExit(f'Could not find a free name next to {path}')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+', type=Path)
    ap.add_argument('--final-root', required=True, type=Path)
    ap.add_argument('--title', required=True)
    ap.add_argument('--pattern', default='{dd}:{mm}-{title}')
    ap.add_argument('--date', default=None, help='YYYY-MM-DD (default: today)')
    a = ap.parse_args()
    day = date.fromisoformat(a.date) if a.date else date.today()
    for f in a.files:
        if not f.is_file():
            raise SystemExit(f'Not a file: {f}')
    root = a.final_root.expanduser().absolute()
    if not root.is_dir():
        raise SystemExit(f'Final-output folder does not exist: {root}')
    folder = unique(root / a.pattern.format(dd=f'{day.day:02d}', mm=f'{day.month:02d}', yyyy=day.year, title=slug(a.title)))
    folder.mkdir()
    for f in a.files:
        target = folder / f.name
        if target.exists():
            raise SystemExit(f'Refusing to overwrite {target}')
        try:
            os.link(f, target)
        except OSError:
            shutil.copy2(f, target)
        print(target)
    return 0


if __name__ == '__main__':
    sys.exit(main())
