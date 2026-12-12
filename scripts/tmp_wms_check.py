import math, urllib.request, io, re, sys
from PIL import Image, ImageStat
R=20037508.342789244
C=[ # Land, URL, Layer-Vermutung, Testpunkt lng,lat
 ("BW","https://owsproxy.lgl-bw.de/owsproxy/wms/WMS_LGL-BW_ATKIS_DOP_20_C",None,9.18,48.78),
 ("BW2","https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ATKIS_DOP_20_C",None,9.18,48.78),
 ("HE","https://www.gds-srv.hessen.de/cgi-bin/lika-services/ogc-free-images.ows",None,8.68,50.11),
 ("TH","https://www.geoproxy.geoportal-th.de/geoproxy/services/DOP",None,11.03,50.98),
 ("SN","https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest",None,13.74,51.05),
 ("NW","https://www.wms.nrw.de/geobasis/wms_nw_dop",None,6.96,50.94),
 ("NI","https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms",None,9.74,52.37),
 ("BB","https://isk.geobasis-bb.de/mapproxy/dop20c/service/wms",None,13.06,52.40),
 ("BE","https://gdi.berlin.de/services/wms/truedop_2024",None,13.40,52.52),
 ("BE2","https://gdi.berlin.de/services/wms/dop_2024",None,13.40,52.52),
 ("RP","https://geo4.service24.rlp.de/wms/rp_dop20.fcgi",None,8.27,50.00),
 ("ST","https://www.geodatenportal.sachsen-anhalt.de/wss/service/ST_LVermGeo_DOP_WMS_OpenData/guest",None,11.63,52.13),
 ("HH","https://geodienste.hamburg.de/HH_WMS_DOP",None,9.99,53.55),
 ("MV","https://www.geodaten-mv.de/dienste/adv_dop",None,11.41,53.63),
 ("SH","https://dienste.gdi-sh.de/WMS_SH_DOP20col_OpenGBD",None,10.13,54.32),
 ("SL","https://geoportal.saarland.de/freewms/dop2023",None,7.00,49.23),
 ("HB","https://geodienste.bremen.de/wms_dop20_2023",None,8.80,53.08),
]
UA={"User-Agent":"Mozilla/5.0 streckenatlas-check"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40); return r.headers.get("content-type",""), r.read()
for land,url,_,lng,lat in C:
    try:
        ct,b=get(url+("&" if "?" in url else "?")+"service=WMS&request=GetCapabilities&version=1.1.1")
        t=b.decode("utf-8","ignore")
        names=re.findall(r"<Layer[^>]*>\s*<Name>([^<]+)</Name>\s*<Title>([^<]*)</Title>",t)
        crs="EPSG:3857" in t
        print(f"### {land} OK caps, 3857={crs}, layers={names[:12]}")
        lic=re.findall(r"<(?:AccessConstraints|Fees)>([^<]{0,160})",t); print("    lizenz:",lic[:2])
        z=16; n=2**z; x=int((lng+180)/360*n); rr=math.radians(lat); y=int((1-math.log(math.tan(rr)+1/math.cos(rr))/math.pi)/2*n)
        w=2*R/n; mx=-R+x*w; my=R-y*w
        for nm,_t in names[:6]:
            q=f"service=WMS&request=GetMap&version=1.1.1&layers={nm}&styles=&format=image/jpeg&srs=EPSG:3857&bbox={mx},{my-w},{mx+w},{my}&width=512&height=512"
            try:
                ct2,img=get(url+("&" if "?" in url else "?")+q)
                if "image" in ct2:
                    im=Image.open(io.BytesIO(img)).convert("RGB"); st=ImageStat.Stat(im)
                    print(f"    {nm}: {ct2} {len(img)//1024}KB mean={[round(v) for v in st.mean]} sd={round(sum(st.stddev)/3)}")
                else: print(f"    {nm}: {ct2} {img[:120]!r}")
            except Exception as e: print("    ",nm,"FEHLER",e)
    except Exception as e: print(f"### {land} FEHLER {e}")
