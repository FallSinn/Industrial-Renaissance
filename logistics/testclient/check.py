"""Read-only preflight. --run starts a separate client with a dummy profile."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / '.work/client'


def libraries(instance, base):
    regular, natives, patches = [], [], {}
    for uid in ('me.eigenraven.lwjgl3ify.forgepatches', 'org.lwjgl3', 'net.minecraftforge', 'net.minecraft'):
        patch = json.loads((instance / 'patches' / (uid + '.json')).read_text(encoding='utf-8'))
        patches[uid] = patch
        libs = patch['libraries']
        if 'mainJar' in patch:
            libs.append(patch['mainJar'])
        for entry in libs:
            ok = not entry.get('rules')
            for rule in entry.get('rules', []):
                if rule.get('os', {}).get('name', 'windows') == 'windows':
                    ok = rule['action'] == 'allow'
            name = entry['name']
            if not ok or re.search(r'natives-windows-(arm64|x86):', name) or name == 'com.google.guava:guava:15.0':
                continue
            parts = name.split(':')
            if not all(re.fullmatch(r'[a-zA-Z0-9_.+-]+', p) and p not in {'.', '..'} for p in parts):
                raise ValueError(name)
            native = 'natives' in entry
            if native:
                parts.append(entry['natives']['windows'].replace('$' + '{arch}', '64'))
            home = (instance / 'libraries' if entry.get('MMC-hint') == 'local' else
                    base / 'libraries' / parts[0].replace('.', '/') / parts[1] / parts[2])
            path = home / ('-'.join(parts[1:]) + '.jar')
            if not path.is_file():
                raise FileNotFoundError(path)
            (natives if native else regular).append(path)
    if patches['net.minecraft']['version'] != '1.7.10' or patches['net.minecraftforge']['version'] != '10.13.4.1614':
        raise ValueError('Only Minecraft 1.7.10 / Forge 1614 is supported')
    args = patches['me.eigenraven.lwjgl3ify.forgepatches']['+jvmArgs']
    for arg in args:
        if arg in ('-Dfile.encoding=UTF-8', '--enable-native-access', 'ALL-UNNAMED', '--add-opens',
                   '-Djava.system.class.loader=com.gtnewhorizons.retrofuturabootstrap.RfbSystemClassLoader'):
            continue
        if not re.fullmatch(r'[a-z.]+/[a-z.]+=ALL-UNNAMED(?:,java.naming)?', arg):
            raise ValueError('Unexpected JVM argument in patch')
    return regular, natives, args


def inputs(mc):
    for src in (mc / 'mods').glob('*.jar'):
        if not src.name.lower().startswith(('craftpresence-', 'sciencenotleisure-', 'crashassistant-', 'defaultserverlist-', 'oauth-', 'gtir-', 'industrialrenaissance-')):
            yield src
    for folder in ('mods/ic2', 'mods/1.7.10'):
        yield from (mc / folder).glob('*.jar')
    # No launcher settings, saves, personal resources, user properties or server lists.
    for name in ('forge.cfg', 'NEID.cfg', 'bartworks.cfg', 'gtnhlib.cfg', 'gtnhintergalactic.cfg',
                 'IC2.ini', 'angelica.cfg', 'angelica-modules.cfg', 'GTNotLeisure/GTNotLeisure.cfg'):
        path = mc / 'config' / name
        if path.is_file():
            yield path
    for folder in ('GregTech', 'GTPlusPlus', 'GTNewHorizons', 'GalacticGreg', 'Galacticraft', 'AppliedEnergistics2'):
        for src in (mc / 'config' / folder).rglob('*'):
            if src.suffix.lower() in {'.cfg', '.ini', '.json', '.properties'} and src.is_file():
                yield src


def check_ids(mc, java):
    for jar in (mc / 'mods').glob('*leisure*.jar'):
        data = subprocess.check_output([str(java.with_name('javap.exe')), '--multi-release', '17', '-c', '-p',
                                        '-cp', str(jar), 'com.science.gtnl.utils.enums.GTNLMachineID'],
                                       encoding='utf-8', errors='replace').split('static {};')[-1]
        ids = [int(i) for i in re.findall(r'(?:sipush\s+|// int )(-?\d+)\s*\n\s*\d+: invokespecial', data)]
        if not ids or len(ids) != data.count('invokespecial'):
            raise ValueError('Incomplete GTNL enum scan')
        overlap = set(range(23640, 23788)).intersection(ids)
        print('GTNL enum', len(ids), 'entries', min(ids), 'to', max(ids), 'overlap', sorted(overlap))
        if overlap:
            raise ValueError('GTNL ID conflict')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--instance', type=Path, default=Path('D:/GTSC/instances/GTNH Gata RC1'))
    parser.add_argument('--java', type=Path, default=Path('C:/Program Files/Java/jdk-21.0.10/bin/java.exe'))
    parser.add_argument('--run', type=Path, metavar='GTIR_JAR')
    options = parser.parse_args()
    instance = options.instance.resolve()
    mc, base = instance / '.minecraft', instance.parent.parent
    cp, natives, args = libraries(instance, base)
    files = list(inputs(mc))
    size = sum(f.stat().st_size for f in files)
    assets = base / 'assets'
    idx = assets / 'indexes/1.7.10.json'
    if not idx.is_file() or not options.java.is_file():
        raise SystemExit('Missing local assets or Java')
    if not (mc / 'mods/gregtech-5.09.54.183.jar').is_file():
        raise SystemExit('Unexpected GregTech version')
    print(f'{len(cp)} libraries, {len(natives)} native archives, {len(files)} inputs, {size // 1048576} MiB')
    check_ids(mc, options.java)
    if not options.run:
        print('Preflight only. No game files copied or launched.')
        return

    with ZipFile(options.run) as jar:
        if 'gtir/IndustrialRenaissance.class' not in jar.namelist():
            raise ValueError('Not a GTIR artifact')
    if DEST.exists() or shutil.disk_usage(ROOT).free < size + 768 * 1048576:
        raise SystemExit('Need a fresh .work/client path and 768 MiB of extra free space.')
    DEST.mkdir(parents=True, exist_ok=False)
    for src in files:
        if not src.resolve().is_relative_to(mc):
            raise ValueError('Input outside instance')
        target = DEST / src.relative_to(mc)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
    shutil.copyfile(options.run, DEST / 'mods/gtir-local.jar')
    native_dir = DEST / 'natives'
    native_dir.mkdir()
    for jar in natives:
        with ZipFile(jar) as z:
            for key in z.namelist():
                if key.lower().endswith('.dll'):
                    (native_dir / Path(key).name).write_bytes(z.read(key))
    (DEST / 'assets/indexes').mkdir(parents=True)
    shutil.copyfile(idx, DEST / 'assets/indexes/1.7.10.json')
    for name, obj in json.loads(idx.read_text(encoding='utf-8'))['objects'].items():
        if not name.endswith(('.lang', '.png', '.icns')):
            continue
        h = obj['hash']
        if not re.fullmatch(r'[0-9a-f]{40}', h):
            raise ValueError(h)
        rel = Path('objects', h[:2], h)
        if (assets / rel).is_file():
            (DEST / 'assets' / rel.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(assets / rel, DEST / 'assets' / rel)
    (DEST / 'options.txt').write_text('snooperEnabled:false\nsoundCategory_master:0.0\n', encoding='utf-8')
    for name in ('home', 'tmp', 'profile'):
        (DEST / name).mkdir()
    env = {k: os.environ[k] for k in ('SystemRoot', 'WINDIR', 'PATH', 'COMSPEC') if k in os.environ}
    env.update(USERPROFILE=str(DEST / 'home'), APPDATA=str(DEST / 'profile'), LOCALAPPDATA=str(DEST / 'profile'),
               TEMP=str(DEST / 'tmp'), TMP=str(DEST / 'tmp'))
    cmd = [str(options.java), '-Xms1G', '-Xmx5G', *args, '-Djava.library.path=' + str(native_dir),
           '-Djava.io.tmpdir=' + env['TEMP'], '-Duser.home=' + env['USERPROFILE'],
           '-Dfml.ignoreInvalidMinecraftCertificates=false','-Dlog4j2.formatMsgNoLookups=true', '-cp', os.pathsep.join(map(str, cp)),
           'com.gtnewhorizons.retrofuturabootstrap.MainStartOnFirstThread',
           '--tweakClass', 'cpw.mods.fml.common.launcher.FMLTweaker', '--username', 'GTIRLocal',
           '--uuid', '00000000000000000000000000000001', '--accessToken', '0', '--userProperties', '{}',
           '--userType', 'legacy', '--version', '1.7.10', '--gameDir', str(DEST),
           '--assetsDir', str(DEST / 'assets'), '--assetIndex', '1.7.10', '--width', '854', '--height', '480']

    launch = DEST / 'launch.json'
    launch.write_text(json.dumps([cmd,{k:v for k,v in env.items() if k not in ('PATH','WINDIR','SystemRoot','COMSPEC')}]), encoding='utf8')
    with (DEST / 'console.log').open('wb') as log:
        result = subprocess.Popen(cmd, cwd=DEST, env=env, stdout=log, stderr=subprocess.STDOUT)
        (DEST / 'client.pid').write_text(str(result.pid))
        try:
            result.wait(timeout=850)
        except subprocess.TimeoutExpired:
            result.terminate()
            result.wait()
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
