"""Regenerate the animation page: gen.py -> out/anim.json -> inject into template.html with the base image -> out/miamisburg_site_flow.html"""
import json, base64, subprocess, sys, cv2
subprocess.run([sys.executable,'gen.py'],check=True)
r=subprocess.run([sys.executable,'audit.py']); 
if r.returncode: print('AUDIT FAILED - fix before publishing'); 
im=cv2.imread('base/MHS_campus_ortho_clean.jpg'); h,w=im.shape[:2]; sc=2400/w
small=cv2.resize(im,(2400,int(h*sc)),interpolation=cv2.INTER_AREA)
ok,buf=cv2.imencode('.jpg',small,[cv2.IMWRITE_JPEG_QUALITY,74]); b64=base64.b64encode(buf.tobytes()).decode()
o=json.load(open('base/ortho.json')); cfg={'S':o['S']*sc,'X0':o['X0'],'Y0':o['Y0'],'W':small.shape[1],'H':small.shape[0]}
tpl=open('template.html').read()
html=tpl.replace('__CFG__',json.dumps(cfg)).replace('__DATA__',json.dumps(json.load(open('out/anim.json')))).replace('__IMG__',b64)
open('out/miamisburg_site_flow.html','w').write(html); print('wrote out/miamisburg_site_flow.html',round(len(html)/1e6,2),'MB')
