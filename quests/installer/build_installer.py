"""Developer-only build: produces a self-contained Java 8+ quest installer. No Python on the player computer."""
from pathlib import Path
import sys, zipfile, subprocess, tempfile, struct, uuid, json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'quests'))
import patch as a

def key(id):
    return ':'.join(map(str,struct.unpack('>qq',id.bytes)))

def payload(book,lang):
    ids=a.validate(book)
    bridges=[]
    folders={'Tier1LV':3,'Tier2MV':4,'Tier3HV':5,'Tier4EV':6,'MultiblockGoals':12}
    for r in book.get('bridges',[]):
        u=a.uid(r['key']); assert u not in ids; ids.add(u)
        folder=r['folder']+'-'+a.encoded(uuid.UUID(int=folders[r['folder']]))
        bridges.append(dict(folder=folder,filename='GTIR-'+a.encoded(u)+'.json',anchor=key(a.prereq(r['req'][0])),quest=a.quest(r,lang),position=a.to_nbt(u)))
    return dict(ids=sorted(key(x) for x in ids),notes={key(uuid.UUID(int=n['id'])):dict(meta=n['meta'],text=n['text'][lang]) for n in book['notes']},files=dict(a.files(book,lang)),bridges=bridges,order=''.join(a.encoded(a.uid(c['key']))+': '+c['name'][lang]+'\n' for c in book['lines']),count=len(ids)-len(book['lines']),chapters=len(book['lines']))

def build(gson,output):
    book=a.read(ROOT/'quests/payload.json')
    with tempfile.TemporaryDirectory() as d:
        cwd=Path(d)
        subprocess.run(['javac','--release','8','-encoding','UTF-8','-cp',str(gson),'-d',str(cwd),str(Path(__file__).with_name('QuestInstaller.java'))],check=True)
        with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as out,zipfile.ZipFile(gson) as dep:
            out.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\nMain-Class: QuestInstaller\r\n\r\n')
            for i in dep.infolist():
                if i.is_dir() or i.filename=='META-INF/MANIFEST.MF' or i.filename.startswith('META-INF/versions/') or i.filename.endswith(('.SF','.RSA','.DSA')) or i.filename=='module-info.class':continue
                out.writestr(i.filename,dep.read(i))
            for f in cwd.rglob('*.class'):out.write(f,f.relative_to(cwd).as_posix())
            for lang in a.LOCALES:out.writestr('book-'+lang+'.json',a.dump(payload(book,lang)))
    with zipfile.ZipFile(output) as z:assert z.testzip() is None
    print('Built',output,output.stat().st_size)
if __name__=='__main__':build(Path(sys.argv[1]),ROOT/'release/gtir-quest-installer.jar')
