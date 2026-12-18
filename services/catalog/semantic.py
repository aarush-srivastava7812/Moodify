"""Constrained NVIDIA parser for editorial tags."""
import os,json,httpx
from music_engine import Intent,Clause
from music_intent import TAGS


from functools import lru_cache

client = httpx.Client(timeout=12)


@lru_cache(maxsize=128)
def parse(text, known):
    instruction = ("Return ONLY a JSON object with four arrays of strings: "
        '{"prefer":["calm"],"exclude":["rap"],"require":[],"unsupported":[]}. '
        "Map desired English/Hinglish sound to 2-4 closest tags. Tempo and mood are preferences unless explicitly mandatory. Ignore current mood. "
        "Only use these tags: "+", ".join(sorted(known))+". "
        "Use prefer for soft preferences, even if approximate. Never drop a strict restriction. "
        "Put impossible hard filters in unsupported. Breakup themes, sequencing, artist, release year "
        "and title exclusions are handled separately. For non-distracting vocals use instrumental. Do not infer exclusions. No explanation.")
    response=client.post("https://integrate.api.nvidia.com/v1/chat/completions",
        headers={"Authorization":"Bearer "+os.environ["NVIDIA_API_KEY"]},
        json={"model":os.getenv("NVIDIA_MODEL") or "thinkingmachines/inkling-2-mini","temperature":0,"reasoning_effort":"low","max_tokens":1400,"response_format":{"type":"json_object"},
              "messages":[{"role":"system","content":instruction},{"role":"user","content":text}]})
    response.raise_for_status()
    raw=response.json()["choices"][0]["message"]["content"] or ""
    obj=json.loads(raw.strip().removeprefix("```json").removesuffix("```"))
    if set(obj)!={"prefer","exclude","require","unsupported"} or not all(
            isinstance(a,list) and all(isinstance(t,str) for t in a) for a in obj.values()):
        raise ValueError("Invalid format")
    clauses=[]
    for mode in ("prefer","exclude","require"):
        for tag in dict.fromkeys(obj[mode]):
            if tag not in known:
                obj["unsupported"].append(tag)
                continue
            field,key=TAGS[tag]
            clauses.append(Clause(field=field,tag=key,mode=mode,source=tag))
    return Intent(clauses=clauses,unresolved=obj["unsupported"])
