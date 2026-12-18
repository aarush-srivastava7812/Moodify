import json
import os
from functools import lru_cache
import re

import httpx
from pydantic import ValidationError

from music_engine import Clause, Intent
from mood_profiles import PROFILES

VOCAB = {
    "genre": "pop phonk rock rap jazz edm indie classical bollywood hip-hop",
    "mood": "happy sad calm angry romantic energetic melancholic focused dreamy nostalgic uplifting",
    "tempo": "fast slow medium",
    "loudness": "loud quiet",
    "vocals": "instrumental sung",
    "lyrics": "lyrical explicit poetic storytelling",
    "instrument": "piano guitar violin drums synth",
    "style": "acoustic electronic cinematic",
    "language": "hindi english punjabi tamil",
    "bass": "heavy",
    "context": "study workout driving",
}
VOCAB["mood"] += " party adrenaline groovy"
TAGS = {tag: (field, tag) for field, tags in VOCAB.items() for tag in tags.split()}
TAGS["groovy"] = ("mood","groovy")
TAGS.update({"vocals": ("vocals", "sung"), "heavy bass": ("bass", "heavy"),
             "upbeat": ("mood", "energetic"), "cheerful": ("mood", "happy")})
MODES = {"no": "exclude", "not": "exclude", "without": "exclude", "exclude": "exclude",
         "only": "require", "must be": "require", "not too": "avoid", "avoid": "avoid"}
TAGS.update({"cheer me up": ("mood", "uplifting"), "soft vocals": ("vocals", "soft"),
             "meaningful lyrics": ("lyrics", "lyrical"), "screaming": ("vocals", "screaming"),
             "slow paced": ("tempo", "slow"), "fast paced": ("tempo", "fast")})
for name in PROFILES:
    TAGS.setdefault(name, ("mood", name))
for alias, name in {
    "energetic party": "party", "party music": "party", "adrenaline-inducing": "adrenaline",
    "rhythmically satisfying": "groovy", "driving beat": "groovy", "epic cinematic": "cinematic excitement",
    "aggressive edm": "aggressive electronic", "instrumentals": "instrumental",
    "explicit lyrics": "explicit", "vocal": "sung", "chill": "calm", "focus": "focused",
}.items():
    TAGS[alias] = TAGS[name]
MODES.update({"avoid":"exclude", "skip":"exclude", "except":"exclude", "excluding":"exclude"})
PREFIX = [*MODES, "mostly", "a little", "slightly", "prefer", "preferably"]
pattern = re.compile(r"\b(?:(" + "|".join(sorted(PREFIX, key=len, reverse=True)) +
                     r")\s+)?(" + "|".join(sorted(TAGS, key=len, reverse=True)) + r")\b", re.I)
FILLER = re.compile(r"\b(?:but|and|please|music|songs?|tracks?|give me|i want|type of|something|with|some|a|the)\b|[.,!?\s]+", re.I)


def offline(text):
    clauses, unresolved = [], []
    text = re.sub(r"^(?:i feel|i'm feeling|i am feeling|i'm) (?:sad|down|angry|depressed)[, ]+but\s+", "", text, flags=re.I)
    end = 0
    for match in pattern.finditer(text):
        gap = text[end:match.start()]
        prefix = (match[1] or "").lower()
        field, tag = TAGS[match[2].lower()]
        connector = gap.strip(" ,").lower()
        if clauses and not prefix and clauses[-1].mode == "exclude" and (
                connector in ("or","and","nor") or (not connector and "," in gap)):
            prefix = "no"
            gap = ""
        if clauses and not prefix and connector in ("or", "and"):
            last = clauses[-1]
            if connector == "or" or last.mode == "exclude":
                if last.field == field and last.mode != "require":
                    last.alternatives.append(tag)
                    last.source += gap + match[0]
                    end = match.end()
                    continue
                unresolved.append(gap.strip() + " " + match[0])
        elif FILLER.sub("", gap):
            unresolved.append(gap.strip())
        weight = {"mostly": 2, "a little": .5, "slightly": .5}.get(prefix, 1)
        clauses.append(Clause(field=field, tag=tag, mode=MODES.get(prefix, "prefer"),
                              source=match[0], weight=weight))
        end = match.end()
    if FILLER.sub("", text[end:]):
        unresolved.append(text[end:].strip())
    if any(len(c.alternatives) > 10 for c in clauses):
        return Intent(clauses=[], unresolved=[text])
    return Intent(clauses=clauses, unresolved=unresolved)


def normalize(text):
    q = text.lower().strip()
    q = re.sub(r"\b(?:mid|medium)[ -]?(?:tempo)?\s+(?:and|to|or)\s+fast(?:[ -](?:paced|faced))?\b","medium or fast",q)
    q = re.sub(r"\b(?:makes? me race|gets? my heart racing|adrenaline|heart pumping)\b","adrenaline",q)
    q = re.sub(r"\b(?:(?:make me )?go with the song['’]?s? flow|steady groove|danceable|groove)\b","groovy",q)
    q = re.sub(r"\b(?:i would want a mixture of|any language(?: would be good)?|mainly something like that|would want to)\b","",q)
    q = re.sub(r"^(?:aaj )?(?:dil bhaari hai|mann udaas hai|mood kharab hai)[, ]+", "", q)
    q = re.sub(r"\b(?:hausla badhayein|himmat badhaye|mood theek kar de|mood acha kar de)\b", "uplifting", q)
    q = re.sub(r"\b(?:sukoon wale|sukoon bhare|shaant|sukoon)\b","calm",q)
    q = re.sub(r"\b(?:udaas|dukhi)\b","sad",q)
    q = re.sub(r"\b(?:josh wale|joshile)\b","energetic",q)
    q = re.sub(r"\b(?:dheere|dheeme)\b","slow",q)
    q = re.sub(r"\b(?:aise|sunao jo|sunao|please|mujhe)\b","",q)
    q = re.sub(r"\b(?:sirf|only) hindi (?:gaane|songs)\b","only hindi",q)
    q = re.sub(r"^pehle \w+ bola tha,?\s*ab ", "", q)
    q = re.sub(r"^mood off hai,?\s*", "", q)
    q = re.sub(r"\bzyada (\w+) nahi\b", r"not too \1", q)
    q = re.sub(r"\b(\w+) gaane nahi chahiye\b", r"no \1", q)
    q = re.sub(r"\b(\w+) (?:bilkul |bhi )?(?:nahi(?: chahiye)?|mat (?:lagana|bajana))\b", r"no \1", q)
    q = re.sub(r"\b(sirf|only) (instrumental|hindi)\b", r"only \2", q)
    q = re.sub(r"\bhindi (?:gaane|songs)\b", "only hindi", q)
    q = re.sub(r"\b(?:thoda|thode|thodi)\b", "slightly", q)
    q = re.sub(r"\b(?:lekin|magar)\b", "but", q)
    q = q.replace("ho toh aur achha", "")
    q = re.sub(r"\baur\b", "and", q)
    q = re.sub(r"\b(?:bhi ho toh achha hai|ho toh aur achha|chalao|laga do|chahiye|kuch|gaane|ho|still)\b", "", q)
    return " ".join(q.replace("pop-ish","pop").split())


YEAR = re.compile(
    r"\b(?:(no|exclude|skip|without|except|only|not)\s+)?(?:(?:songs?|tracks?)\s+)?"
    r"(?:(?:released|made)\s+)?(?:(before|after|through|since|until|from|between|in|pre|post)[ -]+)?"
    r"((?:19|20)\d{2})(s|(?:\s*(?:-|to|through|and)\s*)((?:19|20)\d{2}))?\b", re.I)
ARTIST = re.compile(
    r"\b(no|exclude|skip|without|except|avoid|only|not)\s+(?:(?:songs?|tracks?|anything)\s+)?"
    r"(?:by|from|artist|artists|featuring)\s+([^,;!?]+?)(?=\s+(?:but|before|after|since|through|with|and|or|no|without|exclude|skip|only)\b|[,;!?]|$)", re.I)


def extract_filters(text, artists=()):
    filters = []
    def add(field, tag, mode, source):
        filters.append(Clause(field=field, tag=tag, mode=mode, source=source))
    def year(m):
        prefix, op, start, suffix, end = m.groups()
        lo = hi = int(start)
        if end:
            hi = int(end)
        elif suffix:
            hi += 9
        elif op in ("before","pre","through","until"):
            lo, hi = 0, hi - int(op in ("before","pre"))
        elif op in ("after","post","since","from"):
            lo, hi = lo + int(op in ("after","post")), 9999
        if lo > hi:
            raise ValueError("Invalid release year range")
        add("year", f"{lo}-{hi}", "exclude" if prefix and prefix!="only" else "require", m[0])
        return " but "
    def artist(m):
        for name in re.split(r"\s+(?:or|and)\s+", m[2]):
            add("artist", name.strip(' ."'), "require" if m[1]=="only" else "exclude", m[0])
        return " but "
    q = text.lower().strip()
    # Keep negation over coordinated lists even when extracting a name or year.
    q = re.sub(r"\b(no|exclude|without|skip|avoid) ([^,;!?]+?)(?=\s+but\b|[,;!?]|$)",
               lambda m: m[1]+" "+re.sub(
                   r"\s+(?:and|or|nor)\s+(?!(?:no|only|exclude|skip|without|not|prefer|mostly|avoid)\b)",
                   ", no ",m[2]) if "between " not in m[2] else m[0], q)
    # Bare names are ambiguous. Accept them only when supplied in the playlist credits.
    for name in sorted(set(artists), key=len, reverse=True):
        if not name or name in TAGS or name not in q:
            continue
        rule = r"\b(no|exclude|skip|without|avoid)\s+(" + re.escape(name) + r")(?=[,;!?]|\s+(?:and|but|or)\b|$)"
        q = re.sub(rule, artist, q)
        q = re.sub(r"(?<!\w)("+re.escape(name)+r")\s+(?:mat lagana|mat bajana|nahi chahiye)\b",
                   r"no artist \1", q)
    q = YEAR.sub(year,q)
    q = ARTIST.sub(artist,q)
    return q, filters


def interpret(text, artists=()):
    key, model = os.getenv("NVIDIA_API_KEY"), os.getenv("NVIDIA_MODEL")
    rest, filters = extract_filters(text, artists)
    normalized = normalize(rest)
    local = offline(normalized)
    provider = "local" if key and model else "offline"
    if local.unresolved and not filters and key and model and not re.search(
            r"\b(no|not|only|without|skip|avoid|except|exclude|excluding|never|nahi|mat|must|don.t|dont|none|minus|remove|bina)\b", normalized):
        provider, local = remote(rest, model)
    return provider, Intent(clauses=filters+local.clauses, unresolved=local.unresolved)


@lru_cache(maxsize=256)
def remote(text, model):
    key = os.environ["NVIDIA_API_KEY"]
    instruction = """Parse desired English/Hinglish music. JSON only: {"c":[[field,tag,mode,weight,source]],"u":[]}.
Use modes prefer,avoid,require,exclude. Default prefer weight 1. u lists unsupported phrases.
Use exact verbatim spans for source. Include every restriction. 'no' means exclude,
'only' require, 'not too' avoid, 'mostly' prefer weight 2, 'slightly' prefer weight 0.5.
Do not treat the current emotion as desired if the listener wants a change.
For OR join tags with |. Thoda = slight. Zyada sad nahi = avoid sad. Use preferences unless explicitly mandatory.
Example: mostly calm, no rap => {"c":[["mood","calm","prefer",2,"mostly calm"],["genre","rap","exclude",1,"no rap"]],"u":[]}
Fields and examples: """ + json.dumps(VOCAB)
    def restrictions(intent):
        return {(c.mode, c.field, tag) for c in intent.clauses
                if c.mode in ("exclude", "require") for tag in [c.tag, *c.alternatives]}

    baseline = offline(text)
    for attempt in range(2):
        response = httpx.post("https://integrate.api.nvidia.com/v1/chat/completions",
                              headers={"Authorization": f"Bearer {key}"}, timeout=15,
                              json={"model": model, "temperature": 0, "max_tokens": 1500,
                                    "messages": [{"role": "system", "content": instruction},
                                                 {"role": "user", "content": text}]})
        response.raise_for_status()
        try:
            content = response.json()["choices"][0]["message"]["content"] or ""
            obj = json.loads(content.strip().removeprefix("```json").removeprefix("```").removesuffix("```"))
            if "c" in obj:
                clauses = []
                for field, tags, mode, weight, source in obj["c"]:
                    tag, *alts = tags.split("|")
                    clauses.append(Clause(field=field, tag=tag, alternatives=alts,
                                          mode=mode, weight=weight, source=source))
                intent = Intent(clauses=clauses, unresolved=obj["u"])
            else:
                intent = Intent.model_validate(obj)
            if not baseline.unresolved and not restrictions(baseline) <= restrictions(intent):
                instruction += "\nPreserve all explicit requirements and exclusions."
                continue
            if all(c.source.casefold() in text.casefold() for c in intent.clauses):
                return "nvidia", intent
        except (KeyError, TypeError, IndexError, ValueError, AttributeError):
            pass
    raise RuntimeError("Invalid model output")
