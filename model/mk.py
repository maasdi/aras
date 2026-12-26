import json,os,glob
copy=lambda a,b:open(b,'wb').write(open(a,'rb').read());copy('../da/site/home.glb','home.glb');open('scene.json','w').write(open('../da/site/scene.json').read())
for m in 'DL':
    for k in('loose','empty','fixed'):copy(f'../da/site/lm_{k}_{m}.webp',f'lm_{k}_{m}.webp')
for d in 'c':
    os.makedirs(d,exist_ok=True);src=f'../d{d}/site/'
    copy(src+'home.glb',d+'/home.glb');open(d+'/scene.json','w').write(open(src+'scene.json').read())
    for f in glob.glob(src+'*.webp'):open(d+'/'+os.path.basename(f),'wb').write(open(f,'rb').read())
os.makedirs('wet',exist_ok=True);src='../wet/site/';copy(src+'home.glb','wet/home.glb');open('wet/scene.json','w').write(open('../wet/scene.json').read())
for f in glob.glob(src+'lm_*.webp'):open('wet/'+os.path.basename(f),'wb').write(open(f,'rb').read())
L=['home.glb','scene.json','facade.json','tex/mean.json']+sorted(glob.glob('lm_*.webp'))+sorted(glob.glob('pano_*.webp'))+sorted(glob.glob('tex/*.webp'))+sorted(glob.glob('c/*'))+sorted(glob.glob('wet/*'))
import hashlib,re
stamp=lambda n:hashlib.sha256(open(n,'rb').read()).hexdigest()[:8]
json.dump([dict(name=n,size=os.path.getsize(n),v=stamp(n),**({'lazy':True} if 'empty' in n or n[1]=='/' else {})) for n in L],open('files.json','w'),separators=(',',':'));print({k:sum(os.path.getsize(n) for n in L if (n[:2]==k+'/' if k!='a' else n[1]!='/'))/1e6 for k in 'ac'})

v=hashlib.sha256(''.join(stamp(n) for n in('app.js','style.css','files.json')).encode()).hexdigest()[:8]
h=open('index.html').read();h=re.sub(r'(app\.js|style\.css)\?v=\w+',lambda q:q[1]+'?v='+v,h);open('index.html','w').write(h);print('version',v)
