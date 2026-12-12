"""Baut data/laender.json: vereinfachte Umrisse aller Bundesländer (für das Zuschneiden der amtlichen Luftbilder)."""
import json, sys, urllib.parse, urllib.request, time
sys.path.insert(0, "scripts")
from build_strecken import simplify
from build_grenze import rings
Q='[out:json][timeout:600];relation["boundary"="administrative"]["admin_level"="4"]["ISO3166-2"~"^DE-"];out geom;'
def fetch():
    body=urllib.parse.urlencode({"data":Q}).encode()
    for u in ["https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter"]:
        for _ in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(u,data=body,headers={"User-Agent":"streckenatlas-build"}),timeout=700) as r: return json.load(r)
            except Exception as e: print(e,file=sys.stderr); time.sleep(20)
    sys.exit("Overpass nicht erreichbar")
out={}
for rel in fetch()["elements"]:
    code=rel["tags"]["ISO3166-2"][3:]
    outer=[m["geometry"] for m in rel["members"] if m["type"]=="way" and m.get("role")=="outer" and m.get("geometry")]
    rs=[]
    for r in rings(outer):
        s=simplify([list(p) for p in r],40.0)
        if len(s)>=4: rs.append([[round(x,5),round(y,5)] for x,y in s])
    rs.sort(key=len,reverse=True); out[code]=rs
    print(code,[len(r) for r in rs][:6])
if len(out)<16: sys.exit(f"nur {len(out)} Länder")
out.pop("BY",None)
out={k:[[[round(x,4),round(y,4)] for x,y in r] for r in rs] for k,rs in out.items()}
json.dump(out,open("data/laender.json","w"),separators=(",",":"))
