"""Post hoc speech evidence check. A disagreement always routes to review."""
from r4_align import setup,utterance,torch,DEVICE,ta,resample,audio,align,Path,json,save_new_report
from r4_exchange import load
import numpy as np
import sys


@torch.inference_mode()
def decode(model,x):
    labels=ta.pipelines.WAV2VEC2_ASR_BASE_960H.get_labels()
    logits=model(torch.from_numpy(x).float()[None].to(DEVICE))[0]
    tokens=torch.unique_consecutive(logits[0].argmax(-1))
    return "".join(labels[i] for i in tokens.tolist() if i).replace("|"," ").strip().split()


def run():
    torch.set_num_threads(4)
    model=setup()
    flags=[]
    for row in json.loads(Path("r4digits1.json").read_text()):
        x,marks=utterance(row["speaker"])
        a,b=marks[4]
        clean=decode(model,x).count("TWO")
        x[round(a*16000):round(b*16000)]=0
        flags.append([clean,decode(model,x).count("TWO")])
    exchange={}
    for name in ("A","B","neutral"):
        x=resample(audio(f"exchange4/{name}.wav"),44100,16000)
        words=decode(model,x)
        exchange[name]=dict(negation="NOT" in words,word_count=len(words))
    # Public-domain US anthem opening. Keep only aggregate speech-decoder evidence.
    opening=decode(model,resample(audio("usa-solo.ogg",0,12),44100,16000))
    return dict(two_counts=flags,exchange=exchange,
                singing=dict(word_count=len(opening),known_words_present=sum(w in opening for w in ("SAY","CAN","YOU","SEE"))))


if __name__=="__main__":
    result=run()
    print(result)
    save_new_report(Path(sys.argv[1]),result)
