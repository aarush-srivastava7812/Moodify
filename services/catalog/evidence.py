"""Hard restrictions require independent evidence. Classifier scores only affect ordering."""
import re,json
from functools import lru_cache
from pathlib import Path
from fastapi import HTTPException

@lru_cache(maxsize=1)
def predictions():
    if not Path(__file__).with_name("inference.json").exists(): return {}
    return json.loads(Path(__file__).with_name('inference.json').read_text())

# These concepts do not yet have reliable recording-level negatives.
UNSUPPORTED=(
    (r'\b(?:no|without|avoid|exclude|skip)\b[^.!?;]*\b(?:screaming|repetitive edm)\b',
     'Screamo scores cannot verify screaming or repeated EDM sections.'),
    (r'\b(?:nothing|no|avoid|without|exclude|skip)\b[^.!?;]*\b(?:depressing|aggressive)\b',
     'Mood scores cannot verify absence of depressing content or aggression.'),
    (r'\b(?:typical|usual) gym\b[^.!?;]*\b(?:nahi|mat)\b',
     'Typical gym music has no reliable label. Specify an artist or genre instead.'),
)

def validate(text):
    for pattern,reason in UNSUPPORTED:
        if re.search(pattern,text,re.I):
            raise HTTPException(422,reason)

# A bounded positive signal. No model output can restore a filtered candidate.
MAP={'calm':'chill','dreamy':'chill','cinematic':'soundtrack','melancholic':'sad',
     'happy':'happy','sad':'sad','instrumental':'instrumental','rock':'rock','electronic':'electronic'}

def bonus(uid,stage):
    scores=predictions().get(uid)
    if not scores: return 0
    tags={MAP[k] for k in stage if k in MAP}
    if not tags: return 0
    return 6*sum(scores[t]**.5 for t in tags)/len(tags)
