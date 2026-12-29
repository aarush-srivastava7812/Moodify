from r2_worker import Worker, pcm, Path, sys, np, fingerprint, save_new_report

SOURCES = ("ca-n.ogg", "ca-m.oga", "ca-j.ogg")
OTHERS = ("usa-band.ogg", "france-navy.ogg", "syne-army.ogg", "sabre.ogg", "post.ogg")


def cache(root):
    root.mkdir()
    worker = Worker()
    starts = {}
    for name in SOURCES + OTHERS:
        x = pcm(name)
        chunks = []
        for start in range(0, len(x), 480000):
            left = max(0, start-96000)
            offset = (start-left)//960
            chunks.append(worker.encode(x[left:start+576000])[:,offset:offset+500])
        features = np.concatenate(chunks, axis=1)[:,:len(x)//960]
        if abs(features.shape[1]-len(x)//960)>1:
            raise ValueError(name)
        np.save(root/(name+".npy"), features, allow_pickle=False)
        if name in SOURCES:
            starts[name] = []
            for i in range(1,5):
                at = round((len(x)*i/5-60000)/4800)
                starts[name].append(at)
                q = x[at*4800:at*4800+120000]
                np.save(root/(name+str(at)+".npy"), worker.encode(q), allow_pickle=False)
    save_new_report(root/"index.json", dict(starts=starts, stats=worker.stats,
        sources={n:fingerprint(Path(n)) for n in SOURCES+OTHERS},
        files={p.name:fingerprint(p) for p in root.iterdir()}))


if __name__=="__main__":
    cache(Path(sys.argv[1]))
