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

    def test_evidence_and_recovery(self):
        raw = wav(clicks(120))
        report, folder, _ = self.run_audio(raw)
        self.assertEqual(len(report["spectral_embedding"]), 128)
        self.assertTrue(report["moments"])
        for item in report["moments"]:
            part = report["parts"][item["stem"]]
            self.assertEqual(max(part["rms_dbfs"]), item["peak_dbfs"])
            self.assertLessEqual(item["end_s"], report["duration_s"])
        (folder / "harmonic.wav").rename(folder / "damaged.wav")
        repaired, path, hit = self.run_audio(raw)
        self.assertFalse(hit)
        self.assertTrue((path / "harmonic.wav").is_file())
        self.assertEqual(repaired, report)

    def test_feedback_is_local(self):
        cache = self.cache / "results"
        report, _, _ = analyze(wav(clicks(120)), cache=cache)
        with patch.object(analysis, "cache", cache), TestClient(analysis.app) as client:
            self.assertIn("moments", client.get("/v1/schema").json()["properties"])
            vote = dict(recording=report["id"], topic="rhythm", helpful=True, second=1)
            self.assertEqual(client.post("/v1/feedback", json=vote).status_code, 201)
            self.assertEqual(
                len(list((self.cache / "results-feedback").glob("*.json"))), 1
            )
            vote["recording"] = "../"
            self.assertEqual(client.post("/v1/feedback", json=vote).status_code, 422)

    def test_catalog_quick_and_studio(self):
        from contextlib import ExitStack

        source = self.cache / "song.wav"
        source.write_bytes(wav(clicks(120)))
        item = dict(id="sample", title="Click Track", artist="Test", local=source)
        with ExitStack() as stack:
            for key, value in dict(
                cache=self.cache / "cache",
                root=self.cache,
                tracks={"sample": item},
                models=None,
            ).items():
                stack.enter_context(patch.object(analysis, key, value))
            stack.enter_context(patch.dict("os.environ", {"MOODIFY_DEMUCS": ""}))
            client = stack.enter_context(TestClient(analysis.app))
            self.assertEqual(
                client.get("/v1/tracks?q=TEST+click&offline=true").json()["total"], 1
            )
            self.assertEqual(client.post("/v1/tracks/missing/jobs").status_code, 404)

            def job(mode):
                res = client.post("/v1/tracks/sample/jobs?mode=" + mode)
                self.assertEqual(res.status_code, 202)
                return client.get("/v1/jobs/" + res.json()["job"]).json()

            with analysis.slots["studio"]:
                quick = job("quick")
                self.assertFalse(client.get(quick["export"]).json()["stems"])
                self.assertTrue(job("quick")["cached"])
            studio = job("studio")
            self.assertNotEqual(studio["recording"], quick["recording"])
            self.assertEqual(client.get("/v1/ready").json()["total"], 1)
            session = client.get("/v1/session/sample").json()
            self.assertEqual(session["mode"], "studio")
            self.assertEqual(
                client.get(session["parts"]["harmonic.wav"]).status_code, 200
            )
            folder = self.cache / "cache" / studio["recording"]
            (folder / "harmonic.wav").rename(folder / "missing.wav")
            self.assertEqual(client.get("/v1/ready").json()["total"], 0)
            self.assertEqual(client.get("/v1/session/sample").json()["mode"], "quick")
            self.assertFalse(job("studio")["cached"])
            self.assertEqual(client.get("/v1/ready").json()["total"], 1)
            path = "/v1/mix/" + studio["recording"]
            url = path + "?harmonic=0.5&percussive=0.5"
            response = client.get(url)
            audio, rate = sf.read(io.BytesIO(response.content))
            self.assertEqual(rate, 16000)
            np.testing.assert_allclose(audio, clicks(120) * 0.5, atol=0.00004)
            for start, end in [(0, 3), (40, 51), (91, 67671)]:
                ranged = client.get(url, headers={"range": f"bytes={start}-{end}"})
                self.assertEqual(ranged.status_code, 206)
                self.assertEqual(ranged.content, response.content[start : end + 1])
            self.assertEqual(
                client.get(url, headers={"range": "bytes=9999999999-"}).status_code, 416
            )
            for params in [
                "harmonic=nan",
                "vocals=1&harmonic=1",
                "not-a-stem=1",
                "harmonic=-1",
            ]:
                self.assertEqual(client.get(path + "?" + params).status_code, 422)

    def test_bad_publisher_audio_is_never_cached(self):
        from moodify import library
        import httpx
        from contextlib import nullcontext

        item = dict(
            id="USUAN1400049",
            url=library.BASE + "mp3-royaltyfree/example.mp3",
            duration_s=223,
        )
        response = httpx.Response(
            200, content=b"not audio", request=httpx.Request("GET", item["url"])
        )
        with patch.object(library.httpx, "stream", return_value=nullcontext(response)):
            with self.assertRaises(RuntimeError):
                library.acquire(self.cache, item)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_double_time(self):
        from moodify.library import tempo_evidence

        rhythm = dict(bpm=191.95, beats_s=[0, 0.31, 0.62, 0.93], downbeats_s=[0.31])
        info = tempo_evidence({"publisher_bpm": "96"}, rhythm)
        self.assertEqual(info["relation"], "double-time")
        self.assertEqual(info["estimated_bpm"], 191.95)
        self.assertEqual(info["alternate_beats_s"], [0.31, 0.93])
        self.assertIsNone(tempo_evidence({}, rhythm)["relation"])

    def test_cancel_before_analysis_releases_worker(self):
        import asyncio
        from fastapi import BackgroundTasks

        tasks = BackgroundTasks()
        slot = analysis.slots["quick"]
        with (
            patch.object(analysis, "cache", self.cache),
            TestClient(analysis.app) as client,
        ):
            self.assertTrue(slot.acquire(blocking=False))
            job = analysis.schedule(tasks, wav(clicks(120)), "quick")["job"]
            url = "/v1/jobs/" + job
            self.assertEqual(client.delete(url).json()["status"], "cancelling")
            asyncio.run(tasks())
            self.assertEqual(client.get(url).json()["status"], "cancelled")
            self.assertFalse(list(self.cache.iterdir()))
            self.assertTrue(slot.acquire(blocking=False))
            slot.release()
