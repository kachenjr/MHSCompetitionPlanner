"""Google Earth KML -> site feet: python3 kml2json.py <file.kml> [name]  ->  school/kml/<name or kml>.json (the campus drawing is the school's)"""
import sys, os, math, json, xml.etree.ElementTree as ET
ns={'k':'http://www.opengis.net/kml/2.2'}; lat0=39.6276; lon0=-84.2608
mx=111320*math.cos(math.radians(lat0))*3.28084; my=110574*3.28084
F={}
for pm in ET.parse(sys.argv[1]).iter('{%s}Placemark'%ns['k']):
    n=pm.find('k:name',ns).text; c=pm.find('.//k:coordinates',ns)
    F[n]=[((float(p.split(',')[0])-lon0)*mx,(float(p.split(',')[1])-lat0)*my) for p in c.text.split()]
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','school','kml',(sys.argv[2] if len(sys.argv)>2 else 'kml')+'.json')
json.dump(F,open(OUT,'w')); print(len(F),'features ->',os.path.relpath(OUT))
