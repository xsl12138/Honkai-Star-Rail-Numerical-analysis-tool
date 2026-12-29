from pathlib import Path
import hashlib,base64,json,shutil,zipfile
def read(p):return Path(p).read_text(encoding='utf8')
def enc(p):return base64.b64encode(p.read_bytes()).decode()
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def save(name,body):Path(name).write_text(body,encoding='utf8')
out=Path('dist')
out.mkdir(exist_ok=True)
files={p.name:enc(p)for p in Path('vendor').glob('*') if p.suffix in ['.zip','.wasm','.json']}
worker='self.files='+dump(files)+';self.bridge='+dump(read('solve.py'))+';\n'+read('vendor/pyodide.asm.js')+'\n;'+read('vendor/pyodide.js')+'\n;'+read('worker.js')
core='core-'+hashlib.sha256(worker.encode()).hexdigest()[:16]+'.js'
for old in out.glob('core*.js'):old.unlink()
save('dist/'+core,worker)
page=read('ui.html').replace('/*DB*/',dump(dict(json.loads(read('catalog.json')),enemies=json.loads(read('enemies.json')),ff=json.loads(read('ff_example.json'))))).replace('/*APP*/',read('ui.js'))
save('dist/index.html',page.replace('/*WORKER*/',dump(core)).replace('/*ICONS*/','{}'))
shutil.copytree('icons','dist/icons',dirs_exist_ok=True)
icons={p.stem:'data:image/png;base64,'+enc(p)for p in Path('icons').glob('*.png')}
save(Path('dist/星轨演算室.html'),page.replace('/*WORKER*/','URL.createObjectURL(new Blob(['+dump(worker)+'],{type:"text/javascript"}))').replace('/*ICONS*/',dump(icons)))
# Source for the hosted copy. Large unmodified runtime files can be restored via npm.
with zipfile.ZipFile('dist/source.zip','w',8) as z:
    for p in sorted(Path('.').rglob('*')):
        if not p.is_file() or p.parts[0] in ['dist','.git','.openai','icons'] or '__pycache__' in p.parts:continue
        if p.parts[0]=='vendor' and not p.name.startswith('LICENSE'):continue
        if p.suffix in {'.py','.js','.html','.md','.json','.yaml'} or p.name.startswith(('LICENSE','NOTICE')):
            if not p.name.startswith('StarRailLab-V'):z.write(p)
