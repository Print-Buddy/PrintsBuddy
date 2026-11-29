"""Small live external integration probe; never sends visitor data."""
import json
import urllib.parse
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ORIGIN = "https://print-buddy.github.io"
def get(url, image=False):
    req=urllib.request.Request(url,headers={"User-Agent":"PrintBuddy release check/1.0","Origin":ORIGIN,"Accept":"image/*" if image else "application/json"})
    with urllib.request.urlopen(req,timeout=12) as response:
        if image:
            return {"status":response.status,"type":response.headers.get("Content-Type"),"sample_bytes":len(response.read(64))}
        return json.load(response),response.headers.get("Access-Control-Allow-Origin")
def url(base,params):
    return base+"?"+urllib.parse.urlencode(params)
def aic():
    result,cors=get(url("https://api.artic.edu/api/v1/artworks/search",{"q":"landscape","query[term][is_public_domain]":"true","fields":"id,title,image_id,is_public_domain","limit":8}))
    a=next(x for x in result["data"] if x.get("is_public_domain") is True and x.get("image_id"))
    image=get("https://www.artic.edu/iiif/2/"+a["image_id"]+"/full/400,/0/default.jpg",True)
    assert image["type"].startswith("image/") and image["sample_bytes"]>0
    assert cors in ("*",ORIGIN),f"Browser CORS: {cors}"
    return {"record":a["id"],"title":a["title"],"cors":cors,"image":image}
def met():
    result,cors=get(url("https://collectionapi.metmuseum.org/public/collection/v1.1/search",{"q":"Van Gogh","hasImages":"true","offset":0,"limit":6}))
    assert cors in ("*",ORIGIN),f"Browser CORS: {cors}"
    for id in (result.get("objectIDs") or [])[:6]:
        a,detail_cors=get("https://collectionapi.metmuseum.org/public/collection/v1/objects/"+str(id))
        if a.get("isPublicDomain") is True and a.get("primaryImage"):
            image=get(a["primaryImage"],True)
            assert image["type"].startswith("image/") and image["sample_bytes"]>0
            assert detail_cors in ("*",ORIGIN),f"Object CORS: {detail_cors}"
            return {"record":id,"title":a["title"],"cors":cors,"image":image}
    raise RuntimeError("No eligible open-access image among bounded search results")
def run(fn):
    try:return {"status":"pass",**fn()}
    except Exception as e:return {"status":"unverified","reason":str(e)}
with ThreadPoolExecutor(max_workers=2) as pool:
    a,b=pool.map(run,[aic,met])
report={"AIC":a,"Met":b}
print(json.dumps(report,indent=2))
Path("museum-live-report.json").write_text(json.dumps(report,indent=2))
if any(v["status"]!="pass" for v in report.values()):
    raise SystemExit("One or more live museum sources could not be verified")
