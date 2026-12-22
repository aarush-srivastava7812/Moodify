import io
import unittest
import numpy as np
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import soundfile as sf
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from moodify import dna
from moodify.effnet import rank
from api import analysis


from moodify.dna import score


class TestDNA(unittest.TestCase):
    def test_invalid_profiles(self):
        for x in [np.zeros(50), np.ones(49), np.full(50, np.nan), -np.ones(50)]:
            with self.assertRaises(ValueError):
                score(x, {})

    def test_calibration_and_scale(self):
        head = dict(
            group="genre", views=[[1] + [0] * 50] * 2, fusion=[-2, 1, 1], prior=0.1
        )
        model = dict(heads={"rock": head}, split="test", version=1)
        for scale in [1, 5]:
            tag = score(np.ones(50) * scale, model)["groups"]["genre"][0]
            self.assertEqual(tag["probability"], 0.5)
            self.assertAlmostEqual(tag["lift"], 5)
            self.assertGreater(tag["comparison"]["sqrt"], 0.5)


class TestEvidence(unittest.TestCase):
    def test_voice_and_publisher_disagreements(self):
        groups = {
            "delivery": [dict(tag="rap", status="candidate")],
            "instrumentation": [
                dict(tag=x, status="candidate") for x in ["piano", "guitar"]
            ],
        }
        d = dna.contextualize(
            dict(groups=groups, specialists={"voice": 0.1}), dict(instruments="Guitars")
        )
        self.assertEqual(d["groups"]["delivery"][0]["status"], "unconfirmed_voice")
        self.assertEqual(
            [r["status"] for r in groups["instrumentation"]],
            ["unlisted_in_credits", "candidate"],
        )

    def test_window_ranks(self):
        rows = rank(["a", "b"], np.array([[0.1, 0.2], [0.9, 0.3]]), [0, 4], 5)
        self.assertEqual(
            (rows[0]["tag"], rows[0]["start_s"], rows[0]["end_s"]), ("a", 4, 5)
        )

    def test_unavailable_emotion_is_not_neutral(self):
        with TemporaryDirectory() as tmp:
            d = dna.emotions(np.zeros((2, 200)), Path(tmp))
            self.assertFalse(d["axes"])
            self.assertEqual(len(d["unavailable"]), 2)

    def test_missing_models_and_unknown_recording(self):
        with patch.object(analysis, "models", None):
            c = TestClient(analysis.app)
            self.assertEqual(c.post("/v1/dna", content=b"bad").status_code, 503)
            self.assertEqual(c.get("/v1/dna/unknown").status_code, 404)

    def test_corrections_stay_separate(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(analysis, "cache", Path(tmp) / "reports"),
        ):
            c = TestClient(analysis.app)
            row = dict(
                sha256="a" * 64, group="mood", label="joy", action="missing", version=2
            )
            self.assertEqual(c.post("/v1/dna/corrections", json=row).status_code, 201)
            self.assertEqual(
                c.get("/v1/dna/corrections/" + row["sha256"]).json(), [row]
            )
            self.assertEqual(
                c.post("/v1/dna/corrections", json=dict(row, sha256="../")).status_code,
                422,
            )
            self.assertFalse(analysis.cache.exists())

    @unittest.skipUnless(
        Path("data/dna.json").exists(), "requires local research models"
    )
    def test_real_upload_and_recovery(self):
        with patch.object(analysis, "models", Path("data")):
            c = TestClient(analysis.app)
            buf = io.BytesIO()
            sf.write(buf, np.zeros(64000), 16000, format="WAV")
            for raw in (b"broken", buf.getvalue()):
                self.assertEqual(c.post("/v1/dna", content=raw).status_code, 422)
            sample = Path("data/Karissa_Hobbs_-_Lets_Go_Fishin.hq.ogg")
            if not sample.exists():
                self.skipTest("missing sample")
            r = c.post("/v1/dna", content=sample.read_bytes())
            self.assertEqual(r.status_code, 200, r.text[:120])
            d = r.json()
            self.assertEqual(len(d["groups"]), 9)
            if all(
                (Path("data") / (k + "-msd-musicnn-2.pb")).exists() for k in dna.EMOTION
            ):
                self.assertEqual(len(d["emotion"]["axes"]), 2)
            if Path("data/mtg_jamendo_instrument-discogs-effnet-1.pb").exists():
                self.assertEqual(len(d["effnet_ranks"]["instrument"]), 8)


class TestResearchHeads(unittest.TestCase):
    def test_rank_correction_keeps_raw_evidence(self):
        model = dict(labels=["a", "b"], w=[[0, 0], [0, 0]], b=[0, 1])
        rows = rank(["a", "b"], np.array([[0.9, 0.1], [0.7, 0.3]]), [0, 3], 6, model)
        self.assertEqual(rows[0]["tag"], "b")
        self.assertAlmostEqual(rows[0]["score"], 0.2)
        self.assertEqual(rows[0]["start_s"], 3)
        with self.assertRaises(ValueError):
            rank(["b", "a"], np.ones((2, 2)), [0, 3], 6, model)

    @unittest.skipUnless(Path("data/singer-technique.json").exists(), "local model")
    def test_technique_rejects_silence_and_long_mixes(self):
        with patch.object(analysis, "models", Path("data")):
            c = TestClient(analysis.app)
            for x in [np.zeros(48000), np.ones(80000) * 0.02]:
                f = io.BytesIO()
                sf.write(f, x, 16000, format="WAV")
                self.assertEqual(
                    c.post("/v1/vocal-technique", content=f.getvalue()).status_code, 422
                )


class TestOpenMIC(unittest.TestCase):
    def test_head_order_and_timestamps(self):
        from moodify.effnet import openmic

        head = dict(
            classes=["a", "b"], w=np.eye(2), b=np.zeros(2), thresholds=[0.9, 0.6]
        )
        rows = openmic(np.array([[1.0, 0.0], [0.0, 3.0]]), [0, 3], 4, head)
        self.assertEqual(rows[0]["tag"], "b")
        self.assertEqual(rows[0]["end_s"], 4)
        self.assertTrue(rows[0]["above_threshold"])
        self.assertFalse(rows[1]["above_threshold"])
