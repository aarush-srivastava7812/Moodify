from r2_bricks import tables,run,Path,sys,save_new_report,np


def unique(q,pool):
    def relative(v): return np.array(v)-v[0][0]
    opts=[j for j,v in pool.items() if len(v)==len(q) and np.max(abs(relative(v)-relative(q)))<=.1]
    return opts[0] if len(opts)==1 else None


def verify():
    data=run()
    tracks={(w,n):v for w,p,n,v in tables()}
    for r in data["rows"]:
        k=r["block"]
        q=tracks[r["work"],r["source"]][k]
        pool=tracks[r["work"],r["target"]]
        r["strict"]=unique(q,pool)
        r["missing"]=unique(q,{j:v for j,v in pool.items() if j!=k})
    return data


if __name__=="__main__":
    data=verify()
    rows=data["rows"]
    print(len(rows),sum(r["strict"]==r["block"] for r in rows),sum(r["strict"] is None for r in rows),
          sum(r["missing"] is not None for r in rows))
    save_new_report(Path(sys.argv[1]),data)
