"""Offline time-local measurements for a single exposed singing voice."""
import argparse
import subprocess
from pathlib import Path

import numpy as np

from impact_trial import DEMUXERS, fingerprint, save_new_report

RATE = 16000
HOP = 160
WINDOW = 800


def samples(path):
    source = path.resolve(strict=True)
    formats = {**DEMUXERS, ".wav": "wav", ".oga": "ogg"}
    if not source.is_file() or source.suffix.lower() not in formats:
        raise ValueError("Select a supported local audio file")
    command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
               "-f", formats[source.suffix.lower()], "-i", str(source), "-map", "0:a:0",
               "-ac", "1", "-ar", str(RATE), "-f", "f32le", "pipe:1"]
    return np.frombuffer(subprocess.check_output(command), "<f4")


def pitch(frame):
    """Normalized autocorrelation with overlap-specific energy normalization."""
    x = frame.astype(float) - frame.mean()
    power = np.r_[0., np.cumsum(x*x)]
    lags = np.arange(12, 203)
    corr = np.correlate(x, x, "full")[WINDOW-1:][lags]
    score = 2*corr / np.maximum(power[-lags-1]+power[-1]-power[lags], 1e-12)
    peaks = np.flatnonzero((score[1:-1]>score[:-2]) & (score[1:-1]>=score[2:]))+1
    if not len(peaks):
        return None
    strong = peaks[score[peaks]>=max(.70, .92*score[peaks].max())]
    if not len(strong):
        return None
    i = strong[0]
    a,b,c = score[i-1:i+2]
    lag = lags[i]+.5*(a-c)/(a-2*b+c)
    hz = RATE/lag
    return hz if 80<=hz<=1200 else None


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return edges.reshape(-1, 2)


def summarize(x, mode="solo"):
    if len(x)<RATE or not np.isfinite(x).all():
        raise ValueError("Expected at least one second of finite samples")
    frames = np.lib.stride_tricks.sliding_window_view(x, WINDOW)[::HOP]
    level = 10*np.log10(np.maximum(np.einsum("ij,ij->i",frames,frames)/WINDOW,1e-12))
    gate = round(max(-65.,float(np.percentile(level,90))-30), 2)
    times = (np.arange(len(level))*HOP+WINDOW/2)/RATE
    quiet = level<gate
    hz = np.full(len(level),np.nan)
    for i in np.flatnonzero(~quiet):
        value = pitch(frames[i])
        if value is not None:
            hz[i] = value
    events = []
    for a,b in runs(quiet):
        if a and b<len(level) and b-a>=15:
            events.append(dict(kind="quiet_gap",start_s=round(float(times[a]),3),
                               end_s=round(float(times[b]),3),duration_ms=int(b-a)*10))
    # Suppress isolated pitch spikes. Compare two adjacent 120 ms windows.
    candidates = []
    for i in range(12,len(hz)-12):
        left,right = hz[i-12:i],hz[i:i+12]
        if min(np.isfinite(left).sum(),np.isfinite(right).sum())<10 or quiet[i-2:i+2].any():
            continue
        before,after = np.nanmedian(left),np.nanmedian(right)
        delta = 12*np.log2(after/before)
        if abs(delta)>=2:
            candidates.append((abs(delta),i,before,after,delta))
    blocked = np.zeros(len(hz),bool)
    for _,i,before,after,delta in sorted(candidates,reverse=True):
        if blocked[i]:
            continue
        blocked[max(0,i-19):i+20] = True
        events.append(dict(kind="pitch_change",start_s=round(float(times[i]),3),
                           from_hz=round(float(before),1),to_hz=round(float(after),1),
                           semitones=round(float(delta),2),octave_risk=bool(abs(delta)>=11)))
    events.sort(key=lambda event:event["start_s"])
    previous = None
    for event in events:
        if event["kind"]=="quiet_gap":
            previous = None
        else:
            if previous is not None:
                event["since_previous_change_ms"] = round(1000*(event["start_s"]-previous))
            previous = event["start_s"]
    # Sustained periodic regions. Unpitched consonants can split them.
    voiced = np.isfinite(hz)
    for a,b in runs(~voiced):
        if a and b<len(hz) and b-a<8:
            voiced[a:b] = True
    previous_ms = None
    for a,b in runs(voiced):
        if b-a<12:
            continue
        duration = int(b-a)*10
        events.append(dict(kind="periodic_run",start_s=round(float(times[a]),3),
                           end_s=round(float(times[b-1]+.01),3),duration_ms=duration,
                           change_ms=None if previous_ms is None else duration-previous_ms,
                           median_hz=round(float(np.nanmedian(hz[a:b])),1)))
        previous_ms = duration
    events.sort(key=lambda event:event["start_s"])
    return dict(schema="moodify.delivery.v1",source_mode=mode,duration_s=round(len(x)/RATE,4),
                scope="Periodic sound and whole-signal gaps. Verify vocal attribution, words and intent by ear.",
                settings=dict(hop_ms=10,window_ms=50,quiet_dbfs=gate,min_gap_ms=150,
                              pitch_context_ms=120,min_shift_st=2,min_spacing_ms=200),
                pitch_coverage=round(float(np.isfinite(hz).mean()),4),events=events)


def crosscheck(data,x):
    import parselmouth
    track = parselmouth.Sound(x.astype(float),RATE).to_pitch_ac(
        time_step=.01,pitch_floor=80,pitch_ceiling=1200)
    times = track.xs()
    freq = track.selected_array["frequency"]
    data["crosscheck"] = dict(engine="praat-parselmouth",version=parselmouth.__version__,
                              tolerance_cents=100,min_frames_per_side=8)
    for event in data["events"]:
        if event["kind"]!="pitch_change":
            continue
        t = event["start_s"]
        errors = []
        for offset,key in ((-.12,"from_hz"),(0,"to_hz")):
            values = freq[(times>=t+offset)&(times<t+offset+.12)&(freq>0)]
            if len(values)>=8:
                errors.append(abs(1200*np.log2(np.median(values)/event[key])))
        event["tracker_check"] = "insufficient"
        if len(errors)==2:
            event["max_difference_cents"] = round(float(max(errors)),1)
            event["tracker_check"] = "agree" if max(errors)<=100 else "disagree"


def display(data):
    for event in data["events"]:
        t = event["start_s"]
        if event["kind"]=="pitch_change":
            detail = f"{event['from_hz']} to {event['to_hz']} Hz ({event['semitones']:+.2f} st)"
            if "tracker_check" in event:
                detail += "  "+event["tracker_check"]
            if event["octave_risk"]:
                detail += "  check octave"
        else:
            detail = f"until {event['end_s']:.3f}s, {event['duration_ms']} ms"
            if event.get("change_ms") is not None:
                detail += f" ({event['change_ms']:+d} ms vs previous run)"
        print(f"{t:8.3f}s  {event['kind']:14} {detail}")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--mode",choices=["solo","mix","estimated"],required=True)
    parser.add_argument("--praat",action="store_true",help="Check pitch events with Praat")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a fresh report path")
    x = samples(args.audio)
    data = summarize(x,args.mode)
    if args.praat:
        crosscheck(data,x)
    data["source_sha256"] = fingerprint(args.audio)
    save_new_report(args.output,data)
    display(data)
