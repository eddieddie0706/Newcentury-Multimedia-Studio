"""Run with Python 3 and Pillow. Download original bytes to a local ignored folder."""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
import json, re, time, hashlib, sys
from PIL import Image
root=Path(__file__).resolve().parent
items=json.loads(re.search(r'<script id="items" type="application/json">(.*?)</script>',(root/'gallery.html').read_text(encoding='utf8')).group(1))
out=root/'downloads'
out.mkdir(exist_ok=True)
seen=set()
log=[]
for i,x in enumerate(items,1):
    public=x['rights']=='公有领域'
    if '--public-only' in sys.argv and not public: continue
    dest=out/('public-domain' if public else 'review-only')/x['k']
    dest.mkdir(exist_ok=True,parents=True)
    target=dest/(str(i).zfill(2)+'-'+x['name']+'.gif')
    try:
        if target.exists(): data=target.read_bytes()
        else:
            time.sleep(1)
            with urlopen(Request(x['gif'],headers={'User-Agent':'ClassroomGIFCatalog/1.0 (educational asset review)'}),timeout=15) as r:
                data=r.read(5000001)
        if len(data)>5000000: raise ValueError('超过大小上限')
        with Image.open(BytesIO(data)) as im:
            if im.format!='GIF' or not 2<=im.n_frames<=500 or im.width*im.height>2000000: raise ValueError('非多帧 GIF 或尺寸超限')
            frames=set()
            for n in range(im.n_frames):
                im.seek(n)
                frames.add(hashlib.sha256(im.convert('RGBA').tobytes()).digest())
            if len(frames)<2: raise ValueError('画面没有变化')
            x.update(frame_count=im.n_frames,size=im.size)
        sha=hashlib.sha256(data).hexdigest()
        if sha in seen: raise ValueError('重复文件')
        if not target.exists():
            with target.open('xb') as f: f.write(data)
        seen.add(sha)
        x.update(status='verified',path=target.relative_to(out).as_posix(),sha256=sha)
    except Exception as e: x.update(status='failed',reason=str(e))
    print(i,x['name'],x['status'],x.get('reason',''))
    log.append(x)
(out/'index.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf8')
print(len(seen),'/',len(log))
if len(seen)!=len(log):sys.exit(1)
