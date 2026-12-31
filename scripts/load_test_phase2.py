import concurrent.futures, json, statistics, time, urllib.request, sys
sys.path.insert(0,"src")
from phase2_auth import create_token
import os
os.environ.setdefault("PHASE2_AUTH_SECRET","local-dev-only-change-me")
token=create_token("load-employee","employee")
queries=["How many days can employees work remotely?","What is the refund window?","Who approves travel above 500 dollars?","What is severity 2 response time?"]
def one(i):
    body=json.dumps({"query":queries[i%len(queries)],"limit":5}).encode()
    req=urllib.request.Request("http://127.0.0.1:8000/evidence",data=body,headers={"Content-Type":"application/json","Authorization":f"Bearer {token}"})
    start=time.perf_counter()
    try:
        with urllib.request.urlopen(req,timeout=10) as r: status=r.status; r.read()
    except Exception as e: status=str(e)
    return status,(time.perf_counter()-start)*1000
start=time.perf_counter()
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex: results=list(ex.map(one,range(50)))
elapsed=time.perf_counter()-start; lat=sorted(x[1] for x in results); ok=sum(x[0]==200 for x in results)
report={"requests":50,"concurrency":5,"ok":ok,"errors":50-ok,"seconds":round(elapsed,2),"rps":round(50/elapsed,2),"p50_ms":round(statistics.median(lat),1),"p95_ms":round(lat[int(.95*len(lat))-1],1),"max_ms":round(lat[-1],1)}
from collections import Counter
print(Counter(str(x[0]) for x in results))
print(report)
open("eval/phase2/load_test_results.json","w").write(json.dumps(report,indent=2)+"\n")
assert ok==50
