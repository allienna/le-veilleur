"""The synthesizer's duration comes from the audio, not from the script."""

from __future__ import annotations

import base64

import httpx
import pytest

from minion.podcast import tts
from minion.podcast.mp3 import mp3_duration_seconds
from minion.podcast.ports import ScriptTurn

# What Cloud TTS returns: MPEG-2 Layer III, 32 kbit/s, 24 kHz — 96-byte frames of 24 ms.
FRAME = bytes.fromhex("fff344c4") + bytes(92)
# MPEG-1 Layer III, 128 kbit/s, 44.1 kHz: 417 bytes, 1152 samples.
FRAME_V1 = bytes.fromhex("fffb9000") + bytes(413)


def test_duration_adds_up_the_frames() -> None:
    assert mp3_duration_seconds(FRAME * 250) == pytest.approx(6.0)
    assert mp3_duration_seconds(FRAME_V1 * 100) == pytest.approx(100 * 1152 / 44100)


def test_duration_skips_what_is_not_a_frame() -> None:
    assert mp3_duration_seconds(b"ID3\x04\x00" + FRAME * 10) == pytest.approx(0.24)
    assert mp3_duration_seconds(b"") == 0.0
    assert mp3_duration_seconds(b"not audio at all") == 0.0


def test_synthesizer_measures_the_joined_audio(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tts, "impersonated_access_token", lambda: "token")
    chunk = base64.b64encode(FRAME * 250).decode()
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"audioContent": chunk}))
    turns = [ScriptTurn(speaker="A", text="Un mot"), ScriptTurn(speaker="B", text="Oui")]
    result = tts.GoogleCloudTtsSynthesizer(httpx.Client(transport=transport)).synthesize(
        turns, "fr-FR"
    )
    assert result.duration_seconds == 12
    assert result.audio_bytes == FRAME * 500
