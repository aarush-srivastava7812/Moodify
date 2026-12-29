"""Post hoc analysis only. Check full phrase versus the short window."""
from r2_voice_check import ensemble,counts,HZ,N,paths,Path,np,sys,json,save_new_report


def extend(rows):
    target,_=ensemble("LI","FullChoir",3)
    other,_=ensemble("TP","FullChoir",1)
    for row in rows:
        part=row["part"]
        x=ensemble("LI",row["band"],row["take"])[0][part]
        a=round(row["at"]*HZ)
        left=max(0,a-N)
        q=x[left:a+2*N]
        q=q/np.maximum(q.sum(axis=1,keepdims=True),1e-8)
        for key,y in (("full",sum(target.values())),("minus",sum(v for k,v in target.items() if k!=part)),("other",sum(other.values()))):
            h=row[key]
            trace=paths(q@np.minimum(y,1).T,trace=True)
            start=trace[a-left]/HZ
            end=(trace[a-left+N-1]+1)/HZ
            h["phrase"]=[start,end]
            h["stable"]=h["confirmed"] and max(abs(h["start"]-start),abs(h["end"]-end))<=.400001
    return rows


if __name__=="__main__":
    rows=extend(json.loads(Path(sys.argv[1]).read_text()))
    print(counts(rows,"stable"))
    save_new_report(Path(sys.argv[2]),rows)
