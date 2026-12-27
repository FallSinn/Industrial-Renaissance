"""Native 32px pixel art. Run via tools/assets.py. No external artwork."""
from PIL import Image, ImageDraw
from pathlib import Path
import math,colorsys,json
root=Path(__file__).resolve().parents[1]
out=root/'src/main/resources/assets/gtir/textures'
pipes=root/'logistics/assets/gtir/textures/blocks/gtir_pipe'
def start():
 global im,d
 im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
def save(k,item=False):
 dest=pipes if k.startswith('pipe/') else out/('items' if item else 'blocks')
 dest.mkdir(exist_ok=True,parents=True)
 im.save(dest/(k.split('/')[-1]+'.png'))
def rgb(s):return tuple(bytes.fromhex(s))
def shift(c,n):return tuple(min(255,max(0,x+n)) for x in c)
def tone(h,s=.62,v=.82):return tuple(round(255*x) for x in colorsys.hsv_to_rgb(h%1,s,v))
def r(x,y,u,v,c):d.rectangle((x,y,u,v),c)
def line(c,*xy):d.line(xy,c)
def disc(x,y,a,c):d.ellipse((x-a,y-a,x+a,y+a),c)
def box(x,y,u,v,c,n=30):
 r(x,y,u,v,c);line(shift(c,n),x,v,x,y,u,y);line(shift(c,-n),x,v,u,v,u,y)
def bolt(x,y,c):
 r(x,y,x+1,y+1,shift(c,-26));d.point((x,y),shift(c,20))
def roll(x,y,w,h,c):
 for j in range(w):line(shift(c,round(46*math.sin((j+.5)*3.7/w+.4))-20),x+j,y,x+j,y+h-1)
K=(4,4,6);G=(102,102,105);S=(179,178,182);W=(240,242,244)
base=list(map(rgb,'404040 6097b4 ababbb d89de7'.split()))
def shell(i):
 t=i//5 if i<20 else [1,2,1,0,1,1,3,0,2][i-20];c=shift(base[t],(0,3,-2,1,-3)[i%5])
 for y in range(32):
  for x in range(32):
   a=min(x,y,31-x,31-y)
   j=(x+y)//9
   n=[[-15,-10,-3],[-15,-7,-4],[ -9,-8,1],[-21,-16,-3]][t][a] if a<3 else 0
   n+=([2,1,0,0,-1,-1,-2,-2],[9,7,4,3,1,0,-3,-5],[1,0,0,0,0,0,0,-1],[3,2,1,0,0,0,-1,-2])[t][j]
   d.point((x,y),shift(c,n))
 for a in (1,-1):
  for b in (1,-1):
   def edge(n,*xy):line(shift(c,n),*[z if (a,b)[j%2]==1 else 31-z for j,z in enumerate(xy)])
   v=4+i%5
   if t==0:
    edge(-12,1,3,3,1)
    if i%5:edge(-7,3,v,3,3,v,3)
   elif t==1:
    edge(12*a,5,10,5,5,10,5);edge(7*a,6,v+2,6,6,v+2,6)
    edge(-9,7,v+2,7,7,v+2,7)
   else:
    edge(21*b,3,15,3,3,15,3);edge(12*b,4,15,4,4,15,4)
    if t==2:
     for y in range(6,15,3+i%3):
      edge(-19,4,y,v+1,y,v+1,y-1);edge(12,4,y-1,v,y-1)
    else:
     edge(-26,4,v,7,v,10,v+3,15,v+3);edge(13,4,v-1,7,v-1,10,v+2)
     edge(-16,5,v+3,7,v+3)
 if i>=20:
  for x in (6,23):
   for y in range(8,24,3+i%4):box(x,y,x+2,y+1,shift(c,-12),12)
  if i==20:
   for y in (12,18):box(4,y,27,y+2,shift(c,-13),14)
  if i==25:
   for y in (8,22):line(shift(c,16),10,y,21,y)
 return c
def cases(i):
 start();c=shell(i);save('frame_'+str(i))
 for kind in ['lining','core']:
  start();shell(i);metal=shift(c,-24);accent=tone([.55,.08,.33,.05,.01,.1,.07,.46,.09,.53,.54,.12,.43,.06,.38,.04,.78,.31,.65,.08][i%20],.52,.65)
  if kind=='lining':
   if i in (3,4,13,15):
    for y in range(4,28,6):
     for x in range(4-6*((y-4)//6%2),28,12):
      box(max(4,x),y,min(27,x+11),y+5,shift(accent,(x+y)%9-5),19)
   else:
    box(4,4,27,27,metal,-18)
    for y in range(6,26,4+i%3):
     box(6,y,25,y+2,shift(c,-10),16);line(accent,7,y+2,24,y+2)
    if i%2:im.paste(im.transpose(Image.Transpose.ROTATE_90))
  else:
   box(5,4,26,27,G,-32);r(6,5,25,26,K)
   if i in (2,8,9,14,18):
    for x in [9,17]:
     roll(x,7,6,18,accent)
     for y in (8,21):box(x-1,y,x+6,y+2,G)
    box(6,14,25,17,S)
   elif i%2:
    for y in range(7,25,4):box(7,y,24,y+2,accent)
    for x in [9,21]:roll(x,6,2,20,S)
   else:
    for a,b in [(10,G),(9,K),(8,accent),(6,shift(accent,-35)),(5,K),(3,G)]:disc(16,16,a,b)
    for j in range(4):bolt(15+int(7*math.cos(j*1.57)),15+int(7*math.sin(j*1.57)),S)
  if kind=='core' and i in (23,25):rotor(16,16,9,accent,5 if i==23 else 7,0)
  save(kind+'_'+str(i))
# Each row maps five named machines in catalog order to industrial fittings.
faces="""tank gauge fan filter tank
manifold fire tank fire saw
drill rolls sieve rolls wash
sieve wash pan screw fire
fire rolls cell mix rack
drill wash fire tower filter
tower fan manifold bed cell
cell gauge mix tank press
screw pan rolls wire screw
pan sieve magnet tank fan
drill pump tower bed gauge
filter tower bed fire tank
mix cell tower fire fan
coil bed fire pan fire
press screw board board wash
tower drill screw fire bed
mix cell gauge pump filter
coil wash tank cell pan
coil crystal board press fire
press coil tank manifold rack
board cell coil fan tower filter rotor wash manifold""".split()
def rotor(x,y,a,c,n,on):
 disc(x,y,a,G);disc(x,y,a-1,K)
 for j in range(n):
  angle=(j+.45*on)*math.tau/n
  def pt(rad,delta):return round(x+rad*math.cos(angle+delta)),round(y+rad*math.sin(angle+delta))
  p=[pt(1,0),pt(a-2,0),pt(a-2,2.6/n),pt(3,4/n)]
  d.polygon(p,c);d.line(p[:2],shift(c,45))
 disc(x,y,2,G);disc(x,y,1,S)
def face(i,on):
 start();f=faces[i-1];t=(i-1)//25
 c=tone((i*0.381966)%1,.68,.94 if on else .53)
 lit=(65,255,85) if on else (180,28,22)
 cold=rgb('36cbff') if on else rgb('427591')
 hot=rgb('ff8a09') if on else rgb('662f17')
 # Status lamp and switch are flush with the surrounding tier metal.
 x=3 if i%2 else 25
 box(x,3,x+3,9,G,18);r(x+1,4,x+2,6,lit);d.point((x+1,4),shift(lit,48));line(S,x+1,8,x+2,8)
 if f in ('fire','pan'):
  box(4,19,27,26,G,-28);r(5,20,26,25,K)
  for x in range(7,26,4):roll(x,20,2,6,G)
  box(5,11,26,17,G,-25);r(6,12,25,16,K)
  if f=='fire':
   box(9,6,22,14,G,-26);r(10,7,21,15,K);r(6,13,25,16,K)
   for x in range(8,24):
    h=(2+(x*i+x*x//3)%4+int(3*math.sin((x-8)*.39))) if on else 1
    line(hot,x,16,x,16-h)
    if on and h>2:line((255,214,37),x,16,x,18-h)
  else:
   for y in (13,14,15):line(shift(hot,(y-14)*38),8,y,23,y)
   roll(14,5,5,7,S);r(15,11,17,13,hot)
 elif f in ('fan','saw','magnet','rotor'):
  rotor(16,16,11,c if f!='saw' else S,4+i%5,on)
  if f=='magnet':line((225,30,20),8,11,8,22,22,22,22,11)
  if f=='saw':box(4,19,27,23,(122,74,40))
 elif f in ('tank','cell','tower','wash','crystal'):
  count={'tank':1,'cell':2,'tower':3,'wash':1,'crystal':1}[f]
  w=18//count
  for j in range(count):
   a=7+j*w;b=a+w-1
   box(a,6,b,25,G,-33);r(a+1,7,b-1,24,K)
   h=10+(j*4+i)%7 if on else 20+j
   if f=='crystal':
    roll(14,7,4,6,G);d.polygon([(16,11),(21,16),(16,23),(11,16)],c);line(W,12,16,16,12)
   else:
    roll(a+1,h,w-2,25-h,cold if f=='wash' else c);line(shift(c,60),a+1,h,b-1,h)
    line(S,a+2,8,a+2,11)
    if count==1:
     for y in range(9,24,3):line(G,b-3,y,b-1,y)
     if on:
      for x,y in ((12,21),(16,19),(13,17)):disc(x,y,1,W)
  if f=='wash':box(6,13,25,16,S)
 elif f in ('gauge','pump'):
  disc(16,15,10,G);disc(16,15,9,K);disc(16,15,8,(211,210,195))
  for j in range(9):
   a=math.pi*(1+j/8);disc(round(16+7*math.cos(a)),round(15+7*math.sin(a)),1,K if j<7 else (200,32,24))
  line((190,25,10),16,16,20 if on else 11,10+i%5);disc(16,16,1,K)
  box(10,20,22,23,G);r(11,21,13+i%9,22,c)
  if f=='pump':roll(13,24,6,5,S)
 elif f in ('rolls','screw','wire','sieve','filter','bed','rack'):
  box(4,10,27,24,G,-26);r(5,11,26,23,K)
  if f in ('rolls','screw','wire'):
   for x in range(6,25,5):
    roll(x,11,4,13,c if f=='wire' else G)
    for y in range(12+on,23,4):line(K,x,y+1,x+3,y-int(f=='screw'))
   if f=='wire':
    for y in (14,16,18):line((224,141,64),3,y,28,y)
  else:
   for y in range(12,23,3 if f!='rack' else 5):line(c if f=='bed' else G,6,y,25,y)
   for x in range(6,26,2+i%4):line(S if f=='filter' else G,x,11,x,23)
   if on:r(5,22,26,23,c)
  box(9,6,22,8,G);r(10,7,12+i%10,7,c)
 elif f in ('board','press','drill','mix'):
  box(7,5,24,25,G,-26);r(8,6,23,24,K)
  box(9,20,22,23,c if f=='board' else G)
  h=16 if on else 11
  roll(13,6,6,h-5,S)
  if f=='press':box(9,h,22,h+3,S)
  elif f=='drill':
   for y in range(7,h,3):line(G,13,y+1,18,y)
   d.polygon([(13,h),(18,h),(16,h+4)],G)
  elif f=='mix':rotor(16,17,6,c,3+i%3,on)
  else:
   for x in (12,15,18):line((237,170,34),x,h,x,h+4)
   for x in range(10,23,3):r(x,20,x+1,21,K)
 else:
  for x in (9,19):
   roll(x,7,4,17,G);box(x-1,6,x+4,9,S);box(x-1,22,x+4,25,S)
  for y in range(11,22,4 if f=='coil' else 8):box(8,y,23,y+2,cold if i in (66,86) else c)
  if f=='manifold':disc(16,16,5,K);disc(16,16,4,c);bolt(15,15,S)
 if i>100:
  if i==101:
   for y in (24,26):box(3,y,28,y+1,G)
  elif i==107:
   for x in (5,24):roll(x,11,3,12,cold)
  else:
   for x in range(7,26,3+i%3):box(x,26,x+1,28,c)
 if f=='fire':
  if i in (7,59):
   for x in ([10,20] if i==7 else [9,14,19]):roll(x,3,3,8,G)
  if i in (9,28,79):
   for x in range(7,26,{9:7,28:5,79:3}[i]):box(x,12,x+1,17,G,15)
  if i in (20,95):
   for x in range(6,26,5):box(x,21,x+4,24,(164,78,39) if i==20 else (198,184,169),16)
  if i==21:
   line((147,201,214),10,13,15,8);line(S,14,12,17,9)
  if i==64:
   for x in range(10,22,5):disc(x,22,2,(160,128,74))
  if i==68:
   for x in (7,21):roll(x,7,4,9,(165,70,29))
  if i==70:roll(14,3,4,11,S)
 if f=='pan':
  for x in range(7,25,{18:9,42:6,46:4,69:5,90:3}[i]):box(x,21,x+2,24,c)
 if f=='drill':
  if i==51:
   for x in (5,24):roll(x,10,3,15,G)
  if i==77:
   for y in (9,13,17,21):box(4,y,9,y+2,(205,135,18))
 if f=='press':
  if i==94:
   for x in range(9,22,3):line((232,162,40),x,19,x,22)
  if i==96:
   for y in (20,22):line(S,9,y,22,y)
 if f=='wash':
  if i==27:box(10,21,21,23,(165,125,62))
  if i==75:
   for x in (10,14,18):roll(x,8,3,13,G)
  if i==87:rotor(16,16,6,c,5,on)
 if i==83:
  for x in (5,23):roll(x,11,4,13,S)
 if i==84:box(12,5,20,8,G)
 if f=='tower':
  for y in range(10,23,4+i%5):box(6,y,25,y+1,G,14)
 if i==86:rotor(16,16,6,c,3,on)
 save(('active_' if on else 'panel_')+str(i))
def part(p,i):
 start();k=p['key'];kind=p['kind'];c=tone(i*.381966,.58,.76)
 if kind in ('mount','actuator'):
  from mechanisms import draw
  draw(p).save(out/'items'/(k+'.png'))
  return
 if kind=='module':
   j=int(k.split('_')[1])
   alloy=base[p['tier']-1]
   for x in range(6,27,4):
    box(x,2,x+2,29,(191,130,54));box(2,x,29,x+2,(211,155,63))
   box(4,4,27,27,alloy);box(6,6,25,25,shift(c,-74))
   for x in (8,20):
    for y in range(9,24,4):box(x,y,x+3,y+1,S)
   if j%4==0:rotor(16,16,8,c,5,0)
   elif j%4==1:
    for x in (12,17):roll(x,9,4,14,c)
   elif j%4==2:
    for y in range(10,23,4):box(10,y,21,y+2,c)
   else:box(10,10,21,21,K);box(12,12,19,19,c)
 elif k.startswith('stock_'):
  j=int(k[6:])
  for y in (7,12,17):
   box(3,y,28,y+7,base[j//5]);box(5,y+1,26,y+3,c)
   for x in range(7,26,3+j%5):bolt(x,y+2,G)
  for x in (6,22):roll(x,6,3,20,S)
 elif kind=='catalyst':
  if k.startswith('spent'):c=shift(tone(i*.381966,.31,.55),-15)
  a=4+i%3;b=31-a
  box(10,2,21,6,G);box(11,3,20,5,c);box(11,7,20,10,S)
  d.polygon([(11,8),(20,8),(b,14),(b,27),(b-2,29),(a+2,29),(a,27),(a,14)],(63,69,74))
  d.polygon([(12,9),(19,9),(b-1,15),(b-1,26),(b-3,28),(a+3,28),(a+1,26),(a+1,15)],(166,187,195))
  roll(a+2,15,b-a-3,12,c);line(W,a+2,19,a+2,15,12,10)
  box(12,18,22,24,(205,203,183));line(G,14,20,20,20);line(G,14,22,17,22)
  if k.startswith('spent'):line((133,40,28),12,24,22,18)
 elif k in ('steel_blank','cu_blank','laminate','ceramic_pre','prepreg','membrane','jig','anode'):
  for j in range(4,-1,-1):
   metal=rgb({'steel_blank':'aaaab2','cu_blank':'d77b43','laminate':'7eab66','ceramic_pre':'eadfcf','prepreg':'535860','membrane':'ceebec','jig':'776664','anode':'423c3b'}[k])
   d.polygon([(2,16+j),(13,5+j),(29,11+j),(18,23+j)],shift(metal,-60 if j else 0))
  line(shift(metal,44),3,16,13,6,27,11);line(shift(metal,-20),6,16,14,8,24,11)
  if k=='jig':disc(15,14,4,K)
 elif k in ('silicon_rod','silicon_seed','wick','fiber','swarf'):
  c=rgb({'silicon_rod':'707999','silicon_seed':'929abd','wick':'f5ebc5','fiber':'ab8a55','swarf':'858583'}[k])
  w=6 if k=='silicon_rod' else 3
  for off in ([-4,4,0] if k in ('fiber','swarf') else [0]):
   for x in range(-w,w+1):
    line(shift(c,round(60*math.cos((x+2)*2.4/w))-14),7+x,24+x+off,24+x,7+x+off)
    line(shift(c,round(60*math.cos((x+2)*2.4/w))-14),8+x,24+x+off,24+x,8+x+off)
   disc(7,24+off,w,shift(c,-58));disc(7,24+off,w-1,c)
 else:
  c=rgb(dict(zip('grist meal grit fines gangue brick_mix glass_batch latex cake scale dross malt shale sand_tail sulfur_mud compost gum foundry_sand slag copper_mud polybead sludge coke alumina wash_salt'.split(),'ba8c44 e7d096 8c8074 9d927b 79685d b56346 e2dfc8 eee4c2 98734a 62636a 594f47 cf9945 433e42 b6946a c3a32d 645139 b99569 bfa374 554d4a 9d5637 e0d7dd 63554c 363538 e6e5df e7e1d9'.split())).get(k,bytes(c).hex()))
  chunks=k in ('shale','slag','coke','dross','gum','scale') or 'cake' in k
  for j,(x,y) in enumerate([(15,11),(10,16),(20,16),(7,21),(24,22),(15,21),(11,23),(19,24)]):
   x+=(i*j)%3-1;y+=(i+j)%3-1;a=4+(j+i)%2
   if chunks and j>5:break
   disc(x,y,a+1,shift(c,-71));disc(x,y,a,shift(c,-29));disc(x-1,y-1,a-1,shift(c,12-j*3))
   line(shift(c,38),x-2,y-2,x,y-3)
   if not chunks:
    for dx,dy in ((-3,1),(1,-1),(2,2)):bolt(x+dx,y+dy,c)
 save(k,True)
def fluid(i,f):
 start();k=f['key']
 colors='7ebcec 6aace3 827964 c7d6de 938269 ad7153 c9bb95 ca8a3a 86573c 312626 8cbed6 d8b676 473632 392b22 997958 241c1a 675340 754629 717044 d2bc94 a49975 322122 bc8543 9cb0da 9eae73 64684a 2591c1 b36341 8eaf59 a37647 372523 985d27 c2b699 af9362 796d55 aec0ce dad09d 7babb5 b3ecfb 9ca092 648742 5d6444 7d949c 817b70 827e94 d35126 3599d7 b1d69a df9536 6c8bbd'
 c=rgb(colors.split()[i]);gas=f['gas']
 for y in range(32):
  for x in range(32):
   a=x*math.tau/32;b=y*math.tau/32
   v=math.sin(3*b+1.6*math.sin(2*a+i))+math.cos(a+2*b+i)+.65*math.sin(4*a-b+i)
   d.point((x,y),shift(c,round(v*1.6)*(4 if gas else 6)))
 for j in range(5):
  x=4+(i*7+j*11)%23;y=3+(i+j*7)%25
  if gas:d.arc((x-2,y-2,x+2,y+2),140,320,shift(c,41))
  else:line(shift(c,39),x-2,y,x,y,x+1,y-1,x+3,y-1)
 save('fluid_'+k)
def badges(lines):
 for k,*_,color,glyph in lines:
  start();c=rgb(color)
  for a,b in [(11,G),(10,(35,35,38)),(9,shift(c,-54)),(8,K)]:disc(16,16,a,b)
  for j,row in enumerate(glyph):
   for x in range(5):
    if row&(16>>x):r(9+3*x,9+3*j,11+3*x,11+3*j,c)
  if k=='pump':rotor(16,16,9,c,4,0)
  for x,y in [(15,5),(15,26),(5,15),(26,15)]:bolt(x,y,S)
  save('pipe/'+k)
def generate(cat,shop):
 import runpy
 assert len(faces)==len(cat['machines'])==109
 for l in cat['workshops']:
  for on in (0,1):station(l['key'],on)
 for i in range(29):cases(i)
 for i in range(1,110):
  for on in (0,1):face(i,on)
 for i,p in enumerate(shop['parts']+cat['items']):
  if p['kind']!='block':part(p,i)
 for i,f in enumerate(cat['fluids']):fluid(i,f)
 badges(runpy.run_path(str(root/'logistics/generate.py'))['LINES'])

def station(k,on):
 start()
 lit=rgb('65fa97' if on else 'b3392f')
 blue=rgb('47daf7' if on else '366177')
 heat=rgb('ffad39' if on else '984529')
 dark=rgb('242632')
 brass=rgb('be8641')
 def well(x,y,u,v):
  box(x,y,u,v,G,-46);r(x+1,y+1,u-1,v-1,dark)
 def vat(x,y,w,h,c):
  roll(x,y,w,h,c)
  for a in [y,y+h-2]:box(x-1,a,x+w,a+1,S)
  line(K,x+2,y+3,x+2,y+h-4)
  line(shift(c,72),x+3,y+3,x+3,y+h-4)
 def tube(c,*xy):
  d.line(xy,K,5);d.line(xy,c,3);d.line(xy,shift(c,60))
 if k=='classifier':
  well(4,6,27,24)
  for y in [9,14,19]:
   line(S,6,y+2,25,y)
   for x in range(7+on,26,4):line(G,x,y+3,x+1,y+1)
  for x,y in [(8,8),(16,12),(21,7),(11,18)]:disc(x+on,y,1,brass)
  for x in [6,20]:box(x,24,x+5,26,G)
 elif k=='wet':
  well(5,9,26,26)
  rotor(15,17,8,S,6,on)
  for y in [19,22,24]:
   for x in range(7,24,4):line(blue,x,y,x+2,y-1,x+3,y)
  tube(brass,5,6,25,6,25,12)
 elif k=='dry':
  rotor(13,14,10,brass,7,on)
  for y in range(6,24,4):box(23,y,27,y+2,G)
  box(7,24,21,26,S)
 elif k=='leach':
  tube(brass,4,18,4,7,17,7,17,14)
  vat(9,10,14,18,rgb('889545') if on else rgb('5c6935'))
  for x,y in [(16,16),(19,21),(15,22),(18,14)]:disc(x,y-on,1,rgb('d9e587'))
 elif k=='solvent':
  tube(S,8,15,8,5,23,5,23,23,15,23)
  vat(5,8,8,19,brass);vat(19,11,8,15,blue)
 elif k=='crystal':
  for a,c in [(12,G),(11,K),(10,dark)]:disc(15,15,a,c)
  for x,y,w in [(11,11,3),(19,13,3),(15,6,4)]:
   d.polygon([(x-w,y+5),(x,y),(x+w,y+5),(x+1,23),(x-w,19)],blue)
   line(shift(blue,62),x-w,y+6,x,y+1,x,20)
   line(W,x,y+1,x+2,y+4)
 elif k=='precip':
  well(5,5,26,18);r(7,9,24,16,blue)
  for x in range(8,25,4):disc(x,13+(x//4+on)%3,1,brass)
  d.polygon([(5,18),(26,18),(18,25),(13,25)],G);line(S,6,18,25,18)
  box(12,25,19,27,brass)
 elif k=='gas':
  tube(S,6,21,6,6,25,6,25,21)
  for x,y in [(4,10),(13,5),(22,10)]:vat(x,y,6,26-y,blue if x==13 else G)
 elif k=='water':
  tube(blue,4,9,26,9,26,24,18,24)
  well(6,5,20,27)
  for y in range(8,25,4):
   box(8,y,18,y+2,blue if y<14 else S)
   for x in range(9,18,3):line(G,x,y+1,x,y+2)
 elif k=='slurry':
  well(3,9,28,24)
  for x in range(6,25,5):
   d.polygon([(x,12),(x+3,12),(x+1,21),(x-2,21)],brass)
   line(S,x,12,x+3,12)
  box(5,15,26,17,G);roll(12,5,8,5,S)
 elif k=='alloy':
  disc(15,16,12,G);disc(15,16,10,dark)
  for x,c in [(11,brass),(20,S)]:rotor(x,16,6,c,5,on)
  box(13,4,18,8,heat)
 elif k=='thermal':
  well(4,5,27,26)
  for y in range(9,24,5):
   tube(heat,8,y,23,y);bolt(6,y-1,S);bolt(24,y-1,S)
 elif k=='reclaim':
  well(4,5,27,26)
  for x in [10,21]:rotor(x,15,6,S,8,on)
  for x in range(7,25,4):line(brass,x,22,x+2,19,x+3,22)
  box(8,24,23,27,G)
 elif k=='evaporate':
  well(4,15,27,25);r(6,18,25,21,heat)
  for x in [8,15,22]:line(S if on else G,x,14,x+2,11,x-1,8,x+1,5)
  for x in range(8,25,5):box(x,24,x+2,26,brass)
 elif k=='condense':
  well(6,5,24,26)
  for x in range(8,24,3):line(G,x,6,x,25)
  tube(blue,3,8,21,8,21,13,10,13,10,18,21,18,21,23,27,23)
 else:raise ValueError(k)
 box(24,25,28,28,dark);r(25,26,27,27,lit)
 dest=out/'blocks/workshop';dest.mkdir(exist_ok=True,parents=True)
 im.save(dest/(k+('_active' if on else '')+'.png'))
