"""Render requested ranges without loading every stem into the client."""

from contextlib import ExitStack
import re
import struct
import numpy as np
import soundfile as sf
from fastapi import HTTPException
from fastapi.responses import StreamingResponse


def render(folder, levels, requested):
    selected = [
        (folder / (part + ".wav"), gain) for part, gain in levels.items() if gain
    ]
    if not selected:
        raise HTTPException(422, "Choose at least one audible part")
    if not all(path.is_file() for path, _ in selected):
        raise HTTPException(404, "Part unavailable for this recording")
    info = sf.info(selected[0][0])
    rate = info.samplerate
    align = info.channels * 2
    size = info.frames * align + 44
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        size - 8,
        b"WAVE",
        b"fmt ",
        16,
        1,
        info.channels,
        rate,
        rate * align,
        align,
        16,
        b"data",
        size - 44,
    )
    start, end = 0, size - 1
    headers = {
        "Accept-Ranges": "bytes",
        "Content-Disposition": 'inline; filename="moodify-mix.wav"',
    }
    if requested:
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", requested)
        if match and any(match.groups()):
            left, right = match.groups()
            start = int(left) if left else max(0, size - int(right))
            end = min(end, int(right)) if left and right else end
        else:
            start = size
        if start > end:
            raise HTTPException(416, headers={"Content-Range": f"bytes */{size}"})
        headers["Content-Range"] = f"bytes {start}-{end}/{size}"
    headers["Content-Length"] = str(end - start + 1)

    def stream():
        if start < 44:
            yield header[start : end + 1]
        if end < 44:
            return
        first = max(0, start - 44) // align
        last = (end - 44) // align + 1
        with ExitStack() as stack:
            sources = [
                (stack.enter_context(sf.SoundFile(path)), gain)
                for path, gain in selected
            ]
            for source, _ in sources:
                source.seek(first)
            for frame in range(first, last, 16384):
                count = min(last - frame, 16384)
                samples = sum(
                    source.read(count, dtype="float32", always_2d=True) * gain
                    for source, gain in sources
                )
                block = np.rint(np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
                offset = 44 + frame * align
                yield block[max(0, start - offset) : end + 1 - offset]

    return StreamingResponse(
        stream(),
        media_type="audio/wav",
        headers=headers,
        status_code=206 if requested else 200,
    )
