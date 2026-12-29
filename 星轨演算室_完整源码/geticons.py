from concurrent.futures import ThreadPoolExecutor
import subprocess,pathlib,json
def fetch(i):
 p=pathlib.Path('icons/'+i+'.png')
 if p.exists()and p.read_bytes().startswith(b'\x89PNG'):return
 b=subprocess.run(['curl','--retry','2','--max-time','16','-sSL','https://raw.githubusercontent.com/Mar-7th/StarRailRes/master/icon/character/'+i+'.png'],capture_output=True).stdout
 if b.startswith(b'\x89PNG'):p.write_bytes(b)
with ThreadPoolExecutor(8) as pool:list(pool.map(fetch,[i for i,c in json.load(open('catalog.json')).get('C').items() if c.get('moves')]))
