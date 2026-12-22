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
