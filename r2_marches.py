from r2_three import track,pick,candidates,MARKS,save_new_report,sys,Path
from r2_army import ARMY,BOUNDS

MARCHES=("sabre.ogg","post.ogg")


def run():
    rows=[]
    for i in (0,1,2,*MARCHES):
        for mark in MARKS:
            start=None if isinstance(i,int) else round(len(track(i)[0])*(MARKS.index(mark)+1)/5)-25
            for j in ((*MARCHES,ARMY) if start is None else (0,1,2,ARMY,*MARCHES)):
                if i==j: continue
                masked=BOUNDS if start is None and j==ARMY else None
                peaks,cut=candidates(i,mark,j,masked,query_frame=start)
                r=pick(peaks,cut)
                rows.append(dict(source=i,target=j,mark=mark,start=start,masked=bool(masked),
                                 cut=cut,review=r["review"],top=r["top"]))
    return rows


if __name__=="__main__":
    rows=run()
    print(len(rows),[(r["source"],r["target"],r["mark"]) for r in rows if r["review"]])
    save_new_report(Path(sys.argv[1]),rows)
