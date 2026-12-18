"""Resolve restrictions separately from approximate ranking terms."""
import re
from fastapi import HTTPException
from library import SCORES,norm,retrieve,title_key
from planner import NON_BREAKUP


import evidence

def search(text,entries,ai,catalog):
    q=text.lower().replace("’","'")
    where,args,notes=[],[],[]
    def add(condition,*values):
        where.append('('+condition+')')
        args.extend(values)
    def clarify(message):
        raise HTTPException(422,message)
    evidence.validate(q)
    if 'nothing released before' in q:
        m=re.search(r'nothing released before (\d{4})',q)
        if m:
            add('year>=?',int(m[1]))
            q=q.replace(m[0],' ')
    def editorial(titles):
        clauses=[]
        for title in titles:
            song=catalog.get(title)
            if not song: continue
            clauses.append("(search=? AND instr(lower(artist),?)>0)")
            args.extend([norm(title),song['artist'].split(',')[0].lower()])
        add(' OR '.join(clauses) or '0')
    def exclude_credit(name):
        name=name.strip(' ."')
        if not name: clarify("Specify the artist to exclude.")
        add("instr(lower(artist),?)=0",name)
    def title(m):
        add('search<>?',title_key(m[1]))
        return ' '
    q=re.sub(r'\b(?:no|exclude|without) title "([^"]+)"',title,q)
    def fragments(m):
        for part in re.split(r',|\bor\b|\band\b',m[1]):
            if part.strip(): add('instr(lower(title),?)=0',part.strip())
        return ' '
    q=re.sub(r'(?:anything )?(?:containing|with) ([a-z, ]+?) in (?:the|its) title',fragments,q)
    def artist(m):
        for name in re.split(' or | and ',m[1]): exclude_credit(name)
        return ' '
    q=re.sub(r'(?:no|without|exclude|skip) (?:artist|songs by|by) ("[^"]+"|[^,;.?!]+)',artist,q)
    def hindi_artist(m):
        exclude_credit(m[1])
        return ' '
    q=re.sub(r'\b(?:bas )?([a-z]+ [a-z]+) nahi(?=,|\.|$)',lambda m:
             m[0] if m[1].endswith(('songs','rap','bilkul','bhi')) else hindi_artist(m),q)
    genre_pair='pop' in q and 'rock' in q and not re.search(r'(?:no|exclude|avoid) (?:pop|rock)',q)
    if genre_pair: add("genres like '%pop%' OR genres like '%rock%'")
    if 'energetic' in q and genre_pair: add('energetic>=60')
    for group in re.findall(r'\bexclude ([^.!?;]+)',q):
        for token in re.split(r',\s*(?:and )?',group):
            name=token.strip()
            if not name: continue
            if name=='completely instrumental tracks':
                add('inst<=0.1')
            elif name in ('rap','phonk','instrumental','sung'):
                q=q.replace('exclude '+name,'no '+name)
                continue
            elif name in {a.lower().strip() for s in catalog.values() for a in s['artist'].split(',')}:
                exclude_credit(name)
            else: clarify("Use an explicit artist or title exclusion.")
        q=q.replace('exclude '+group,' ')
    era=None
    years=re.search(r'\b(?:between|from|released in) (\d{4})(?:\s*(?:and|to|-|–)\s*(\d{4}))?',q)
    if years:
        lo,hi=int(years[1]),int(years[2] or years[1])
        if 'prefer' not in q[:years.start()].split('.')[-1]:
            add("year between ? and ?",lo,hi)
        else:
            era=(lo,hi)
            notes.append("Matched album dates receive a preference boost.")
        q=q.replace(years[0],' ')
    if re.search(r'\b\d{4}\b',q):
        clarify("Use between YYYY and YYYY for a verified release range.")
    theme=r'\b(?:no|avoid|without|exclude) (?:romantic )?(?:heartbreak|break[ -]?up)(?: songs| music)?\b|break[ -]?up songs nahi'
    if re.search(theme,q):
        editorial(sorted(NON_BREAKUP))
        notes.append("Only editorially reviewed non-breakup tracks.")
        q=re.sub(theme,' ',q)
    quiet=r'(?:zyada |bahut )?loud (?:bhi )?nahi|not too loud|kaan na phaad de'
    if re.search(quiet,q):
        add('db<=-7')
        notes.append("Loudness capped at −7 dB.")
        q=re.sub(quiet,' ',q)
    q=q.replace("i don't want songs that make me feel worse","")
    if "anything too slow" in q:
        add("bpm>=100")
        q=q.replace('anything too slow','')
    unique='avoid repeating artists' in q
    q=q.replace('avoid repeating artists','')
    if re.search(r"vocals.*(?:aren't|not) distracting",q):
        add('inst>=0.85')
        notes.append("Selected likely instrumentals to minimize vocal distraction.")
        q=re.sub(r"(?:aren't|not) distracting","",q)
    q=q.replace("punjabi rap nahi","no rap")
    banned=set()
    def filter_tag(m):
        tag=m[2]
        if m[1] in ('only','sirf'):
            if tag in ('hindi','english'): add('lang=?',tag)
            elif tag=='instrumental': add('inst>=0.85')
            else: clarify("This required attribute is unavailable.")
        else: banned.add(tag)
        return ' '
    q=re.sub(r'\b(phonk|rap|instrumental) (?:bilkul )?nahi\b',r'no \1',q)
    q=re.sub(r'\b(no|avoid|skip|without|not|only|sirf) (?:completely )?(instrumental|rap|phonk|sung|hindi|english)\b',filter_tag,q)
    if re.search(r"\b(no|never|without|avoid|except|not|nothing|skip|only|exclude|nahi|mat|bina|sirf)\b|n't\b",q):
        clarify("An exclusion could not be verified. Specify artist, title, vocals or dates explicitly.")
    if 'hindi' in q and 'english' not in q: add("lang='hindi'")
    if 'english' in q and 'hindi' not in q: add("lang='english'")
    prefs=[]
    if ai:
        if ai.unresolved and not (theme and any("non-breakup" in note for note in notes) or
                                 "distracting" in q or unique or genre_pair):
            clarify("The requested restriction has no reliable catalog evidence.")
        for clause in ai.clauses:
            if clause.mode=='prefer' and clause.tag in SCORES: prefs.append(clause.tag)
            if clause.mode=='exclude' and re.search(r'\b(?:no|without|avoid|exclude) '+re.escape(clause.tag)+r'\b',text.lower()): banned.add(clause.tag)
    if 'instrumental' in banned: add('inst<=0.1')
    if 'sung' in banned: add('inst>=0.85')
    for tag in banned-{'instrumental','sung'}:
        editorial([s['title'] for s in catalog.values() if tag in s['absent']])
    for word,tag in [('sukoon','calm'),('joshile','energetic'),('peaceful','calm'),('coding','focused'),
                     ('rhythmic','groovy'),('confidence','uplifting'),('race','adrenaline'),('hopeful','uplifting'),
                     ('nostalgia','nostalgic'),('medium-paced','medium'),('dark','melancholic')]:
        if word in q: prefs.append(tag)
    prefs+=re.findall(r'\b(?:'+'|'.join(SCORES)+r')\b',q)
    prefs=list(dict.fromkeys(prefs))
    if not prefs: clarify("Try a mood such as calm, dreamy or energetic.")
    if 'fast' in prefs and ('focused' in prefs or 'calm' in prefs):
        add('bpm between 120 and 165 AND energy between 0.18 and 0.72')
    sequence=bool(re.search(r'\b(?:start|begin|pehle)\b',q) and re.search('middle|end with|finish with',q))
    rise=bool(re.search('gradually|dheere dheere',q))
    return retrieve(where,args,prefs,entries,sequence,rise,unique,notes,'nvidia' if ai else 'local',era)
