"""Test harmonic peak salience instead of broadband pitch energy on local PD files."""
from pathlib import Path
import sys,subprocess,wave
import numpy as np
from grace_contour import scan
from impact_trial import save_new_report
from return_audit import normalize


def harmonic(name):
    audio=subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(Path(name).resolve()),
                                   "-ac","1","-ar","8000","-f","s16le","-"])
    frames=np.frombuffer(audio,dtype="<i2")
    blocks=frames[:len(frames)//1600*1600].reshape(-1,1600)
    pitch=440*2**(np.arange(-24,13)/12)
    bins=np.rint(pitch[:,None]*np.arange(1,5)*4096/8000).astype(int)
    spec=np.abs(np.fft.rfft(blocks*np.hanning(1600),4096))
    salience=spec[:,bins]@np.array([1,.65,.4,.25])
    peaks=np.maximum(0,salience-np.median(salience,axis=1,keepdims=True))
    tone=np.zeros((len(blocks),12))
    for i in range(len(pitch)):
        tone[:,i%12]=np.maximum(tone[:,i%12],peaks[:,i])
    return dict(tone=normalize(tone**2),name=name,hop=.2)


if __name__=="__main__":
    names=["strings.wav","vocal.ogg","usa-solo.ogg","syne-navy.ogg","piano.ogg"]
    save_new_report(Path(sys.argv[1]),[scan(harmonic(n)) for n in names])
