"""Optional ID-only enrichment. Never associate batch results by position."""
import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import httpx


def fetch(client, batch, fields):
    for attempt in range(3):
        try:
            response = client.get("https://api.reccobeats.com/v1/audio-features?ids="+",".join(batch))
            if response.status_code == 429:
                delay = float(response.headers.get("Retry-After","3"))
                if delay > 20:
                    return None
                time.sleep(delay)
                continue
            response.raise_for_status()
            rows = response.json()["content"]
            if not isinstance(rows,list):
                return None
            found = {}
            for row in rows:
                uid = row.get("href","").rpartition("/track/")[-1]
                if uid not in batch:
                    continue
                if all(isinstance(row.get(k),(float,int)) and
                       0 <= row[k] <= (350 if k=="tempo" else 1) for k in fields) and row["tempo"]>0:
                    found[uid] = {k:row[k] for k in fields}
            return found
        except (httpx.HTTPError,ValueError,TypeError,KeyError,AttributeError):
            time.sleep(1+attempt)
    return None


def enrich(pool, fields):
    ids = sorted({e.id for e,uid,_ in pool if uid!=e.id})
    values = {}
    folder = Path("data/private")
    folder.mkdir(exist_ok=True,parents=True)
    with closing(sqlite3.connect(folder/"recco.sqlite")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS features(id TEXT PRIMARY KEY, payload TEXT, expires REAL)")
        for i in range(0,len(ids),500):
            chunk = ids[i:i+500]
            sql = "SELECT id,payload FROM features WHERE expires>? AND id IN ("+",".join("?"*len(chunk))+")"
            values.update((uid,json.loads(raw)) for uid,raw in db.execute(sql,[time.time(),*chunk]))
        pending = [uid for uid in ids if uid not in values]
        if pending:
            with httpx.Client(timeout=15) as client:
                for i in range(0,len(pending),40):
                    batch = pending[i:i+40]
                    found = fetch(client,batch,fields)
                    if found is None:
                        break
                    for uid in batch:
                        value = found.get(uid)
                        values[uid] = value
                        db.execute("INSERT OR REPLACE INTO features VALUES (?,?,?)",
                                   (uid,json.dumps(value),time.time()+(604800 if value else 3600)))
                    db.commit()
    updated = [(e,e.id,dict(values[e.id],genres=set(),remote=True)) if values.get(e.id)
               else (e,uid,f) for e,uid,f in pool]
    return updated,dict(requested=len(pending),failed=len(ids)-len(values),
                        found=sum(bool(v) for v in values.values()))
