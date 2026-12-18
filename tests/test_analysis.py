import io
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from moodify import analyze, InvalidAudio
from api import analysis


def wav(x, rate=16000):
    file = io.BytesIO()
    sf.write(file, x, rate, format="WAV", subtype="FLOAT")
    return file.getvalue()


def clicks(bpm, rate=16000):
    x = np.zeros(rate * 12)
    for i, start in enumerate(np.arange(0, len(x) - 160, round(rate * 60 / bpm))):
        x[start : start + 160] = np.hanning(160) * (0.9 if i % 4 == 0 else 0.5)
    return x


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = Path(tmp.name)

    def run_audio(self, raw):
        return analyze(raw, cache=self.cache)

    def test_tempo(self):
        for bpm in [90, 120, 150]:
            with self.subTest(bpm=bpm):
                report, _, _ = self.run_audio(wav(clicks(bpm)))
                rhythm = report["analysis"]["rhythm"]
                self.assertAlmostEqual(rhythm["bpm"], bpm, delta=2)
                self.assertTrue(
                    any(abs(t - 60 / bpm) < 0.04 for t in rhythm["beats_s"])
                )
                self.assertTrue(
                    any(abs(t - 240 / bpm) < 0.05 for t in rhythm["downbeats_s"])
                )

    def test_stereo(self):
        x = clicks(120, 22050)
        raw = wav(np.column_stack([x, -x]), 22050)
        report, folder, hit = self.run_audio(raw)
        self.assertFalse(hit)
        self.assertEqual(report["analysis"]["rhythm"]["bpm"], 120)
        stems = [sf.read(folder / f)[0] for f in report["stems"]]
        np.testing.assert_allclose(sum(stems), sf.read(io.BytesIO(raw))[0], atol=1e-6)
        self.assertEqual(self.run_audio(raw), (report, folder, True))

    def test_chord(self):
        t = np.arange(64000) / 16000
        x = sum(0.2 * np.sin(2 * np.pi * f * t) for f in [262, 330, 392])
        report, _, _ = self.run_audio(wav(x))
        self.assertEqual(report["analysis"]["segments"][0]["chord"]["label"], "C major")
        self.assertIsNone(report["analysis"]["rhythm"]["bpm"])

    def test_silence_and_damage(self):
        report, _, _ = self.run_audio(wav(np.zeros(16000)))
        self.assertIsNone(report["measurements"]["integrated_lufs"])
        self.assertIsNone(report["analysis"]["key"])
        for raw in (b"", b"broken", wav(np.ones(8000)), wav(np.full(16000, np.nan))):
            with self.assertRaises(InvalidAudio):
                self.run_audio(raw)

    def test_http(self):
        with (
            patch.object(analysis, "cache", self.cache),
            patch.object(analysis, "models", None),
            TestClient(analysis.app) as client,
        ):

            def send(raw):
                res = client.post(
                    "/v1/jobs",
                    content=raw,
                    headers={"Content-Type": "application/octet-stream"},
                )
                self.assertEqual(res.status_code, 202)
                return client.get("/v1/jobs/" + res.json()["job"]).json()

            self.assertEqual(send(b"bad")["status"], "failed")
            raw = wav(clicks(120))
            state = send(raw)
            self.assertEqual(state["status"], "complete")
            report = client.get(state["export"]).json()
            for name in report["stems"]:
                self.assertEqual(
                    client.get("/v1/files/" + report["id"] + "/" + name).content[:4],
                    b"RIFF",
                )
            self.assertTrue(send(raw)["cached"])

    def test_split(self):
        from moodify.splits import partition

        rows = [
            dict(id="1", artists=["a"], family="original"),
            dict(id="2", artists=["b"], family="original"),
            dict(id="3", artists=["b", "c"], family="other"),
        ]
        self.assertEqual(partition(rows), partition(reversed(rows)))
        self.assertEqual(len(set(partition(rows).values())), 1)

    def test_short(self):
        result, _, _ = self.run_audio(wav(clicks(120)[:80000]))
        self.assertIsNone(result["analysis"]["rhythm"]["bpm"])
