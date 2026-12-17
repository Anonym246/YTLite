"""Offline-Tests fuer trend_scraper (kein Netzwerk)."""

import tempfile
import time
import unittest
from pathlib import Path

import trend_scraper as ts

NOW = 1_800_000_000.0


def make(title, group="g", hours=1.0, ups=0, comments=0, summary="", source=None, rank=0, size=1):
    return ts.Item(
        title=title,
        url="https://example.org/" + str(abs(hash(title))),
        source=source or group,
        source_group=group,
        published=NOW - hours * 3600,
        upvotes=ups,
        comments=comments,
        summary=summary,
        feed_rank=rank,
        feed_size=size,
    )


class ScoringTests(unittest.TestCase):
    def test_engagement_normalized_per_source(self):
        a = make("Plain headline one", group="reddit/space", ups=10000, comments=500)
        b = make("Plain headline two", group="reddit/space", ups=100, comments=5)
        c = make("Plain headline three", group="hackernews", ups=50, comments=10)
        ts.score_items([a, b, c], now=NOW)
        self.assertAlmostEqual(a.engagement, 1.0)
        self.assertLess(b.engagement, 1.0)
        # Bestes Item jeder Quelle bekommt 1.0, auch wenn absolute Zahlen klein sind
        self.assertAlmostEqual(c.engagement, 1.0)

    def test_feed_without_numbers_uses_rank(self):
        top = make("Feed item top", group="rss/x", rank=0, size=10)
        low = make("Feed item low", group="rss/x", rank=9, size=10)
        ts.score_items([top, low], now=NOW)
        self.assertAlmostEqual(top.engagement, 0.5)
        self.assertAlmostEqual(low.engagement, 0.2)

    def test_freshness_prefers_newer(self):
        new = make("Same words here", hours=1)
        old = make("Same words here", hours=40)
        ts.score_items([new, old], now=NOW)
        self.assertGreater(new.freshness, old.freshness)
        self.assertGreater(new.score, old.score)
        self.assertAlmostEqual(old.age_hours, 40, places=3)

    def test_curiosity_keywords_give_bonus(self):
        plain = make("Company updates its quarterly plan")
        curious = make("Scientists accidentally discovered the oldest record of a billion year old rock")
        ts.score_items([plain, curious], now=NOW)
        self.assertGreater(curious.bonus, plain.bonus)
        self.assertGreater(curious.score, plain.score)
        self.assertIn("accidentally", curious.matched)
        self.assertIn("oldest", curious.matched)

    def test_keyword_matching_is_word_based(self):
        self.assertEqual(ts.keyword_hits("A warm start for the stars", ["war", "star"]), ["star"])
        self.assertEqual(ts.malus_hits("A warm day"), [])

    def test_malus_for_politics_war_gossip_death(self):
        neutral = make("Octopus solves a puzzle")
        for bad in ["Election results shock senate", "Missile strike in war zone",
                    "Celebrity divorce drama", "Famous actor died at 80"]:
            item = make(bad)
            ts.score_items([neutral, item], now=NOW)
            self.assertGreater(item.malus, 0, bad)
            self.assertLess(item.score, neutral.score, bad)

    def test_why_short_and_category(self):
        it = make("NASA telescope spots the first ever rogue planet")
        ts.score_items([it], now=NOW)
        self.assertEqual(it.category, "Weltraum")
        self.assertTrue(it.why_short)
        self.assertTrue(it.why_short.endswith("."))


class DedupeTests(unittest.TestCase):
    def test_near_identical_titles_merged_keep_best(self):
        a = make("Scientists find a new species of glowing shark", source="rss/a")
        b = make("Scientists find new species of glowing sharks", source="gnews/b")
        a.score, b.score = 50, 80
        out = ts.dedupe([a, b])
        self.assertEqual(len(out), 1)
        self.assertIs(out[0], b)
        self.assertIn("rss/a", out[0].also_in)

    def test_til_prefix_ignored(self):
        a = make("TIL that octopuses have three hearts")
        b = make("Octopuses have three hearts")
        a.score, b.score = 10, 20
        self.assertEqual(len(ts.dedupe([a, b])), 1)

    def test_different_titles_kept(self):
        a = make("Bees can count to four")
        b = make("Mars rover finds strange rock")
        a.score = b.score = 1
        self.assertEqual(len(ts.dedupe([a, b])), 2)

    def test_threshold_is_point_eight(self):
        x, y = "abcdefghij", "abcdefghXY"  # ratio = 0.8 -> nicht doppelt
        a, b = make(x), make(y)
        a.score = b.score = 1
        self.assertEqual(len(ts.dedupe([a, b])), 2)


class CoveredTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "covered.txt"
        self.path.write_text("# Kommentar\nvoyager\n\nPanda\nthor asteroid\nmeteor shower\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_load_ignores_comments_and_blanks(self):
        self.assertEqual(ts.load_covered(self.path), ["voyager", "panda", "thor asteroid", "meteor shower"])

    def test_missing_file_is_empty(self):
        self.assertEqual(ts.load_covered(Path(self.tmp.name) / "nope.txt"), [])

    def test_filter(self):
        covered = ts.load_covered(self.path)
        items = [
            make("Voyager 1 sends a strange signal"),
            make("Giant pandas spotted in new valley"),
            make("Asteroid named Thor passes Earth"),          # beide Woerter, andere Reihenfolge
            make("Thor movie breaks box office"),               # nur ein Wort -> bleibt
            make("Best meteor showers of the year"),
            make("Something else", summary="The Voyager probe ..."),  # Treffer im Summary
            make("Octopus escapes aquarium"),
        ]
        kept, dropped = ts.filter_covered(items, covered)
        self.assertEqual([i.title for i in kept], ["Thor movie breaks box office", "Octopus escapes aquarium"])
        self.assertEqual(len(dropped), 5)
        self.assertEqual(dropped[0][0], "voyager")

    def test_no_partial_word_match(self):
        self.assertIsNone(ts.is_covered(make("Pandemic lessons"), ["panda"]))


class ParserTests(unittest.TestCase):
    def test_etree_rss_and_atom(self):
        rss = b"""<?xml version="1.0"?><rss><channel><item><title>A &amp; B</title>
        <link>https://x.org/1</link><description>&lt;p&gt;Hi&lt;/p&gt;</description>
        <pubDate>Wed, 16 Dec 2026 08:00:00 GMT</pubDate></item></channel></rss>"""
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title>
        <link rel="alternate" href="https://y.org/2"/><updated>2026-12-16T08:00:00Z</updated></entry></feed>"""
        r = ts.parse_feed_etree(rss)[0]
        self.assertEqual(r["title"], "A & B")
        self.assertEqual(r["link"], "https://x.org/1")
        a = ts.parse_feed_etree(atom)[0]
        self.assertEqual(a["link"], "https://y.org/2")
        self.assertEqual(ts.parse_date(r["date"]), ts.parse_date(a["date"]))

    def test_clean_text(self):
        self.assertEqual(ts.clean_text("<b>Hello</b>&nbsp; world  "), "Hello world")


if __name__ == "__main__":
    unittest.main()
