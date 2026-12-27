"""Test actual file writes on a reduced database, without modifying any installation."""
from patch import *
import shutil

def test():
    data=read(ROOT/'payload.json')
    with tempfile.TemporaryDirectory() as work:
        source=Path(work)/'DefaultQuests'
        (source/'Quests').mkdir(parents=True)
        (source/'QuestLines').mkdir()
        (source/'QuestSettings.json').write_bytes(dump({'format:8':'3.1.0','betterquesting:10':{}}))
        (source/'QuestLinesOrder.txt').write_bytes(b'')
        for a in data['notes']:
            o={**to_nbt(prereq(a['id'])),'properties:10':{'betterquesting:10':{'icon:10':stack(GT,a['meta']),'desc:8':'Existing'}}}
            (source/'Quests'/str(a['id']+10000)).with_suffix('.json').write_bytes(dump(o))
        for folder,num in [('Tier1LV',3),('Tier2MV',4),('Tier3HV',5),('Tier4EV',6),('MultiblockGoals',12)]:
            ident=uuid.UUID(int=num)
            d=source/'QuestLines'/(folder+'-'+encoded(ident));d.mkdir()
            (d/'QuestLine.json').write_bytes(dump(to_nbt(ident,'questLine')))
        before={i:i.read_bytes() for i in source.rglob('*') if i.is_file()}
        for lang in LOCALES:
            out=Path(work)/lang
            result=install(source,out,data,lang)
            assert result['added_quests']==479 and result['annotated']==4
            assert all(i.read_bytes()==b for i,b in before.items())
            assert len(list((out/'Quests').rglob('*.json')))==483
            for path, target in [(source,out),(out,Path(work)/'bad')]:
                try:install(path,target,data,lang)
                except (ValueError,FileExistsError):pass
                else:raise AssertionError('Overwrite or second installation permitted')
            for f in (source/'Quests').iterdir():
                new=read(out/'Quests'/f.name)
                assert from_nbt(new)==from_nbt(read(f))
                assert new['properties:10']['betterquesting:10']['desc:8'].startswith('Existing')
            print(lang,'479 quests and 22 chapters, anchor UUIDs intact, overwrite and reapply blocked')
if __name__=='__main__':test()

