import unittest
from unittest.mock import patch

from mood_profiles import PROFILES, similarity
from music_intent import interpret
from playlist_lookup import Entry, NUMERIC, filter_tracks


class PlaylistRules(unittest.TestCase):
    def run_query(self, text, **metadata):
        entry = Entry(id="a"*22, title="Track", artist=metadata.pop("artist","Test"), **metadata)
        features = dict(zip(NUMERIC,(124,.88,.86,.85,.08,.01)), genres=set())
        with patch("playlist_lookup.match",return_value=[(entry,entry.id,features)]):
            intent = interpret(text,entry.credits())[1]
            self.assertFalse(intent.unresolved)
            return filter_tracks([entry],intent,10,preview=True)

    def test_artist(self):
        for q in ("party, no Sia","party, exclude songs by Sia","party, Sia mat lagana"):
            self.assertEqual(self.run_query(q,artist="Other, Sia")["excluded"],1)
        self.assertEqual(self.run_query("party, no artist Sia",artist="Siam")["eligible"],1)

    def test_year(self):
        for year,expected in [(2009,1),(2010,0),(2015,0),(2016,1)]:
            self.assertEqual(self.run_query("party, exclude 2010-2015",release_year=year)["eligible"],expected)
        self.assertEqual(self.run_query("party through 2015",release_year=2015)["eligible"],1)
        self.assertEqual(self.run_query("party before 2015",release_year=2015)["eligible"],0)
        with patch("playlist_lookup.years",return_value={}):
            self.assertEqual(self.run_query("party after 2015")["blocked_unknown"],1)

    def test_multiple(self):
        query = "party, no artist Sia and instrumental or phonk, no explicit, after 2010"
        flags = [dict(field="vocals",tag="instrumental",present=False),
                 dict(field="genre",tag="phonk",present=False)]
        def check(**changes):
            data = dict(artist="Other, Sia",explicit=False,release_year=2020,verified=flags)
            data.update(changes)
            return self.run_query(query,**data)
        self.assertEqual(check()["excluded"],1)
        self.assertEqual(check(artist="Other")["eligible"],1)
        self.assertEqual(check(artist="Other",explicit=True)["excluded"],1)
        self.assertEqual(check(artist="Other",verified=flags[:1])["blocked_unknown"],1)
        flags[0]["present"]=True
        self.assertEqual(check(artist="Other")["excluded"],1)

    def test_distinct_targets(self):
        for name, target in PROFILES.items():
            features = dict(zip(NUMERIC,[.5 if v is None else v for v in target]))
            fits = {k: similarity(features,k) for k in PROFILES}
            self.assertEqual(max(fits,key=fits.get),name)
