"""Synthetic metrology checks. No synthetic material is saved."""
import numpy as np
from r4_timeline import RATE, summarize


def tone(hz,seconds):
    t = np.arange(round(seconds*RATE))/RATE
    return .2*np.sin(2*np.pi*hz*t)


def check():
    silence = np.zeros(RATE)
    assert not summarize(silence)["events"]
    for hz in (100,220,440,880):
        events = summarize(tone(hz,1))["events"]
        assert len(events)==1 and abs(events[0]["median_hz"]-hz)<1
    for a,b in ((220,330),(440,330)):
        x = np.r_[tone(a,.8),tone(b,.8),silence[:6400],tone(a,1.2)]
        for gain in (1,.1):
            events = summarize(x*gain)["events"]
            change, = [e for e in events if e["kind"]=="pitch_change"]
            gap, = [e for e in events if e["kind"]=="quiet_gap"]
            runs = [e for e in events if e["kind"]=="periodic_run"]
            assert abs(change["start_s"]-.8)<.08
            assert abs(change["semitones"]-12*np.log2(b/a))<.2
            assert abs(gap["start_s"]-1.6)<.04 and abs(gap["end_s"]-2)<.04
            assert len(runs)==2 and abs(runs[1]["change_ms"]+400)<100
    print("Signal checks passed")


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    check()
