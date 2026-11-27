#!/usr/bin/env bash
# How fast is this machine for the fork's pipeline? Run it on a Mac and on a VPS and compare the numbers.
# Usage: scripts/benchmark_machine.sh            (needs ffmpeg, uv, node; run `uv sync` for the engine first)
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
t() { python3 - "$@" <<'PY'
import subprocess,sys,time
s=time.time(); r=subprocess.run(sys.argv[1:],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); print(f"{time.time()-s:6.1f}s{'' if r.returncode==0 else '  (FAILED)'}")
PY
}
OS="$(uname -s)"; CPUS="$(getconf _NPROCESSORS_ONLN 2>/dev/null || sysctl -n hw.ncpu)"
if [ "$OS" = "Darwin" ]; then RAM="$(( $(sysctl -n hw.memsize) / 1073741824 )) GB"; else RAM="$(free -g | awk '/Mem:/ {print $2" GB"}')"; fi
echo "== machine: $OS · $CPUS cores · $RAM RAM"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
# Noisy, detailed frames like handheld phone footage (a clean test pattern would hide the cost of software encoding)
ffmpeg -v error -y -f lavfi -i "mandelbrot=size=1080x1920:rate=30000/1001,noise=alls=12:allf=t" -t 8 -c:v ffv1 "$TMP/src.mkv"
echo "== 8 s of 1080x1920 phone-like footage re-encoded (what every cut/b-roll/intermediate step does)"
printf "  libx264 CRF 18 medium (the Linux/software route): "; t ffmpeg -v error -y -i "$TMP/src.mkv" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "$TMP/a.mp4"
printf "  libx264 CRF 18 veryfast:                          "; t ffmpeg -v error -y -i "$TMP/src.mkv" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$TMP/b.mp4"
if [ "$OS" = "Darwin" ]; then
  printf "  h264_videotoolbox (the Mac route, hardware):      "; t ffmpeg -v error -y -i "$TMP/src.mkv" -c:v h264_videotoolbox -q:v 72 -pix_fmt yuv420p "$TMP/c.mp4"
fi
echo "== engine: encoder the fork will pick"
(cd "$REPO/skills/editonny/engine" && uv run -q python -c "
import sys; sys.path.insert(0,'helpers')
import media_policy as m
print('  ', ' '.join(m.encoder_args({'pix_fmt':'yuv420p','encoder':'libx264'}, quality=18, preset='medium')[:4]))") 2>/dev/null || echo "   (run: uv sync --locked --directory skills/editonny/engine)"
echo "== HyperFrames synthetic project: lint + check + snapshots + 3 s render (smoke_engine)"
printf "  total: "; (cd "$REPO" && t uv run -q --locked --directory skills/editonny/engine python ../../../scripts/smoke_engine.py)
if [ -n "${GROQ_API_KEY:-}" ]; then
  ffmpeg -v error -y -f lavfi -i "sine=frequency=300:duration=20" -ac 1 -ar 16000 "$TMP/a.wav"
  printf "== Groq transcription of 20 s of audio (network): "; t curl -s https://api.groq.com/openai/v1/audio/transcriptions -H "Authorization: Bearer $GROQ_API_KEY" -F file=@"$TMP/a.wav" -F model=whisper-large-v3-turbo
else
  echo "== Groq: set GROQ_API_KEY to time the transcription call"
fi
