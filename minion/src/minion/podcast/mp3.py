"""Playing time of MP3 bytes, read from the frame headers. Pure.

Just enough of the format for what Cloud Text-to-Speech returns (Layer III, any MPEG version and
bitrate): each frame's header gives its length in bytes and in samples, so walking them adds up to
the exact duration, chunks of concatenated speech included.
"""

from __future__ import annotations

# kbit/s by bitrate index, for Layer III. Index 0 is « free format » and 15 is invalid.
_BITRATES_V1 = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)
_BITRATES_V2 = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)
# Hz by sample-rate index, keyed by the header's version bits (3: MPEG-1, 2: MPEG-2, 0: MPEG-2.5).
_SAMPLE_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
_LAYER_III = 1


def _frame(header: int) -> tuple[int, float] | None:
    """`(bytes, seconds)` of the frame a 32-bit header opens, or None if it opens none."""
    version, layer = header >> 19 & 3, header >> 17 & 3
    bitrate_index, rate_index, padding = header >> 12 & 15, header >> 10 & 3, header >> 9 & 1
    if header >> 21 != 0x7FF or layer != _LAYER_III or version not in _SAMPLE_RATES:
        return None
    if bitrate_index in (0, 15) or rate_index == 3:
        return None
    sample_rate = _SAMPLE_RATES[version][rate_index]
    bitrate = (_BITRATES_V1 if version == 3 else _BITRATES_V2)[bitrate_index] * 1000
    samples = 1152 if version == 3 else 576
    return samples // 8 * bitrate // sample_rate + padding, samples / sample_rate


def mp3_duration_seconds(data: bytes) -> float:
    """Total playing time. Bytes that are not a frame (tags) are skipped; 0.0 if there is none."""
    seconds, position = 0.0, 0
    while position + 4 <= len(data):
        frame = _frame(int.from_bytes(data[position : position + 4], "big"))
        if frame is None:
            position += 1
            continue
        size, duration = frame
        seconds += duration
        position += size
    return seconds
