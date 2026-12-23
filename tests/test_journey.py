import unittest
import numpy as np
from moodify.journey import structure, RATE


class Journey(unittest.TestCase):
    def test_repeated_phrase_and_contrast(self):
        t = np.arange(RATE) / RATE
        phrase = np.concatenate(
            [np.sin(2 * np.pi * f * t) for f in [220, 440, 550, 660] * 3]
        )
        d = structure(
            np.r_[
                phrase, np.sin(2 * np.pi * 1800 * np.arange(12 * RATE) / RATE), phrase
            ]
        )
        self.assertTrue(any(abs(i - 12) <= 1 for i in d["transitions"]))
        self.assertTrue(
            any(r["repeat_s"] - r["start_s"] == 24 for r in d["hook_candidates"])
        )
        self.assertEqual(d["sections"][-1]["end_s"], 36)

    def test_constant_is_not_a_hook(self):
        d = structure(np.sin(2 * np.pi * 300 * np.arange(23 * RATE) / RATE))
        self.assertFalse(d["hook_candidates"])
        self.assertFalse(d["transitions"])


class Lyrics(unittest.TestCase):
    def test_multilingual_contrast(self):
        from moodify.lyrics import align

        for lang, word in [("es", "dolor"), ("hi", "दर्द"), ("en", "tears")]:
            result = align(
                [dict(text=word, start_s=3)],
                lang,
                [dict(start_s=3, end_s=6, emotion=dict(valence=7))],
            )
            self.assertTrue(result[0]["possible_contrast"])
        self.assertEqual(align([dict(text="love", start_s=0)], "fr", []), [])

    def test_api_without_weights(self):
        import io, soundfile
        from api import analysis
        from unittest.mock import patch
        from fastapi.testclient import TestClient

        buf = io.BytesIO()
        soundfile.write(buf, np.sin(np.arange(4 * RATE)), RATE, format="WAV")
        with patch.object(analysis, "models", None):
            c = TestClient(analysis.app)
            self.assertEqual(c.post("/v1/journey", content=b"bad").status_code, 422)
            r = c.post("/v1/journey?lyrics=true", content=buf.getvalue()).json()
            self.assertEqual(r["lyrics"]["status"], "unavailable")
            self.assertEqual(r["duration_s"], 4)


class Evaluation(unittest.TestCase):
    def test_one_prediction_cannot_match_two_boundaries(self):
        from benchmarks.boundaries import match

        self.assertEqual(match([5, 6], [5.5], 0.5), (1, 1, 2))

    def test_repeated_words_count_once_each(self):
        from benchmarks.lyrics_eval import edit, tokens

        self.assertEqual(edit(tokens("My love, love"), tokens("my love")), 1)


class Checkpoint(unittest.TestCase):
    def test_local_model_preference_and_fallback(self):
        from moodify.lyrics import local_transcript
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        with TemporaryDirectory() as path:
            root = Path(path)
            for name in ("whisper-small", "whisper-tiny"):
                (root / name).mkdir()
                (root / name / "model.bin").touch()
            with patch(
                "moodify.lyrics.transcribe", return_value={"status": "experimental"}
            ):
                result = local_transcript([], root, [])
                self.assertEqual(result["model"], "whisper-small")
                self.assertTrue(result["requires_review"])
            with patch(
                "moodify.lyrics.transcribe",
                side_effect=[
                    {"status": "unavailable"},
                    {"status": "insufficient_speech"},
                ],
            ):
                self.assertEqual(
                    local_transcript([], root, [])["model"], "whisper-tiny"
                )
