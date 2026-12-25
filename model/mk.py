import json,os,glob,base64
for d in 'bc':
    os.makedirs(d,exist_ok=True);src=f'../d{d}/site/'
    json.dump({'glb':base64.b64encode(open(src+'home.glb','rb').read()).decode()},open(d+'/home.json','w'));open(d+'/scene.json','w').write(open(src+'scene.json').read())
    for f in glob.glob(src+'lm_*.webp'):open(d+'/'+os.path.basename(f),'wb').write(open(f,'rb').read())
os.makedirs('wet',exist_ok=True);src='../wet/site/';json.dump({'glb':base64.b64encode(open(src+'home.glb','rb').read()).decode()},open('wet/home.json','w'));open('wet/scene.json','w').write(open('../wet/scene.json').read())
for f in glob.glob(src+'lm_*.webp'):open('wet/'+os.path.basename(f),'wb').write(open(f,'rb').read())
L=['home.json','scene.json','facade.json','tex/mean.json']+sorted(glob.glob('lm_*.webp'))+sorted(glob.glob('pano_*.webp'))+sorted(glob.glob('tex/*.webp'))+sorted(glob.glob('[bc]/*'))+sorted(glob.glob('wet/*'))
json.dump([dict(name=n,size=os.path.getsize(n),**({'lazy':True} if 'empty' in n or n[1]=='/' else {})) for n in L],open('files.json','w'),separators=(',',':'));print({k:sum(os.path.getsize(n) for n in L if (n[:2]==k+'/' if k!='a' else n[1]!='/'))/1e6 for k in 'abc'})
