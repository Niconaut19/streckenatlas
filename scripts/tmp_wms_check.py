import urllib.request, re
UA={"User-Agent":"Mozilla/5.0 streckenatlas-check"}
for land,url in [("SN","https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest"),("NI","https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms"),
  ("HH1","https://geodienste.hamburg.de/HH_WMS_DOP"),("HH2","https://geodienste.hamburg.de/wms_dop"),("HH3","https://geodienste.hamburg.de/HH_WMS_DOP_hochaufloesend"),("HH4","https://geodienste.hamburg.de/HH_WMS_Geobasiskarten_DOP")]:
  for v in ("1.1.1","1.3.0"):
    try:
      b=urllib.request.urlopen(urllib.request.Request(url+"?service=WMS&request=GetCapabilities&version="+v,headers=UA),timeout=40).read().decode("utf-8","ignore")
      print("###",land,v,"3857" in b, re.findall(r"<Name>([^<]+)</Name>",b)[:15]); break
    except Exception as e: print("###",land,v,"FEHLER",e)
