"""Descriptor classification and nearest-neighbour search within eligible candidates."""
from math import dist

def classify(r):
    voice='instrumental' if r['inst']>=.85 else 'speech-like' if r['speech']>.66 else 'unknown'
    return dict(voice=voice,genres=list(filter(None,r['genres'].split('|'))),
                moods=[k for k in MOODS if r[k]>=65])

MOODS="calm focused groovy happy sad dreamy energetic adrenaline party cinematic uplifting melancholic angry".split()

def vector(r):
    return (r['energy'],r['valence'],r['inst'],r['speech'],r['bpm']/160,r['db']/40,r['groovy']/100)

def order(rows,last):
    # Keep stage fit dominant. Search a sliding top window for smoother transitions.
    pool=list(rows)
    while pool:
        previous=last()
        index=0
        if previous is not None:
            anchor=vector(previous)
            index=max(range(min(32,len(pool))),key=lambda i:
                      pool[i]['fit']+.24*pool[i]['pop']-8*dist(anchor,vector(pool[i])))
        candidate=pool.pop(index)
        yield candidate

