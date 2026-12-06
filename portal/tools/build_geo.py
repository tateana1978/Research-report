"""GIS-Data の KML から、地物名と代表点（Point座標 / Polygon頂点の平均）を抽出して data/geo.js を生成する。
使い方: python3 tools/build_geo.py <GIS-Dataフォルダ>"""
import sys, re, json, os
import xml.etree.ElementTree as ET
NS={'k':'http://www.opengis.net/kml/2.2'}
src=sys.argv[1]
targets=['鳥越','早苗田','倉瀬戸','大谷','駄ヶ原','霧ヶ滝','西油山','太平寺','柏原']
out={}
for t in targets:
    root=ET.parse(os.path.join(src,f'{t}古墳群.kml')).getroot()
    feats=[]
    for pm in root.iter('{http://www.opengis.net/kml/2.2}Placemark'):
        name=(pm.findtext('k:name',default='',namespaces=NS) or '').strip()
        coords=[]
        for c in pm.iter('{http://www.opengis.net/kml/2.2}coordinates'):
            for tok in c.text.split():
                p=tok.split(',')
                if len(p)>=2: coords.append((float(p[0]),float(p[1])))
        if not coords: continue
        kind='point' if pm.find('.//k:Point',NS) is not None else 'polygon' if pm.find('.//k:Polygon',NS) is not None else 'other'
        lon=sum(c[0] for c in coords)/len(coords); lat=sum(c[1] for c in coords)/len(coords)
        feats.append({'n':name,'k':kind,'lon':round(lon,6),'lat':round(lat,6),'tomb':bool(re.search(r'[0-9０-９]+号',name))})
    out[t]=feats
    print(t,len(feats),'features,',sum(f['tomb'] for f in feats),'tomb-named')
open(os.path.join(os.path.dirname(__file__),'..','data','geo.js'),'w').write('// 自動生成: tools/build_geo.py（出典 GIS-Data KML）\nwindow.GEO='+json.dumps(out,ensure_ascii=False)+';\n')
