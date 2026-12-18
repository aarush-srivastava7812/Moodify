"""Local recording lookup and deterministic numeric filters. No playlist data goes to NLP."""
import csv
import html
import re
import sqlite3
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from pydantic import Field
from music_engine import Record, Dimension, Tag
from mood_profiles import PROFILES, similarity

NUMERIC = ("tempo","energy","danceability","valence","acousticness","instrumentalness")

class Verification(Record, frozen=True):
    field: Dimension
    tag: Tag
    present: bool = Field(strict=True)


class Entry(Record, frozen=True):
    id: str = Field(pattern=r"^[a-zA-Z0-9]{22}$")
    title: str = Field(min_length=1,max_length=500)
    artist: str = Field(min_length=1,max_length=1000)
    release_year: int | None = Field(default=None, ge=1000, le=9999)
    explicit: bool | None = Field(default=None, strict=True)
    verified: tuple[Verification, ...] = ()

    def credits(self):
        return re.split(r"\s*(?:[,;]|\bfeat(?:uring)?\.?\s|\bft\.?\s)\s*", html.unescape(self.artist).lower())


def clean(s):
    return re.sub(r"[^\w]+"," ",unicodedata.normalize("NFKC",html.unescape(s)).casefold()).strip()


def key(title, artist):
    return clean(re.sub(r"\s*[\[(]feat\.? .*?[\])]","",title,flags=re.I)),clean(artist.split(",")[0])


@lru_cache(maxsize=1)
def index():
    by_id, by_name = {},defaultdict(set)
    with Path("data/dataset.csv").open(encoding="utf8",newline="") as file:
        for r in csv.DictReader(file):
            uid = r["track_id"]
            k = key(r["track_name"],r["artists"].split(";")[0])
            if all(k):
                by_name[k].add(uid)
            if uid not in by_id:
                by_id[uid] = dict(genres=set(),explicit=r["explicit"].lower()=="true",**{f:float(r[f]) for f in (
                    "tempo","energy","danceability","valence","acousticness","instrumentalness")})
            by_id[uid]["genres"].add(r["track_genre"])
    return by_id,by_name


def match(entries):
    return _match(tuple(entries))


@lru_cache(maxsize=3)
def _match(entries):
    by_id,by_name = index()
    pool = []
    path = Path("data/secondary.sqlite")
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) if path.exists() else None
    try:
        for e in entries:
            if e.id in by_id:
                pool.append((e,e.id,by_id[e.id]))
                continue
            exact = db.execute("SELECT * FROM songs WHERE id=? LIMIT 1",(e.id,)).fetchone() if db else None
            if exact:
                uid = e.id
                record = exact
            else:
                k = key(e.title,e.artist)
                extra = {r[0]:r for r in db.execute("SELECT * FROM songs WHERE title=? AND artist=?",k)} if db else {}
                candidates = by_name.get(k,set()).union(extra)
                uid = next(iter(candidates)) if len(candidates)==1 else None
                record = extra.get(uid)
            features = by_id.get(uid)
            if features is None and record:
                features = dict(zip(NUMERIC,record[3:]),genres=set())
            pool.append((e,uid,features))
    finally:
        if db:
            db.close()
    return pool


@lru_cache(maxsize=1)
def years():
    path = Path("data/popular_tracks.csv")
    data = {}
    if path.exists():
        with path.open(encoding="utf8",newline="") as stream:
            for row in csv.DictReader(stream):
                year = re.search(r"'year': (\d{4})",row["album_date"])
                if year:
                    data[row["uri"]] = int(year[1])
    return data


def evidence(e, f, field, tag):
    if field == "artist":
        name = clean(tag)
        if not name:
            return None
        credits = e.credits()
        credits.extend(re.findall(r"\b(?:feat(?:uring)?|ft)\.?\s+([^\])]+)",e.title,re.I))
        if not any(clean(a) for a in credits):
            return None
        return any(re.search(r"(?<!\w)"+re.escape(name)+r"(?!\w)",clean(a)) for a in credits)
    if field == "year":
        bounds = re.fullmatch(r"(\d{1,4})(?:-(\d{1,4}))?",tag)
        year = e.release_year or years().get(e.id)
        if not bounds or not year or int(bounds[1]) > int(bounds[2] or bounds[1]):
            return None
        return int(bounds[1]) <= year <= int(bounds[2] or bounds[1])
    if field == "lyrics" and tag == "explicit":
        return e.explicit if e.explicit is not None else f.get("explicit")
    if field == "tempo" and f.get("tempo",0)>0:
        bpm = f["tempo"]
        return {"medium":90<=bpm<125,"mid":90<=bpm<125,"fast":bpm>=125,"slow":bpm<90}.get(tag)
    if field == "genre" and tag in f.get("genres",()):
        return True
    flags = {v.present for v in e.verified if (v.field,v.tag)==(field,tag)}
    return flags.pop() if len(flags)==1 else None


def score(e,f,field,tag,exact):
    known = evidence(e, f if exact else {}, field,tag)
    if known is not None:
        return float(known)
    if field in ("mood","context","style") and tag in PROFILES:
        return similarity(f,tag)
    if field=="tempo":
        return evidence(e,f,field,tag)
    if field=="genre":
        return float(tag in f["genres"])
    return {("style","acoustic"):f["acousticness"],("vocals","instrumental"):f["instrumentalness"],
            ("vocals","sung"):1-f["instrumentalness"]}.get((field,tag))


def filter_tracks(entries,intent,limit,preview=False,recco=False):
    start=perf_counter()
    pool=match(entries)
    lookup_stats = None
    if recco:
        from recco import enrich
        pool, lookup_stats = enrich(pool,NUMERIC)
    ready=perf_counter()
    seen=set()
    results=[]
    blocked=[]
    excluded = 0
    hard = [c for c in intent.clauses if c.mode in ("require","exclude")]
    soft = [c for c in intent.clauses if c.mode in ("prefer","avoid")]
    clarify = bool(intent.unresolved or not intent.clauses)
    for e,uid,f in sorted(pool,key=lambda row:row[0].id!=row[1]):
        if not f or uid in seen:
            continue
        seen.add(uid)
        if clarify:
            continue
        checks = []
        for c in hard:
            for tag in (c.tag,*c.alternatives):
                v = evidence(e,f if e.id==uid else {},c.field,tag)
                checks.append(None if v is None else v == (c.mode=="require"))
        if False in checks:
            excluded += 1
            continue
        if None in checks:
            blocked.append(e.id)
            continue
        points=total=0
        details=[]
        for c in soft:
            values=[score(e,f,c.field,t,e.id==uid) for t in (c.tag,*c.alternatives)]
            total += c.weight
            if all(v is None for v in values):
                continue
            val=max(v for v in values if v is not None)
            fit=1-val if c.mode=="avoid" else val
            points+=c.weight*fit
            details.append(dict(phrase=c.source,fit=round(fit,4)))
        fit=points/total if total else 1
        if fit>=.7:
            results.append(dict(id=e.id,title=html.unescape(e.title),artist=html.unescape(e.artist),
                match="recco" if f.get("remote") else "id" if e.id==uid else "title_artist",
                bpm=f["tempo"],energy=f["energy"],danceability=f["danceability"],
                fit=round(fit,4),unverified=[],evidence=details))
    results.sort(key=lambda x:-x["fit"])
    return dict(input=len(entries),recco=lookup_stats,exact=sum(e.id==uid for e,uid,f in pool),
                approximate=sum(bool(uid and uid!=e.id) for e,uid,f in pool),
                unique=len(seen),review=[],excluded=excluded,status="clarify" if clarify else "ok",unmatched=[e.id for e,uid,f in pool if not uid],
                blocked_unknown=len(blocked),eligible=len(results),results=results[:limit],
                lookup_ms=1000*(ready-start),filter_ms=1000*(perf_counter()-ready))
