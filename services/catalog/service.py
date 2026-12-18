import evidence
"""Catalog API with optional server-side NVIDIA parsing."""
import os, httpx
from threading import BoundedSemaphore
from semantic import parse
from library import stats
from library_intent import search
from planner import plan,YEARS
import json
from fastapi.middleware.cors import CORSMiddleware
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import Field

from music_engine import Record, Song, rank
from music_intent import TAGS, extract_filters, normalize, offline, Intent

SITE = Path(__file__).resolve().parents[2] / "apps" / "web" / "site"
if (Path(__file__).parent/"catalog.json").exists():
    CATALOG_PATH = Path(__file__).parent / "catalog.json"
else:
    CATALOG_PATH = SITE/"catalog.json"
CATALOG = {s["title"]: s for s in json.loads(CATALOG_PATH.read_text(encoding="utf8"))}
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=["https://aarush-srivastava7812.github.io"],
                   allow_methods=["POST"], allow_headers=["Content-Type"])


class Entry(Record):
    title: str = Field(min_length=1,max_length=300)
    artist: str = Field(default="",max_length=500)


class Request(Record):
    library: bool = False
    entries: list[Entry] | None = Field(default=None,max_length=500)
    nvidia: bool = False
    titles: list[str] = Field(max_length=500)
    query: str = Field(min_length=1, max_length=1000)


def annotated(title, row):
    features = {}
    for group, value in (("absent",0),("tags",1)):
        for tag in row[group]:
            field, key = TAGS[tag]
            features.setdefault(field,{})[key] = value
    return Song(id=title,title=title,features=features)


KNOWN = {t for row in CATALOG.values() for t in row["tags"]}
SONGS = {t: annotated(t,r) for t,r in CATALOG.items()}
TITLE = re.compile(r'\b(?:no|exclude|without)\s+title\s+"([^"]+)"',re.I)


slots = BoundedSemaphore(2)


def enabled():
    return bool(os.getenv("NVIDIA_API_KEY"))


@app.post("/api/rank")
def recommend(body: Request):
    if body.library: evidence.validate(body.query)
    blocked = {t.strip().casefold() for t in TITLE.findall(body.query)}
    text = TITLE.sub(" ",body.query)
    ai = None
    if body.nvidia:
        if not enabled():
            raise HTTPException(503,"NVIDIA is not configured.")
        if not slots.acquire(False):
            raise HTTPException(429,"Both AI slots are busy. Please retry shortly.")
        try:
            # The planner independently enforces these metadata filters.
            mood_text = re.sub(r"\b(?:zyada loud bhi nahi|not too loud|kaan na phaad de|breakup songs nahi|no heartbreak(?: songs)?|avoid romantic breakup music and anything too slow|avoid repeating artists)\b"," ",text,flags=re.I)
            for song in CATALOG.values():
                for artist in song["artist"].split(", "):
                    mood_text = re.sub(re.escape(artist)+r" nahi\b"," ",mood_text,flags=re.I)
            ai = parse(mood_text,tuple(sorted(KNOWN | {"phonk"})))
        except (ValueError,KeyError,IndexError,TypeError,AttributeError,httpx.HTTPError) as exc:
            raise HTTPException(502,"NVIDIA did not return a usable interpretation.") from exc
        finally:
            slots.release()
    if body.library:
        return search(body.query,body.entries,ai,CATALOG)
    try:
        rest, filters = extract_filters(text)
        local = offline(normalize(rest))
        if ai and local.unresolved:
            rows = [CATALOG[t] for t in dict.fromkeys(body.titles) if t in CATALOG and t.casefold() not in blocked]
            return plan(text, rows, ai)
        intent = Intent(clauses=filters+local.clauses, unresolved=local.unresolved)
    except ValueError as exc:
        raise HTTPException(422,"Check for conflicting filters.") from exc
    # Only approximate positive descriptions. Never guess scope of a prohibition.
    approximate = False
    if intent.unresolved and not filters and not blocked and not re.search(
            r"\b(no|not|nothing|only|without|skip|avoid|except|exclude|excluding|never|nahi|mat|must|don.t|dont|none|minus|remove|bina|sirf|na|before|after|between|less|zero|free|but no|instead|hate|start|end|gradually|change|neither|nor)\b|n['’]t\b|\d", text, re.I):
        aliases = {"peaceful":"calm","relaxing":"calm","coding":"focused","concentrate":"focused",
                   "racing":"adrenaline","rhythmic":"groovy","optimistic":"uplifting",
                   "workout":"energetic","night drive":"dreamy","sunny":"happy"}
        words = normalize(text)
        for key,value in aliases.items():
            words = re.sub(r"\b"+key+r"\b", value, words)
        parsed = offline(words)
        preferences = {c.tag:c for c in parsed.clauses if c.mode=="prefer" and c.tag in KNOWN}
        if len(preferences)>=2 and len(preferences)==len({c.tag for c in parsed.clauses}):
            intent = Intent(clauses=list(preferences.values()), unresolved=[])
            approximate = True
    if intent.unresolved or (not intent.clauses and not blocked):
        raise HTTPException(422,"Try simpler terms from How it works.")
    pool = {}
    for title in dict.fromkeys(body.titles):
        if title not in SONGS or title.casefold() in blocked:
            continue
        features = SONGS[title].features.copy()
        if title in YEARS:
            features["year"] = {}
            for c in filters:
                if c.field == "year":
                    lo,hi=map(int,c.tag.split("-"))
                    features["year"][c.tag]=float(lo<=YEARS[title]<=hi)
        credit = CATALOG[title]["artist"].casefold()
        features["artist"] = {c.tag:float(bool(re.search(r"(?<!\w)"+re.escape(c.tag)+r"(?!\w)",credit)))
                              for c in filters if c.field=="artist"}
        pool[title] = SONGS[title].model_copy(update={"features":features})
    ranked = rank(pool,intent,500) if intent.clauses else None
    ids = [r["id"] for r in ranked["results"]] if ranked else list(pool)
    return {"results":[CATALOG[t] for t in ids], "approximate":approximate or local is ai,
            "provider":"nvidia" if local is ai else "local",
            "preferences":[c.tag for c in intent.clauses if c.mode=="prefer"],
            "skipped":ranked["skipped"] if ranked else {}}


from functools import lru_cache
@lru_cache(maxsize=1)
def hindi_index():
    if not Path(__file__).with_name("hindi.json").exists(): return {}
    return json.loads(Path(__file__).with_name('hindi.json').read_text(encoding='utf8'))

@app.post("/api/hindi")
def discover(q:str):
    key=q.strip().casefold()
    if not 2<=len(key)<=100:
        raise HTTPException(422,"Enter a title or artist.")
    return dict(metadata_only=True,results=[dict(track_id=k,title=t,artist=a)
        for k,(t,a) in hindi_index().items() if key in (t+' '+a).casefold()][:20])

@app.get("/health")
def health():
    return {"ok": True,"nvidia":enabled(),"version":"p0v3b","library":stats()}


@app.get("/", response_class=HTMLResponse)
def home():
    if not SITE.exists():
        return "Moodify API"
    return (SITE/"index.html").read_text(encoding="utf8").replace("<body>",'<body data-engine="service">')


@app.get("/art/{number}.jpg")
def photo(number: int):
    if not SITE.exists() or not 0 <= number < len(CATALOG):
        raise HTTPException(404)
    return FileResponse(SITE/"art"/f"{number}.jpg")


@app.get("/{asset}")
def public_file(asset: str):
    if not SITE.exists() or asset not in {"replay.json","app.js","style.css","demo.mjs","summit.jpg","sans.woff2","serif.woff2",
                     "LICENSE-DMSans.txt","LICENSE-Fraunces.txt","sleeve.svg","catalog.json"}:
        raise HTTPException(404)
    return FileResponse(SITE/asset,media_type="text/javascript" if asset.endswith((".js",".mjs")) else None)
