"""Make one portable local tour from the published web files."""
from pathlib import Path
from base64 import b64encode
import json
import re
base=Path(__file__).resolve().parent.parent
def read(path):return (base/path).read_text(encoding='utf8')
def b64(path):return b64encode((base/path).read_bytes()).decode('ascii')
html=read('index.html')
html=re.sub(r'<link rel="stylesheet" href="\./web/style\.css(?:\?[^"]*)?">',lambda _: '<style>'+read('web/style.css')+'</style>',html)
html=html.replace('./web/sign.svg','data:image/svg+xml;base64,'+b64('web/sign.svg'))
code=read('web/tour.js')
clips={p.name:'data:audio/mpeg;base64,'+b64(p) for p in sorted((base/'web'/'voices').glob('*.mp3'))}
if not clips:raise RuntimeError('Missing character audio')
html=html.replace('<script type="module"', '<script id="voiceData" type="application/json">'+json.dumps(clips)+'</script>\n<script type="module"')
for path,mime in [('web/tour.json','application/json'),('web/house.glb.gz','application/octet-stream')]:
    if './'+path not in code:raise RuntimeError('Rebuild the bundle before packing')
    code=re.sub(re.escape('./'+path)+r'(?:\?v=\d+)?',lambda _: 'data:'+mime+';base64,'+b64(path),code)
script=r'<script type="module" src="\./web/tour\.js(?:\?[^"]*)?"></script>'
html,count=re.subn(script,lambda _: '<script type="module">'+code.replace('</script',r'<\/script')+'</script>',html)
if count!=1:raise RuntimeError('Expected exactly one tour script')
html+='\n<!--\n'+read('web/THREE-LICENSE.txt')+'\n-->'
out=base/'output'/'GriffinHouse.html'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(html,encoding='utf8')
print(out.name,out.stat().st_size)
