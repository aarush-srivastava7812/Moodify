"""Source-frame and cache fault injection, using temporary PCM only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import wave
import numpy as np
import return_audit as audit


def check(root,rate):
    source=root/"control.wav"
    cache=root/str(rate)
    step=rate//5
    x=np.zeros((step*66+11,2),dtype="<i2")
    def write():
        with wave.open(str(source),"wb") as f:
            f.setparams((2,2,rate,0,"NONE","NONE"))
            f.writeframes(x.tobytes())
    write()
    with patch.object(audit.os,"replace",side_effect=InterruptedError):
        try:
            audit.extract(source,cache)
        except InterruptedError:
            pass
        else:
            raise AssertionError("Did not interrupt")
    assert not list(cache.iterdir())
    silent,_=audit.extract(source,cache)
    assert not silent[1].any()
    for i in (0,31,32,65):
        x[i*step+step//2]=[32000,-32000]
    x[-1]=[2,0]
    write()
    active,clock=audit.extract(source,cache)
    assert list(np.nonzero(active[1])[0])==[0,31,32,65]
    assert clock["unused_tail_frames"]==11
    for n in (0,1,32*step,len(x)-1,len(x)):
        assert round(n/rate*rate)==n
    with patch.object(audit,"FRAME_SECONDS",.1),patch("impact_probe.FRAME_SECONDS",.1):
        changed,_=audit.extract(source,cache)
    assert len(changed[1])==132 and len(list(cache.glob("*.npz")))==3
    x[:]=0
    x[step:2*step,0]=2
    write()
    quiet,_=audit.extract(source,cache)
    assert 0<quiet[1][1]<1e-8 and not x[:,1].any()
    source.write_bytes(b"not a wave")
    try:
        audit.extract(source,cache)
    except (wave.Error,EOFError,ValueError):
        return
    raise AssertionError("Bad input accepted")


if __name__=="__main__":
    with TemporaryDirectory() as d:
        for rate in (44100,48000):
            check(Path(d),rate)
            print(rate,"passed")
