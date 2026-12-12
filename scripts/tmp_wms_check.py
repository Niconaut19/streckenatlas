import urllib.request, re, math, io
from PIL import Image, ImageStat
UA={"User-Agent":"Mozilla/5.0 streckenatlas-check"}
R=20037508.342789244
def bbox(lng,lat,z=16):
    n=2**z; x=int((lng+180)/360*n); r=math.radians(lat); y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n); w=2*R/n; mx=-R+x*w; my=R-y*w
    return f"{mx},{my-w},{mx+w},{my}"
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40); return r.geturl(), r.headers.get("content-type",""), r.read()
for land,url in [("SN","https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest"),("NI","https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms"),("HH","https://geodienste.hamburg.de/HH_WMS_DOP")]:
  for q in ("SERVICE=WMS&REQUEST=GetCapabilities","SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0"):
    try:
      fu,ct,b=get(url+"?"+q); t=b.decode("utf-8","ignore")
      print("###",land,fu,ct,len(b),"3857" in t, re.findall(r"<(?:wms:)?Name>([^<]+)</(?:wms:)?Name>",t)[:15]); print("   ",t[:300].replace("\n"," "))
    except Exception as e: print("###",land,"FEHLER",e)
for land,url,layers,lng,lat in [("SN","https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest",["sn_dop_020","dop_rgb","sn_dop_rgb"],13.74,51.05),
  ("NI","https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms",["ni_dop20","WMS_NI_DOP","ni_dop"],9.74,52.37),
  ("HH","https://geodienste.hamburg.de/wms_dop",["DOP","dop"],9.99,53.55)]:
  for l in layers:
    try:
      fu,ct,b=get(url+f"?service=WMS&request=GetMap&version=1.1.1&layers={l}&styles=&format=image/jpeg&srs=EPSG:3857&bbox={bbox(lng,lat)}&width=512&height=512")
      if "image" in ct: st=ImageStat.Stat(Image.open(io.BytesIO(b)).convert("RGB")); print("   GETMAP",land,l,ct,len(b)//1024,"KB sd",round(sum(st.stddev)/3))
      else: print("   GETMAP",land,l,ct,b[:150])
    except Exception as e: print("   GETMAP",land,l,"FEHLER",e)
