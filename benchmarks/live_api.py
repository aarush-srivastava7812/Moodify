import httpx,time,sys
from pathlib import Path
from moodify.schema import Report
with httpx.Client(base_url="http://127.0.0.1:8011",trust_env=False) as c:
    def submit(data):
        job=c.post("/v1/jobs",content=data,headers={"Content-Type":"application/octet-stream"}).raise_for_status().json()
        for _ in range(600):
            state=c.get("/v1/jobs/"+job["job"]).raise_for_status().json()
            if state["status"] in ("complete","failed"):
                return state
            time.sleep(.25)
        raise TimeoutError()
    assert submit(b"damaged")["status"]=="failed"
    data=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else c.get("/sample").raise_for_status().content
    done=submit(data)
    report=Report.model_validate(c.get(done["export"]).raise_for_status().json())
    assert submit(data)["cached"]
    for name in report.stems:
        assert c.get(done["export"].replace("analysis.json",name),headers={"Range":"bytes=0-3"}).content==b"RIFF"
    print("Recovered, validated schema, replayed cache and checked",len(report.stems),"stem ranges")

