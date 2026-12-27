"""Offline consistency checks. Requires source JAR, never mutates game directories."""
from pathlib import Path
import sys,re,json,zipfile,collections,hashlib
from PIL import Image
from layout import root
sys.stdout.reconfigure(encoding='utf8')
get=lambda name:json.loads((root/name).read_text('utf8'))
d=get('content/catalog.json');fab=get('content/fabrication.json');lay=get('content/layout.json')
z=zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else root/'.work/gt-src.jar')
def src(n):return z.read('gregtech/api/enums/'+n+'.java').decode()
ids=set(range(23640,23797)) | set(range(31320,31485))
assert not ids.intersection(map(int,re.findall(r'\((\d+)\)',src('MetaTileEntityIDs'))))
assert [m['meta'] for m in lay]==list(range(23640,23740))+list(range(23788,23797))
assert len(set(str(i['shape']) for i in lay))==109
for l in lay:
    w,h,dep=l['width'],l['height'],l['depth']
    assert len(l['shape'])==dep and all(len(rows)==h and all(len(row)==w for row in rows) for rows in l['shape'])
    assert l['shape'][0][h-2][l.get('front',w//2)]=='~'
    count=collections.Counter(''.join(sum(l['shape'],[])))
    assert count['~']==1 and count['F']==l['casings']>=14 and count['C']==l['cores']>0 and count['L']==l['linings']>0
    assert set(count)<=set('FCLBSGH ~-')
print('109 distinct dimensioned structures, controller positions, ports and 322 IDs vs GT enum: OK')
allitems=fab['parts']+d['items']
custom={'i:'+p['key']:p['tier'] for p in allitems}
custom.update({'f:'+p['key']:p['tier'] for p in d['fluids']})
assert len(custom)==len(allitems)+len(d['fluids'])
missing=set(); dup=[]; subs=[]; tierwarn=set();allr=[];tokens=set();uses=set()
for m in [dict(id=0,recipes=fab['recipes'])]+d['machines']+[dict(id=-i,recipes=l['recipes']) for i,l in enumerate(d['workshops'],1)]:
    mid=m['id']; tier=(mid-1)//25+1; seen=[]
    for r in m['recipes']:
        if mid<0:tier=next(t for t in range(1,12) if 32*4**(t-1)>=r['eu'])
        if not mid:tier=[24,96,384,1536].index(r['eu'])+1
        a=r['items']|r['fluids'];b=r['out']|r['liquids']
        assert a and b and all(0<v<=64000 and v*64<=2147483647 for v in [*a.values(),*b.values()])
        assert 0<r['ticks']<=32767 and 0<r['eu']<=(32*4**(tier-1))
        assert max(len(r[k]) for k in ('items','out','fluids','liquids'))<=(9 if mid==0 else 4)
        for s in seen:
            if set(s)==set(a):dup.append((mid,a,s))
            elif set(s)<set(a) or set(a)<set(s):subs.append((mid,a,s))
        seen.append(a)
        for token in a.keys()|b.keys():
            if token.startswith(('i:','f:')):
                assert token in custom,token
                if custom[token]>tier:tierwarn.add((mid,token,custom[token]))
        tokens.update(a);tokens.update(b);uses.update(a)
        allr.append((mid,tier,a,b))
for k in tokens:
    typ,_,n=k.partition(':')
    if typ in ('i','f','m','tierCircuit','minecraft','circuit','raw'):continue
    if typ=='gt':
        if not re.search(r'\b'+n+r'\b',src('ItemList')):missing.add(k)
    else:
        if n and typ!='molten' and not re.search(r'\b'+typ+r'\b',src('OrePrefixes')):missing.add(typ)
        if not re.search(r'\b'+(n or k)+r'\b',src('Materials')):missing.add(k)
print('Checked',len(allr),'formulas + 48 logistics recipes tracked separately. Missing field names',sorted(missing))
print('Identical input sets',len(dup),dup[:5],'subset pairs',len(subs),subs[:4])
print('Higher nominal tiers',len(tierwarn),sorted(tierwarn)[:16])
available=tokens-set(custom)-{'m:'+str(i)for i in range(1,110)}
for tier in range(1,5):
    old=-1
    while old!=len(available):
        old=len(available)
        for mid,t,a,b in allr:
            if t<=tier and set(a)<=available and (mid<=0 or 'm:'+str(mid) in available):available.update(b)
    assert not any(v<=tier and k not in available for k,v in custom.items())
    print('Tier',tier,'unreachable at nominal tier',sorted(k for k,v in custom.items() if v<=tier and k not in available)[:24])
print('Unused (including slot upgrades)',sorted(k for k in custom if k not in uses and not k.startswith('i:module_')))
assert not missing and not dup and not subs and not tierwarn and not (set(custom)-available)
# Prune any reaction needing a nonrenewable external input. For the remainder
# a common strictly decreasing nonnegative linear functional rules out a loop
# with a net nonnegative change in every inventory, regardless of EU source.
cycle=[(mid,{k:n for k,n in a.items() if not k.startswith("circuit:")},b) for mid,_,a,b in allr]
while True:
    made={k for _,_,b in cycle for k in b}
    retained=[row for row in cycle if set(row[1])<=made]
    if len(retained)==len(cycle):break
    cycle=retained
weights=get('tools/cycle-weights.json')
score=lambda a:sum(n*weights.get(k,0) for k,n in a.items())
for mid,a,b in cycle:
    assert score(a)>score(b),(mid,a,b)
print('No self-sustaining net output loop in exact catalogue tokens.',len(cycle),'residual reactions all strictly decrease weighted inventory.')
assets=root/'src/main/resources/assets/gtir' 
langs=[]
for lang in ('en_US','uk_UA'):
    lines=(assets/'lang'/(lang+'.lang')).read_text('utf8').splitlines()
    table={k:v for k,sep,v in (line.partition('=') for line in lines) if sep and not k.startswith('#')}
    assert all(table.values()) and '\ufffd' not in str(table)
    langs.append(set(table))
assert langs[0]==langs[1]
for p in allitems:
    name=p['key'];b=p['kind']=='block'
    assert ('tile' if b else 'item')+'.gtir.'+name+'.name' in langs[0]
    assert (assets/'textures'/('blocks' if b else 'items')/(name+'.png')).exists()
for f in d['fluids']:assert 'fluid.gtir.'+f['key'] in langs[0] and (assets/'textures/blocks'/('fluid_'+f['key']+'.png')).exists()
for m in d['machines']:
    assert 'gt.blockmachines.gtir.machine.'+str(m['id'])+'.name' in langs[0]
    for typ in ('panel','active'):assert (assets/'textures/blocks'/f"{typ}_{m['id']}.png").exists()
png=list(assets.rglob('*.png'))+list((root/'logistics/assets').rglob('*.png'))
for path in png:
    im=Image.open(path);assert im.size==(32,32) and im.getbbox();im.load()
print(len(langs[0]),'keys per locale,',len(png),'PNGs,',len({hashlib.sha256(i.read_bytes()).digest() for i in png}),'distinct images')
jar=root/'build/libs/gtir-0.1.0.jar'
if jar.is_file():
    with zipfile.ZipFile(jar) as arch:
        assert arch.testzip() is None
        classes=[n for n in arch.namelist() if n.endswith('.class')]
        assert all(int.from_bytes(arch.read(n)[6:8],'big')<=52 for n in classes)
        assert len([n for n in arch.namelist() if n.endswith('.png')])==len(png)
        for name in ('catalog','layout','fabrication'):assert json.loads(arch.read('assets/gtir/data/'+name+'.json'))==get('content/'+name+'.json')
        print('Production JAR OK, Java 8 classes',len(classes))
