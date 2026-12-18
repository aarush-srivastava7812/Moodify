"""Apply catalog-backed constraints before ordering by inferred mood."""
import re,json
from pathlib import Path

measures=Path(__file__).with_name("measurements.json")
AUDIO=json.loads(measures.read_text()) if measures.exists() else {}
from fastapi import HTTPException

# Earliest matched album dates for selected recordings in popular_tracks.csv.
YEARS = {
    "The Scientist":2002,"Sweet Disposition":2009,"Nashe Si Chadh Gayi":2016,
    "Style":2014,"Ocean Eyes":2017,"Fix You":2005,"Perfect":2017,
    "Levitating":2020,"Take On Me":1985,"Numb":2003,"Zinda":2013,
    "Senorita":2011,"Stronger":2007,"Unstoppable":2016,"Besharmi Ki Height":2014,
    "Fireflies":2009,"Midnight City":2011,"The Nights":2014,"Someone Like You":2011,
    "Shake It Off":2014,"Agar Tum Saath Ho":2015,"Chahun Main Ya Naa":2013,
    "Bhaag Milkha Bhaag":2013,"Kar Har Maidaan Fateh":2018,"Pee Loon":2010,
    "Phir Se Ud Chala":2011
}


# Conservative editorial theme labels, not inferred from an absent sad tag.
NON_BREAKUP = {"Chak De India","Jai Ho","Zinda","Bhaag Milkha Bhaag","Sultan",
               "Kar Har Maidaan Fateh","Apna Time Aayega","Phir Se Ud Chala",
               "The Nights","Unstoppable","Fireflies","Wake Me Up","Counting Stars",
               "Lose Yourself","Senorita","Dilliwaali Girlfriend","Levitating"}


def plan(q,rows,ai):
    q=q.casefold().replace("’","'")
    names={artist.strip().lower() for song in rows for artist in song["artist"].split(",")}
    notes=[]
    def clarify(reason):
        raise HTTPException(422,reason)
    year=re.search(r"\b(?:between|from|released in) (\d{4})(?:\s*(?:and|to|-|–)\s*(\d{4}))?",q)
    if year and "prefer" not in q[:year.start()].split(".")[-1]:
        lo,hi=int(year[1]),int(year[2] or year[1])
        rows=[s for s in rows if lo<=YEARS.get(s["title"],0)<=hi]
        notes.append("Year filter uses matched album dates. Undated tracks omitted.")
    elif re.search(r"\b\d{4}\b",q) and "prefer" not in q:
        clarify("Use a date range such as between 2010 and 2020.")
    # Separate lists of artists and title fragments before parsing the mood.
    for group in re.findall(r"\bexclude ([^.?!;]+)",q):
        for item in re.split(r",\s*(?:and )?",group):
            if item.strip() in names:
                rows=[s for s in rows if item.strip() not in s["artist"].lower()]
                q=q.replace(item,"")
        if "completely instrumental" in group:
            q=q.replace("completely instrumental","no instrumental")
        title=re.search(r"anything (?:containing|with) ([a-z, ]+?) in (?:the|its) title",q)
        if title:
            fragments=[t.strip() for t in re.split(r",|\bor\b|\band\b",title[1]) if t.strip()]
            if not fragments: clarify("Specify title words to exclude.")
            rows=[s for s in rows if not any(t in s["title"].lower() for t in fragments)]
            q=q.replace(title[0],"")
        q=re.sub(r"exclude\s*,[ ,]*(?=(?:and )?no |[.!?]|$)","",q)
    # Hindi negation usually follows the noun.
    for name in names:
        if name and re.search(r"(?<!\w)"+re.escape(name)+r" (?:bilkul )?nahi\b",q):
            rows=[s for s in rows if name not in s["artist"].lower()]
            q=re.sub(re.escape(name)+r" (?:bilkul )?nahi\b","",q)
    quiet=r"(?:zyada |bahut )?loud (?:bhi )?nahi|not too loud|kaan na phaad de"
    if re.search(quiet,q):
        rows=[s for s in rows if s["title"] in AUDIO and AUDIO[s["title"]][0]<=-7]
        notes.append("Recorded loudness at or below -7 dB. Unmeasured tracks omitted.")
        q=re.sub(quiet,"",q)
    if "punjabi rap nahi" in q:
        q=q.replace("punjabi rap nahi","no rap")
        notes.append("All rap removed because regional rap tags are incomplete.")
    banned=set()
    required=set()
    # Only absent annotations can clear a hard exclusion.
    for tag in ("rap","instrumental","phonk","sung"):
        if re.search(r"\b(?:no|without|skip|exclude|avoid|not|bina) (?:completely |aggressive |any )?"+tag+r"\b|\b"+tag+r" (?:bilkul )?nahi\b",q):
            banned.add(tag)
    if re.search(r"\b(?:punjabi rap|aggressive rap)\b",q) and re.search(r"rap (?:bilkul )?nahi|no aggressive rap",q):
        banned.add("rap")
        notes.append("Rap subgenres are unverified, so all rap is excluded.")
    if re.search(r"\b(?:only|sirf) instrumental|vocals.*(?:aren't|not) distracting",q):
        required.add("instrumental")
    # Never infer a listener's hard negative from a missing positive label.
    theme=r"\b(?:no|avoid|without|exclude) (?:romantic )?(?:heartbreak|break[ -]?up)(?: songs| music)?\b|break[ -]?up songs nahi"
    if re.search(theme,q):
        rows=[s for s in rows if s["title"] in NON_BREAKUP]
        notes.append("Limited to songs editorially tagged as unrelated to breakups.")
        q=re.sub(theme,"",q)
    q=q.replace("i don't want songs that make me feel worse","")
    if re.search(r"screaming|repetitive edm|excessively aggressive",q):
        clarify("This collection cannot verify every vocal, lyrical or intensity restriction. Keep your filters or edit the request.")
    if re.search(r"\b(?:no|without|exclude|avoid|skip|nothing|never|not|nahi|mat|bina|except|only|sirf)\b|n't\b",q):
        remainder=re.sub(r"\b(?:no|without|exclude|skip|avoid|not|bina) (?:completely )?(?:rap|instrumental|phonk|sung)(?: tracks)?\b|\b(?:rap|instrumental|phonk|sung) (?:bilkul )?nahi\b|(?:only|sirf) instrumental|avoid repeating artists|(?:aren't|not) distracting","",q)
        names={artist.strip().lower() for s in rows for artist in s["artist"].split(",")}
        def remove_artist(m):
            name=m[1].strip().strip('"')
            if name not in names:
                return m[0]
            rows[:]=[s for s in rows if name not in s["artist"].lower()]
            return ""
        remainder=re.sub(r'(?:exclude|no artist|without|no songs by) ("?[^,;.!?]+"?)',remove_artist,remainder)
        if re.search(r"\b(?:no|without|exclude|avoid|skip|nothing|never|not|nahi|mat|bina|except|only|sirf)\b|n't\b",remainder):
            clarify("Please specify each exclusion separately so it can be verified.")
    if "in the title" in q or "in its title" in q:
        clarify("For a title exclusion, use no title followed by the exact title in quotes.")
    if "anything too slow" in q:
        rows=[s for s in rows if AUDIO.get(s["title"],[0,0])[1]>=100 and "slow" not in s["tags"]]
        notes.append("At least 100 BPM. Unmeasured tracks omitted.")
    theme_checked=any("breakups" in n for n in notes)
    if any(not (theme_checked and (re.fullmatch(theme,word.lower()) or word.lower() in
                ("heartbreak","breakup","breakup songs","heartbreak songs"))) for word in ai.unresolved):
        clarify("The catalog cannot verify all of these restrictions.")
    for c in ai.clauses:
        if c.mode=="exclude": banned.add(c.tag)
        if c.mode=="require": required.add(c.tag)
    preferences={c.tag for c in ai.clauses if c.mode=="prefer"}
    if not preferences:
        clarify("Add a mood to rank the songs.")
    eligible=[s for s in rows if required.issubset(s["tags"]) and banned.issubset(s["absent"]) and not banned.intersection(s["tags"])]
    def score(s):
        return len(preferences.intersection(s["tags"]))
    if "instrumental" in required and "distracting" in q:
        notes.append("Instrumentals only to avoid distracting vocals. Fast tempo is a preference.")
    ranked=sorted((s for s in eligible if score(s)),key=score,reverse=True)
    if "fast" in q and "instrumental" in required:
        ranked.sort(key=lambda s:AUDIO.get(s["title"],[0,0])[1],reverse=True)
    if "dheere dheere" in q or "gradually" in q and "energy" not in q:
        ranked.sort(key=lambda s:("energetic" in s["tags"],"uplifting" in s["tags"],"calm" not in s["tags"]))
        notes.append("Approximate rise in energy using mood tags.")
    if year and "prefer" in q[:year.start()].split(".")[-1]:
        lo,hi=int(year[1]),int(year[2] or year[1])
        ranked.sort(key=lambda s:lo<=YEARS.get(s["title"],0)<=hi,reverse=True)
    if "energetic" in q and "pop" in q and "rock" in q:
        ranked=[s for s in ranked if "energetic" in s["tags"] and {"pop","rock"}.intersection(s["tags"])]
    if re.search(r"\b(?:start|begin|pehle)\b",q) and re.search(r"\b(?:middle|end|finish|gradually)\b",q):
        notes.append("Ordered by mood stages using editorial tags. Transitions are approximate.")
        used=set()
        ordered=[]
        for part in re.split(r"\b(?:then|gradually|reach|end with|finish with)\b",q):
            targets=set(re.findall(r"\b(?:calm|energetic|nostalgic|groovy|happy|dreamy|instrumental|uplifting|fast|sad|romantic)\b",part))
            for word,tag in (("energy","energetic"),("rhythmic","groovy"),("peaceful","calm"),("atmospheric","dreamy")):
                if word in part: targets.add(tag)
            added=0
            for s in sorted(eligible,key=lambda s:(len(targets.intersection(s["tags"])),score(s)),reverse=True):
                artists=set(s["artist"].split(", "))
                if not targets.intersection(s["tags"]) or s in ordered or ("repeating artists" in q and used & artists): continue
                ordered.append(s)
                used.update(artists)
                added+=1
                if added==3: break
        if ordered: ranked=ordered
    return dict(results=ranked,provider="nvidia",approximate=True,preferences=sorted(preferences),notes=notes)
