"""editonny-fork: Groq Whisper backend for transcribe.py.

Sends only a 16 kHz mono 16-bit WAV of each (already silence-shortened) chunk to
Groq's OpenAI-compatible endpoint and returns segments in the same shape as the local
MLX/Faster Whisper runners, so every existing guard (silence, loop, known phrase,
edge refinement, cache) still runs locally. The video never leaves the machine.

The key comes from GROQ_API_KEY, or from the first `.env` found walking up from the
edit folder or the video. Set EDITONNY_TRANSCRIBE=local to disable this backend.
"""
from __future__ import annotations

import io
import json
import math
import os
import uuid
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np

ENDPOINT = 'https://api.groq.com/openai/v1/audio/transcriptions'
MODEL = 'whisper-large-v3-turbo'
TIMEOUT_S = 120
SAMPLE_RATE = 16000


class GroqUnavailable(RuntimeError):
    pass


def _read_env_file(path: Path) -> str | None:
    try:
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line.startswith('export '):
                line = line[7:].strip()
            if line.startswith('GROQ_API_KEY='):
                value = line.split('=', 1)[1].strip().strip('"').strip("'")
                return value or None
    except OSError:
        return None
    return None


def find_key(*anchors: Path | str | None) -> str | None:
    if os.environ.get('GROQ_API_KEY'):
        return os.environ['GROQ_API_KEY'].strip() or None
    seen = set()
    for anchor in anchors:
        if not anchor:
            continue
        here = Path(anchor).absolute()
        here = here if here.is_dir() else here.parent
        for folder in (here, *here.parents):
            if folder in seen:
                break
            seen.add(folder)
            candidate = folder / '.env'
            if candidate.is_file():
                key = _read_env_file(candidate)
                if key:
                    return key
    return None


def enabled() -> bool:
    return os.environ.get('EDITONNY_TRANSCRIBE', 'auto').lower() not in ('local', 'off', '0', 'mlx', 'faster-whisper')


def _wav_bytes(audio: np.ndarray) -> bytes:
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype('<i2').tobytes()
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(pcm)
    return buffer.getvalue()


def _multipart(fields: list[tuple[str, str]], audio: bytes) -> tuple[bytes, str]:
    boundary = 'editonny-' + uuid.uuid4().hex
    parts = []
    for name, value in fields:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="chunk.wav"\r\n'
                 'Content-Type: audio/wav\r\n\r\n'.encode() + audio + b'\r\n')
    parts.append(f'--{boundary}--\r\n'.encode())
    return b''.join(parts), f'multipart/form-data; boundary={boundary}'


def run_groq(audio: np.ndarray, key: str, language: str | None, prompt: str | None) -> tuple[list[dict], str | None]:
    """One chunk → (segments with words, detected language). Raises GroqUnavailable on any failure."""
    fields = [('model', MODEL), ('response_format', 'verbose_json'), ('temperature', '0'),
              ('timestamp_granularities[]', 'word'), ('timestamp_granularities[]', 'segment')]
    if language:
        fields.append(('language', language))
    if prompt:
        fields.append(('prompt', prompt[:800]))
    body, content_type = _multipart(fields, _wav_bytes(audio))
    request = urllib.request.Request(ENDPOINT, data=body, method='POST', headers={
        'Authorization': f'Bearer {key}', 'Content-Type': content_type, 'User-Agent': 'editonny-fork'})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            data = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        raise GroqUnavailable(f'Groq HTTP {exc.code}') from None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise GroqUnavailable(f'Groq request failed: {type(exc).__name__}') from None
    words = data.get('words')
    if not isinstance(words, list):
        raise GroqUnavailable('Groq response has no word timestamps')
    segments = [{'start': float(s['start']), 'end': float(s['end']), 'text': s.get('text', ''),
                 'prob': math.exp(float(s.get('avg_logprob', 0.0))), 'words': []}
                for s in data.get('segments') or []]
    if not segments:
        segments = [{'start': 0.0, 'end': float(data.get('duration') or 0.0), 'text': data.get('text', ''),
                     'prob': 1.0, 'words': []}]
    for w in words:
        start, end = float(w['start']), float(w['end'])
        index = 0
        for i, seg in enumerate(segments):
            if start >= seg['start'] - 0.05:
                index = i
        seg = segments[index]
        # Local runners give words with a leading space; collect_words relies on it to split words.
        seg['words'].append({'word': ' ' + str(w.get('word', '')).strip(), 'start': start, 'end': max(end, start),
                             'probability': round(min(1.0, seg['prob']), 3)})
    for seg in segments:
        seg.pop('prob', None)
    language_name = (data.get('language') or '').lower()
    return segments, LANGUAGE_CODES.get(language_name, language_name or None)


LANGUAGE_CODES = {'portuguese': 'pt', 'english': 'en', 'spanish': 'es', 'french': 'fr', 'german': 'de', 'italian': 'it'}
