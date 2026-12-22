"""Check full prepared library through the running local API and on-disk WAV headers."""
from pathlib import Path
import httpx
import os
import soundfile as sf

with httpx.Client(base_url="http://127.0.0.1:8011",trust_env=False) as client:
    cache=Path(os.getenv("MOODIFY_CACHE","E:/Moodify-Data/analysis"))
    data=client.get("/v1/tracks",params={"offline":True,"limit":100}).raise_for_status().json()
    for song in data["items"]:
        report=client.get(song["studio"]).raise_for_status().json()
        quick=client.get(song["quick"]).raise_for_status().json()
        assert quick["sha256"]==report["sha256"] and not quick["stems"]
        for filename in report["stems"]:
            info=sf.info(cache/report["id"]/filename)
            assert info.frames==round(report["duration_s"]*report["sample_rate_hz"])
            assert info.channels==report["channels"] and info.samplerate==report["sample_rate_hz"]
        for url in [song["audio"],*song["mixes"].values()]:
            response=client.get(url,headers={"Range":"bytes=12345-12544"})
            assert response.status_code==206 and len(response.content)==200
        print(song["title"],round(report["duration_s"],2),len(report["stems"]),song["tempo"]["relation"])
    print("Sample bytes",len(client.get("/sample").raise_for_status().content))
