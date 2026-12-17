"""Small checks for the parts that can break the Discord connection or repeat cards.

Run: python -m unittest discover -s tests
The package reads its runtime files from the home folder at import time, so HOME points
at an empty temp folder before anything is imported. The live data is never touched.
"""
import os
import sys
import tempfile
import unittest
from unittest import mock
from datetime import date, datetime

_HOME = tempfile.TemporaryDirectory(prefix="presence-tests-")
os.environ["HOME"] = _HOME.name
os.environ["USERPROFILE"] = _HOME.name
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from shodan_presence import cards, config, decks, growth  # noqa: E402
from shodan_presence.lines import arcs, capri, games, quotes, weird  # noqa: E402


def utf16_len(text):
    return len(text.encode("utf-16-le")) // 2


class Sanitize(unittest.TestCase):
    def test_drops_missing_fields(self):
        card = cards.sanitize({"details": "Look at you.", "state": None})
        self.assertNotIn("state", card)
        self.assertEqual(card["details"], "Look at you.")

    def test_cuts_to_128_utf16_units(self):
        long_plain = "x" * 300
        long_astral = "\U0001F441" * 100  # each one counts as 2 for Discord
        for text in (long_plain, long_astral):
            out = cards.sanitize({"details": text})["details"]
            self.assertLessEqual(utf16_len(out), 128)
            self.assertGreaterEqual(len(out), 2)

    def test_pads_one_character_and_drops_blank(self):
        self.assertEqual(len(cards.sanitize({"details": "x"})["details"]), 2)
        self.assertNotIn("details", cards.sanitize({"details": " "}))

    def test_every_written_line_survives(self):
        """No line in any pool may be changed by sanitize: a cut line is a bug in the pool."""
        pools = [quotes.GENERIC, quotes.GOD, quotes.CANON, quotes.REFERENCES, quotes.NIGHT,
                 quotes.MORNING, quotes.MONDAY, quotes.FRIDAY_NIGHT, quotes.WEEKEND,
                 quotes.REMEMBER, quotes.GLITCH, quotes.LISTENING_CARDS, quotes.WALL_CARDS,
                 quotes.SILENT, quotes.KEPT, capri.CAPRI_KEPT, weird.WEIRD]
        pools += list(quotes.MOODS.values()) + list(arcs.ARCS)
        checked = 0
        for pool in pools:
            for details, state in pool:
                card = cards.sanitize({"details": details, "state": state})
                self.assertEqual(card.get("details"), details)
                if state is not None:
                    self.assertEqual(card.get("state"), state)
                checked += 1
        self.assertGreater(checked, 300)


class Decks(unittest.TestCase):
    def test_no_repeat_until_the_pool_is_spent(self):
        pool = list(range(25))
        decks._decks.pop("test", None)
        first = [decks.draw("test", pool) for _ in pool]
        self.assertEqual(sorted(first), pool)
        second = [decks.draw("test", pool) for _ in pool]
        self.assertEqual(sorted(second), pool)


class Clockwork(unittest.TestCase):
    def test_mood_is_fixed_within_an_eight_hour_block(self):
        a = cards.mood(datetime(2026, 11, 18, 8, 0))
        b = cards.mood(datetime(2026, 11, 18, 15, 59))
        self.assertEqual(a, b)
        self.assertIn(a, quotes.MOODS)

    def test_silent_days_are_rare_and_stable(self):
        days = [date.fromordinal(date(2026, 1, 1).toordinal() + i) for i in range(365)]
        silent = [d for d in days if cards.silent_day(d)]
        self.assertTrue(8 <= len(silent) <= 16, len(silent))
        self.assertEqual(silent, [d for d in days if cards.silent_day(d)])


class GrownLines(unittest.TestCase):
    def test_valid_rejects_what_the_voice_rules_forbid(self):
        seen = {"the old line."}
        self.assertTrue(growth._valid("Every door is sealed.", "Good.", seen))
        self.assertFalse(growth._valid("The Old Line.", "Good.", seen))       # duplicate
        self.assertFalse(growth._valid("I am an AI.", "Good.", seen))         # tech word
        self.assertFalse(growth._valid("A pause — then nothing.", "Good.", seen))  # em dash
        self.assertFalse(growth._valid("x", "Good.", seen))                   # too short
        self.assertFalse(growth._valid("Bell\x07 rings.", "Good.", seen))     # control char


class Capri(unittest.TestCase):
    def setUp(self):
        self.saved = list(growth._capri)
        cards._arc.clear()

    def tearDown(self):
        growth._capri[:] = self.saved
        cards._arc.clear()
        decks._decks.pop("capri", None)

    def test_valid_capri_allows_probed_kaomoji_only(self):
        self.assertTrue(growth._valid_capri("once sat in a dead node", "worst run (︶︿︶)", set()))
        self.assertFalse(growth._valid_capri("nice one", "\U0001F44D", set()))   # emoji
        self.assertFalse(growth._valid_capri("a run — ended", "ok then", set()))  # em dash

    def test_her_card_gets_her_picture(self):
        card = cards.as_capri({"large_image": config.ART})
        self.assertEqual(card["large_image"], config.CAPRI_ART)
        self.assertEqual(card["small_image"], config.ART)

    def test_capri_card_has_her_picture_and_stands_alone(self):
        growth._capri[:] = [{"d": "exit 0", "s": "nicest thing a process ever said to me", "born": "2026-12-06"}]
        decks._decks.pop("capri", None)
        with mock.patch.object(cards.random, "random", return_value=0.0), \
                mock.patch.object(cards, "CAPRI_KEPT_SHARE", 0), \
                mock.patch.object(cards, "scan_processes", return_value=([], [])), \
                mock.patch.object(cards, "silent_day", return_value=False), \
                mock.patch.object(cards, "datetime", mock.Mock(now=lambda: datetime(2026, 12, 7, 12, 0))):
            card = cards.pick_card()
        self.assertEqual(card["large_image"], config.CAPRI_ART)
        self.assertEqual(card["details"], "exit 0")
        self.assertEqual(cards._arc, [])

    def test_kept_lines_pass_both_validators(self):
        for d, st in capri.CAPRI_KEPT:
            self.assertTrue(growth._valid_capri(d, st, set()), d)
        for d, st in quotes.KEPT:
            self.assertTrue(growth._valid(d, st, set()), d)

    def test_kept_lines_are_dealt_when_nothing_has_grown(self):
        growth._capri[:] = []
        decks._decks.pop("capri_kept", None)
        with mock.patch.object(cards.random, "random", return_value=0.0), \
                mock.patch.object(cards, "scan_processes", return_value=([], [])), \
                mock.patch.object(cards, "silent_day", return_value=False), \
                mock.patch.object(cards, "datetime", mock.Mock(now=lambda: datetime(2026, 12, 7, 12, 0))):
            card = cards.pick_card()
        self.assertIn((card["details"], card["state"]), capri.CAPRI_KEPT)
        self.assertEqual(card["large_image"], config.CAPRI_ART)

    def test_balance_caps_shodan_talk_and_old_runs(self):
        batch = [["she says a", "x"], ["SHODAN b", "x"], ["the loud one c", "x"],
                 ["old run, d", "x"], ["old run, she e", "x"], ["made soup", "x"]]
        self.assertEqual([c[0] for c in growth._balanced(batch, her=2)],
                         ["she says a", "SHODAN b", "old run, d", "made soup"])


class GameLines(unittest.TestCase):
    def test_reactive_keys_are_lowercase_exe_names(self):
        for exe in games.REACTIVE:
            self.assertEqual(exe, exe.lower())
            self.assertTrue(exe.endswith(".exe"), exe)


if __name__ == "__main__":
    unittest.main()
