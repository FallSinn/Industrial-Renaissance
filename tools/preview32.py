from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from collections import defaultdict
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
out=root/'release/industry'
out.mkdir(parents=True,exist_ok=True)
A={};g=defaultdict(list)
with ZipFile(out/'GTIR-GT32.zip','w',ZIP_DEFLATED) as z:
 z.writestr('pack.mcmeta','{"pack":{"pack_format":1,"description":"GTIR | Industrial 32"}}')
 for parent in (root/'src/main/resources',root/'logistics'):
  for p in sorted((parent/'assets/gtir').rglob('*.png')):
   k=('workshop/' if p.parent.name=='workshop' else '')+p.stem;pic=Image.open(p).convert('RGBA')
   assert pic.size==(32,32)
   assert set(pic.getchannel('A').tobytes())==({255} if k.startswith(('frame_','core_','lining_','fluid_')) else {0,255}),k
   g[pic.tobytes()].append(k);A[k]=pic
   z.write(p,p.relative_to(parent))
print(len(A),len(g),[v for v in g.values() if len(v)>1])
bg='#242332'
sheet=Image.new('RGB',(960,1100),bg)
import json
layouts=json.loads((root/'content/layout.json').read_text('utf8'))
for j in range(109):
 X=48+j%10*96;Y=4+j//10*100
 base=A['frame_'+str(layouts[j]['group'])]
 front=Image.alpha_composite(base,A[('active_' if (j+j//10)%2 else 'panel_')+str(j+1)])
 for face,src,k in [(0,base,1.04),(1,base,.59),(2,front,.82)]:
  for v in range(32):
   for u in range(32):
    def pt(a,b):
     if face==0:return X+1.25*(a-b),Y+.625*(a+b)
     return X+(1.25*a if face==1 else 1.25*a-40),Y+(40-.625*a if face==1 else 20+.625*a)+1.42*b
    ImageDraw.Draw(sheet).polygon([pt(u,v),pt(u+1,v),pt(u+1,v+1),pt(u,v+1)],tuple(min(255,round(c*k))for c in src.getpixel((u,v))[:3]))
sheet.save(out/'cubes.png')
allpics=Image.new('RGB',(24*68,28*68),bg)
for j,p in enumerate(A.values()):
 q=p.resize((64,64),0);allpics.paste(q,(2+j%24*68,2+j//24*68),q)
allpics.save(out/'atlas.png')
examples=Image.new('RGB',(1340,536),bg)
for j,k in enumerate(['panel_21','active_21','active_32','panel_52','active_93','core_18','pump','drive_38','silicon_rod','fluid_cold_loop']):
 pic=A[k]
 if j<5:pic=Image.alpha_composite(A['frame_'+str((int(k.split('_')[1])-1)//5)],pic)
 pic=pic.resize((256,256),0);examples.paste(pic,(6+j%5*268,6+j//5*268),pic)
examples.save(out/'detail.png')
assert len(A)==len(g)==672
