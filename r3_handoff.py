"""Original synthetic signal diagnostic. No audio written or trained models."""
import numpy as np


def trial(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(1600)/8000
    pattern = np.tile(rng.integers(65,165,20),2)

    def tone(bins):
        phase = rng.uniform(0,2*np.pi,(40,1))
        return np.sin(2*np.pi*5*bins[:,None]*t+phase)*np.hanning(len(t))

    frame = np.arange(40)
    truth = np.stack((frame<15,(frame>=10)&(frame<30)))
    pulse = tone(np.full(40,32))*(.2+.5*(frame%2==0))[:,None]
    a = pulse + tone(np.where(truth[0],pattern,np.roll(pattern,3)))
    b = tone(np.where(truth[1],pattern,rng.integers(170,230,40)))
    b *= rng.uniform(.55,1.25)
    parts = np.stack((a,b))

    def spectrum(x):
        mag = np.abs(np.fft.rfft(x,axis=-1))
        return mag/np.maximum(np.linalg.norm(mag,axis=-1,keepdims=True),1e-12)

    reference = spectrum(tone(pattern))
    features = spectrum(parts)
    def winner(scores):
        return scores==scores.max(axis=0,keepdims=True)

    return truth, dict(energy=winner((parts**2).mean(axis=-1)),
                       highest=winner(features.argmax(axis=-1)),
                       query=(features*reference).sum(axis=-1)>.8,
                       mix=(spectrum(a+b)*reference).sum(axis=-1)>.8)


def report():
    trials = [trial(i) for i in range(24)]
    truth = np.stack([t for t,_ in trials])
    for method in trials[0][1]:
        pred = np.stack([p[method] for _,p in trials])
        if method=="mix":
            print(method,"presence hits / false",int(pred[:,:30].sum()),int(pred[:,30:].sum()))
            continue
        tp = (pred & truth).sum()
        exact = (pred==truth).all(axis=1)
        # First B detection and first A release after B enters, in frames.
        onset = [np.flatnonzero(p[1]) for p in pred]
        release = [np.flatnonzero(~p[0,10:])+10 for p in pred]
        print(method,"precision recall overlap absence B-on-time A-release-on-time",
              round(tp/pred.sum(),4),round(tp/truth.sum(),4),
              int(exact[:,10:15].sum()),int(exact[:,30:].sum()),
              sum(int(len(x)>0 and x[0]==10) for x in onset),
              sum(int(len(x)>0 and x[0]==15) for x in release))


if __name__=="__main__":
    report()
