"""Compare the standalone Java installer with the maintained Python reference."""
from pathlib import Path
import json, subprocess, tempfile, uuid, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'quests'))
import patch as a

def test():
    jar=ROOT/'release/gtir-quest-installer.jar'; book=a.read(ROOT/'quests/payload.json')
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp); src=base/'config/betterquesting/DefaultQuests'; (src/'Quests').mkdir(parents=True); (src/'QuestLines').mkdir()
        (src/'QuestSettings.json').write_bytes(a.dump({'format:8':'3.1.0','betterquesting:10':{}})); (src/'QuestLinesOrder.txt').write_bytes(b'')
        for n in book['notes']:
            o={**a.to_nbt(a.prereq(n['id'])),'properties:10':{'betterquesting:10':{'icon:10':a.stack(a.GT,n['meta']),'desc:8':'Existing'}}}
            (src/'Quests'/str(n['id']+10000)).with_suffix('.json').write_bytes(a.dump(o))
        for folder,num in [('Tier1LV',3),('Tier2MV',4),('Tier3HV',5),('Tier4EV',6),('MultiblockGoals',12)]:
            ident=uuid.UUID(int=num); d=src/'QuestLines'/(folder+'-'+a.encoded(ident)); d.mkdir(); (d/'QuestLine.json').write_bytes(a.dump(a.to_nbt(ident,'questLine')))
        before={f.relative_to(src):f.read_bytes() for f in src.rglob('*') if f.is_file()}
        for lang in a.LOCALES:
            expected=base/('expected-'+lang); actual=base/('actual-'+lang)
            a.install(src,expected,book,lang)
            cmd=['java','-jar',str(jar),str(src),lang,str(actual)]
            subprocess.run(cmd+['--check'],check=True); assert not actual.exists()
            subprocess.run(cmd,check=True)
            names=lambda root:{f.relative_to(root) for f in root.rglob('*') if f.is_file()}
            assert names(expected)==names(actual)
            for r in names(expected):
                assert (a.read(expected/r)==a.read(actual/r) if r.suffix=='.json' else (expected/r).read_bytes()==(actual/r).read_bytes()),r
            assert subprocess.run(cmd,capture_output=True).returncode!=0
            assert subprocess.run(['java','-jar',str(jar),str(actual),lang,str(base/'reapply')],capture_output=True).returncode!=0
            assert all((src/r).read_bytes()==v for r,v in before.items())
            print(lang,'matches Python reference; original unchanged, overwrite/reapply refused')
if __name__=='__main__':test()
