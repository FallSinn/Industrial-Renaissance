"""Build a local release and source snapshot from tracked files and the production JAR."""
from pathlib import Path
import hashlib,zipfile,subprocess,shutil
root=Path(__file__).resolve().parents[1]
dest=root/'release/industry'
dest.mkdir(exist_ok=True)
jar=root/'build/libs/gtir-0.1.0.jar'
shutil.copyfile(jar,dest/jar.name)
shutil.copyfile(root/'quests/gtir-quests.zip',dest/'gtir-quests.zip')
files=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--','src','tools','content','logistics','quests','docs','gradle','*.md','*.kts','*.cfg','*.properties','LICENSE*','gradlew*','.gitignore'],cwd=root).decode().split('\0')
with zipfile.ZipFile(dest/'GTIR-0.1.0-source.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for f in sorted(files):
        if f and not f.startswith(('release/','art/','.work/')) and (root/f).is_file():
            if f=='gradlew':
                entry=zipfile.ZipInfo('IndustrialRenaissance/gradlew')
                entry.create_system=3
                entry.external_attr=0o100755 << 16
                z.writestr(entry,(root/f).read_bytes().replace(b'\r\n',b'\n'))
            else:z.write(root/f,'IndustrialRenaissance/'+f)
with zipfile.ZipFile(dest/'GTIR-0.1.0-release.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    z.write(dest/'MACHINES.md','MACHINES.md')
    z.write(dest/'structures.png','structures.png')
    for f in ['workshops.png','QUALITY.md','quest-grid.png','nei-grid.png']:
        z.write(dest/f,f)
    z.write(jar,'mods/'+jar.name)
    z.write(root/'gtir.cfg','config/gtir.cfg')
    for f in files:
        if f and (f.startswith('docs/') or f in ['README.md','CHANGELOG.md','TESTING.md','KNOWN_ISSUES.md','DEVELOPMENT_PROGRESS.md','LICENSE','LICENSE-ExampleMod.txt','quests/README.md','quests/gtir-quests.zip']):z.write(root/f,f)
lines=[]
for f in sorted(dest.iterdir()):
    if f.suffix in ('.zip','.jar'):
        with zipfile.ZipFile(f) as z:assert z.testzip() is None
        lines.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name)
        print(f.name, f.stat().st_size)
(dest/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n','ascii')
