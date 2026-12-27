import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'tools')
import mechanisms as m
out=Path('release/parts32');out.mkdir(exist_ok=True)
parts={p['key']:p for p in json.load(open('content/fabrication.json',encoding='utf8'))['parts']}
for size in (64,16):
 a=Image.new('RGB',(16*(size+6),11*(size+6)+60),'#272833');d=ImageDraw.Draw(a)
 masks=set();masks16=set()
 for name,count,y in [('mount',50,0),('drive',109,4*(size+6)+30)]:
  d.text((4,y+3),('GTIR    /    '+name.upper()+'    '+str(count)),font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',15),fill='#accad3')
  for i in range(count):
   k=name+'_'+str(i+(name=='drive'))
   im=m.draw(parts[k]);masks.add(im.getchannel('A').tobytes())
   im=im.resize((size,size),Image.Resampling.NEAREST if size>32 else Image.Resampling.BOX)
   masks16.add(im.getchannel('A').point(lambda v:255 if v>=128 else 0).tobytes())
   a.paste(im,(3+i%16*(size+6),y+26+i//16*(size+6)),im)
 print(size,len(masks),len(masks16));a.save(out/f'parts{size}.png')
assert len(masks)==len(masks16)==159
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
from shutil import copyfile
base=Path('release/expansion/gtir-0.1.0.jar')
jar=Path('build/libs')/base.name
changed={'assets/gtir/textures/items/'+k+'.png' for k,p in parts.items() if p['kind'] in ('mount','actuator')}
assert len(changed)==159
with ZipFile(jar) as cur,ZipFile(base) as old,ZipFile(out/'GTIR-Mechanisms32.zip','w',ZIP_DEFLATED) as pack:
 assert cur.testzip() is None
 assert set(cur.namelist())==set(old.namelist())
 delta={n for n in old.namelist() if cur.read(n)!=old.read(n)}
 assert delta==changed,sorted(delta^changed)[:10]
 pack.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':1,'description':'GTIR | Mechanical Parts | 159 icons'}}))
 for n in sorted(changed):
  b=cur.read(n)
  im=Image.open(BytesIO(b))
  assert im.mode=='RGBA' and im.size==(32,32) and set(im.getchannel('A').tobytes())=={0,255}
  assert im.tobytes()==m.draw(parts[Path(n).stem]).tobytes()
  pack.writestr(n,b)
with ZipFile(out/'GTIR-Mechanisms32.zip')as pack:assert pack.testzip() is None
copyfile(jar,out/jar.name)
print('159 sprites, all other resources and code unchanged')
