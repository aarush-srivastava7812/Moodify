"""Offline importer. Keep raw research data outside the checkout."""
import ast,csv,io,json,re,sqlite3,zipfile
from pathlib import Path
from library import DB,norm,profiles

DATA=Path(__file__).resolve().parents[2]/'data'

def build():
    songs={}
    ids={}
    def add(row,title,artist,genre,year=0):
        uid=row.get('track_id') or row['id']
        key=(norm(title),norm(artist))
        if not all(key) or not uid or len(title)>300 or len(artist)>500: return
        if uid in ids: key=ids[uid]
        ids[uid]=key
        if key not in songs:
            songs[key]=dict(title=title,artist=artist,genres=set(),year=year,lang='',uid=uid,
                bpm=float(row['tempo']),db=float(row['loudness']),energy=float(row['energy']),
                dance=float(row['danceability']),valence=float(row['valence']),
                acoustic=float(row['acousticness']),inst=float(row['instrumentalness']),
                speech=float(row['speechiness']),pop=int(row.get('popularity',0)))
        song=songs[key]
        if genre: song['genres'].add(genre)
        if year and not song['year']: song['year']=year

    with open(DATA/'dataset.csv',encoding='utf8') as f:
        for row in csv.DictReader(f):
            add(row,row['track_name'],row['artists'].replace(';',', '),row['track_genre'])
    meta={}
    hindi={}
    with open(DATA/'popular_tracks.csv',encoding='utf8') as f:
        for row in csv.DictReader(f):
            lang={'[\'hi\']':'hindi','[\'en\']':'english'}.get(row['language'],'')
            m=re.search(r"'year': (\d{4})",row['album_date'])
            if lang=='hindi':
                key=norm(row['name'])
                for a in ast.literal_eval(row['artists']):
                    if a['role']=='ARTIST_ROLE_MAIN_ARTIST':
                        hindi.setdefault(key,[]).append((norm(a['artist_name']),float(row['duration'])))
            meta[row['uri']]=(lang,int(m[1]) if m else 0)
    with zipfile.ZipFile(DATA/'extra_tracks.zip') as z, z.open('tracks_features.csv') as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw,encoding='utf8')):
            uid=row['id']
            if uid not in ids and uid not in meta:
                candidates=hindi.get(norm(row['name']))
                if not candidates: continue
                names=ast.literal_eval(row['artists'])
                if not names or not any(norm(names[0])==a and abs(float(row['duration_ms'])-ms)<=1500 for a,ms in candidates): continue
                meta[uid]=('hindi',int(row['year']))
            if uid in ids:
                songs[ids[uid]]['year']=int(row['year'])
            else:
                add(row,row['name'],', '.join(ast.literal_eval(row['artists'])),'',int(row['year']))
    with zipfile.ZipFile(DATA/'india.zip') as z,z.open(next(name for name in z.namelist() if name.lower().endswith('tracks.csv'))) as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw,encoding='utf-8-sig')):
            uid=row['track_id']
            if row['language']!='Hindi' or not re.fullmatch('[A-Za-z0-9]{22}',uid): continue
            if not 35<=float(row['tempo'])<=230 or not 0<float(row['energy'])<=1: continue
            if meta.get(uid,('',))[0]=='english': continue
            if uid not in ids:
                key=norm(row['track_name']),norm(row['artist_name'])
                if key in songs: continue
                add(row,row['track_name'],row['artist_name'],'',int(row['year']))
            meta[uid]=('hindi',meta.get(uid,('',0))[1] or int(row['year']))
    for uid,key in ids.items():
        if meta.get(uid,('',))[0]=='hindi' and songs[key]['uid'] not in meta:
            songs[key]['lang']='hindi'
    for song in songs.values():
        if song['uid'] in meta:
            lang,year=meta[song['uid']]
            song['lang']=lang
            song['year']=year or song['year']
    print(len(songs),sum(s['lang']=='hindi' for s in songs.values()),flush=True)
    assert len(songs)>=80000
    db=sqlite3.connect(DB.with_suffix('.tmp'))
    db.execute('DROP TABLE IF EXISTS tracks')
    fields=list(profiles(next(iter(songs.values()))))
    db.execute('CREATE TABLE tracks (title,artist,search,genres,year,lang,uid,bpm,db,inst,speech,pop,energy,valence,'+','.join(fields)+')')
    editorial={(norm(s["title"]),norm(s["artist"])):s["tags"] for s in
               json.loads((DATA.parent/"apps/web/site/catalog.json").read_text(encoding="utf8"))}
    editions=json.loads(DB.with_name("editions.json").read_text(encoding="utf8"))["titles"] if DB.with_name("editions.json").exists() else {}
    def rows():
        for (title,_),s in songs.items():
            scores=profiles(s)
            for tag in editorial.get((title,norm(s['artist'])),[]):
                if tag in scores:
                    scores[tag]=max(.75,scores[tag])
            label,key=editions.get(s['uid'],(s['title'],title))
            yield (label,s['artist'],key,'|'.join(sorted(s['genres'])),s['year'],s['lang'],s['uid'],
                   s['bpm'],s['db'],s['inst'],s['speech'],s['pop'],s['energy'],s['valence'],
                   *[round(x*100) for x in scores.values()])
    db.executemany('INSERT INTO tracks VALUES ('+','.join(['?']*(14+len(fields)))+')',rows())
    db.execute('CREATE INDEX lookup ON tracks(search)')
    db.execute('CREATE UNIQUE INDEX recordings ON tracks(uid)')
    db.execute('CREATE TABLE stats AS SELECT count(*) total,sum(lang="hindi") hindi,sum(year>0) dated FROM tracks')
    db.commit()
    db.close()
    DB.with_suffix('.tmp').replace(DB)

if __name__=='__main__': build()
