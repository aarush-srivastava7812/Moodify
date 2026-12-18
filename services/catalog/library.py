import evidence
from classification import classify, order
import hashlib,json
import re,sqlite3,unicodedata
from contextlib import closing
from functools import lru_cache
from fastapi import HTTPException
from pathlib import Path

DB=Path(__file__).with_name('library.db')


def connect():
    if not DB.exists(): raise HTTPException(503,"Local catalog is unavailable")
    db=sqlite3.connect(DB.as_uri()+'?mode=ro&immutable=1',uri=True)
    db.row_factory=sqlite3.Row
    db.execute("pragma cache_size=-4096")
    return db


@lru_cache(maxsize=1)
def stats():
    if not DB.exists(): return None
    with closing(connect()) as db:
        return dict(db.execute('select * from stats').fetchone())


def norm(s):
    return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold()))


def profiles(s):
    """Continuous descriptor scores, not calibrated mood probabilities."""
    e,d,v,a,i,t=(s[k] for k in ('energy','dance','valence','acoustic','inst','speech'))
    speed=max(0,min(1,(s['bpm']-75)/85))
    low=1-e
    # A fast beat grid can describe a quiet performance in half time.
    perceived=speed
    if s['bpm']>=150 and e<.7 and d<.6:
        perceived=max(0,(s['bpm']/2-75)/85)
    return dict(calm=.55*low+.3*a+.15*(1-perceived),
        focused=.55*i+.25*(1-t)+.2*(1-abs(e-.45)),
        groovy=.65*d+.2*e+.15*v,
        happy=.7*v+.2*d+.1*e,
        sad=.55*(1-v)+.3*low+.15*a,
        dreamy=.4*i+.35*a+.25*low,
        energetic=.65*e+.25*speed+.1*d,
        adrenaline=.55*e+.3*speed+.15*(1-a),
        party=.45*d+.35*e+.2*v,
        cinematic=.45*i+.25*e+.2*(1-d)+.1*(1-t),
        uplifting=.45*v+.4*e+.15*speed,
        melancholic=.45*(1-v)+.35*a+.2*low,
        angry=.5*e+.3*(1-v)+.2*(1-a))


@lru_cache(maxsize=1)
def edition_aliases():
    if not DB.with_name("editions.json").exists(): return {}
    return json.loads(DB.with_name("editions.json").read_text(encoding="utf8"))["aliases"]


def title_key(title):
    # Recognize original edition labels when importing older track lists.
    key = norm(title)
    return edition_aliases().get(hashlib.sha256(key.encode()).hexdigest(), key)


def identify(db,entries):
    found=set()
    missing=[]
    for entry in entries:
        candidates=db.execute("SELECT rowid,artist FROM tracks WHERE search=?",(title_key(entry.title),)).fetchall()
        names=norm(entry.artist)
        exact=[r[0] for r in candidates if names and names==norm(r[1])]
        matches=exact or [r[0] for r in candidates if not names
                 or names in {norm(n) for n in r[1].split(', ')}]
        if len(matches)==1:
            found.add(matches[0])
        else:
            missing.append(entry.title)
    return sorted(found),missing


SCORES={s:s for s in "calm focused groovy happy sad dreamy energetic adrenaline party cinematic uplifting melancholic angry".split()}
SCORES.update(fast="min(100,max(0,bpm-65))",slow="min(100,max(0,170-bpm))",
              medium="max(0,100-abs(bpm-110)*2)",instrumental="100*inst",
              sung="100*(1-inst)",nostalgic="case when year between 1960 and 2018 then 100 else 0 end",
              romantic="case when genres like '%romance%' then 100 else 0 end",
              quiet="min(100,-db*7)",loud="max(0,100+db*6)")
for tag in "rock pop indie classical edm electronic piano jazz acoustic metal funk dance".split():
    SCORES[tag]=f"case when genres like '%{tag}%' then 100 else 0 end"
for tag in ("english","hindi"):
    SCORES[tag]=f"case when lang='{tag}' then 100 else 0 end"


def describe(r):
    tags=sorted((SCORES.keys() & r.keys())-{'pop'},key=lambda k:(-r[k],k))
    labels=[k for k in tags if r[k]>=65][:3]
    labels.extend(filter(None,[r['lang'],*r['genres'].split('|')]))
    if r['inst']>=.85: labels.append('instrumental')
    return dict(ml_linked=r["uid"] in evidence.predictions(),classification=classify(r),title=r['title'],artist=r['artist'],tags=list(dict.fromkeys(labels)),
                cover=f"art/{r['rowid']%65}.jpg",bpm=round(r['bpm']),year=r['year'] or None,
                loudness=round(r['db'],1),track_id=r['uid'])


def retrieve(where,args,preferences,entries,sequence,rise,unique,notes,provider,era=None):
    with closing(connect()) as db:
        missing=[]
        size=stats()['total']
        if entries is not None:
            ids,missing=identify(db,entries)
            size=len(ids)
            where.append("rowid in ("+','.join('?' for _ in ids)+")")
            args.extend(ids)
        else:
            where.append("instr('|'||genres||'|','|sleep|')=0")
        seen=set()
        selected=[]
        artists=set()
        stages=[preferences]
        if sequence:
            stages=[['calm','dreamy'],['groovy'],['energetic','adrenaline'],['calm','nostalgic']]
            notes.append("Four stages from calm through peak energy and back.")
        elif rise:
            stages=[['calm','melancholic'],['uplifting'],['energetic','happy']]
            notes.append("Ordered from softer to more energetic tracks.")
        previous=None
        for stage in stages:
            terms=[SCORES[t] for t in stage if t in SCORES]
            if not terms:
                raise HTTPException(422,"Specify a supported mood or genre.")
            score="("+"+".join(terms)+")/"+str(float(len(terms)))
            if "fast" in stage and "focused" in stage:
                score=f"({score})*0.65+0.20*focused+0.15*calm-abs(bpm-132)*0.25"
            if 'cinematic' in stage:
                score=f"({score})+case when genres like '%soundtrack%' or genres like '%score%' or genres like '%classical%' then 15 else 0 end"
            if era:
                lo,hi=era
                score=f"({score})+case when year between {int(lo)} and {int(hi)} then 18 else 0 end"
            # Only expressions from the static map above enter the SQL.
            sql=("SELECT rowid,*, "+score+" AS fit FROM tracks WHERE "+
                 ' AND '.join(['bpm between 35 and 230',*where])+" ORDER BY (fit+0.24*pop) DESC,rowid LIMIT 160")
            added=0
            candidates=[dict(r) for r in db.execute(sql,args) if r['fit']>=40]
            for row in candidates:
                row['fit']+=evidence.bonus(row['uid'],stage)
            candidates.sort(key=lambda r:r['fit']+.24*r['pop'],reverse=True)
            for r in order(candidates,lambda: previous) if sequence or rise else candidates:
                if r['fit']<40: continue
                credits={norm(n) for n in r['artist'].split(', ')}
                key=(norm(re.split(r' - | \[| \(',r['title'])[0]),norm(r['artist'].split(', ')[0]))
                if any((key[0],credit) in seen for credit in credits) or (unique and credits & artists):
                    continue
                seen.update((key[0],credit) for credit in credits)
                artists.update(credits)
                selected.append(describe(r))
                previous=r
                added+=1
                if added>=max(1,20//len(stages)): break
        return dict(results=selected,provider=provider,preferences=preferences,
                    notes=notes,approximate=True,identified=size,missing=missing)
