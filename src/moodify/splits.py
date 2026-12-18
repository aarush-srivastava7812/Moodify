"""Assign connected artist/recording families as one unit on a frozen manifest."""

from hashlib import sha256


def partition(rows):
    parents = {}

    def root(key):
        parents.setdefault(key, key)
        while parents[key] != key:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    recordings = {}
    for row in rows:
        uid = row["id"]
        artists = row["artists"]
        family = row["family"]
        if (
            not uid
            or uid in recordings
            or not family
            or not isinstance(artists, list)
            or not artists
            or not all(artists)
        ):
            raise ValueError("Require unique ids, family and credited artist ids")
        recordings[uid] = "family/" + family
        for artist in artists:
            a, b = root("artist/" + artist), root(recordings[uid])
            parents[max(a, b)] = min(a, b)

    def split(key):
        digest = sha256(("moodify-v1/" + root(key)).encode()).hexdigest()
        bucket = int(digest[:8], 16) % 100
        return "train" if bucket < 80 else "validation" if bucket < 90 else "test"

    return {uid: split(key) for uid, key in recordings.items()}
