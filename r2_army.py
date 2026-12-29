from r2_three import candidates,pick,MARKS,save_new_report,Path,sys

ARMY="army-stars.ogg"
OTHERS=("usa-band.ogg","syne-army.ogg","france-navy.ogg","rag.ogg","livery-stable-blues-1917.ogg","vesti-la-giubba-1907.ogg")
BOUNDS=(122.1,149.7)


def extension():
    rows=[]
    for j in (ARMY,*OTHERS):
        for i in range(3):
            for mark in MARKS:
                peaks,cut=candidates(i,mark,j)
                row=dict(source=i,target=j,mark=mark,cut=cut,**pick(peaks,cut))
                if j==ARMY:
                    row["missing"]=pick(*candidates(i,mark,j,BOUNDS))["review"]
                    expected=sum(BOUNDS)/2-12+mark+2.5
                    for k in ("top","review"):
                        row[k+"_hit"]=bool(row[k] and abs(row[k]["center"]-expected)<=2)
                rows.append(row)
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),extension())
