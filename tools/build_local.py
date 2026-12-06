"""Build the git-ignored local/ folder from the hideoutgacha.com battle-simulator files.

Usage (run with python3 -I, the inputs are untrusted site files):
  python3 -I tools/build_local.py --har path/to/site.har      # a HAR saved on the battle-simulator page
  python3 -I tools/build_local.py --dir path/to/downloads     # or a folder holding core.json.gz and the .js chunks

What it writes (all under local/, override with DT_LOCAL):
  site/            the site's .js chunks and data files, as downloaded (never commit these)
  data/core.json   decompressed game data
  engine.pretty.js prettier-formatted battle engine chunk (needs node + prettier; skipped if missing)
  props.txt        "id Name" lines from the engine's Game.Table EnumProp
  heroes.json      {"hero id": "slug"} from the engine's hero list
A HAR also contains your cookies/session tokens: this script reads only response bodies of .js/.gz URLs
and never writes headers, so the cookies stay out of local/. Still, never commit or share the HAR itself.
"""
import argparse, base64, glob, gzip, json, os, re, shutil, subprocess, sys, zlib

ROOT = os.environ.get('DT_LOCAL') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'local')
SITE = os.path.join(ROOT, 'site')


def _gunzip(b):
    """Decompress gzip; the site's core.json.gz has no end-of-stream marker, so fall back to a streaming decoder."""
    try:
        return gzip.decompress(b)
    except (OSError, EOFError):
        try:
            return zlib.decompressobj(31).decompress(b)
        except zlib.error:
            return None


def _gz_ok(b):
    return _gunzip(b) is not None


def from_har(path):
    h = json.load(open(path))
    best = {}
    for e in h['log']['entries']:
        u = e['request']['url'].split('?')[0]
        c = e['response'].get('content', {})
        t = c.get('text')
        name = u.rsplit('/', 1)[-1]
        if not t or not (name.endswith('.js') or name.endswith('.gz')):
            continue
        b = base64.b64decode(t) if c.get('encoding') == 'base64' else t.encode()
        # the same file can appear several times (some copies truncated): keep a complete one
        score = (name.endswith('.gz') and _gz_ok(b), len(b))
        if name not in best or score > best[name][0]:
            best[name] = (score, b)
    for name, (_, b) in best.items():
        open(os.path.join(SITE, name), 'wb').write(b)
        print('saved', name, len(b))


def from_dir(path):
    for f in glob.glob(os.path.join(path, '*')):
        if f.endswith(('.js', '.gz', '.json')):
            shutil.copy(f, SITE)
            print('copied', os.path.basename(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--har'); ap.add_argument('--dir')
    a = ap.parse_args()
    os.makedirs(SITE, exist_ok=True); os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    if a.har: from_har(a.har)
    if a.dir: from_dir(a.dir)

    # game data
    gz = os.path.join(SITE, 'core.json.gz')
    raw = os.path.join(SITE, 'core.json')
    out = os.path.join(ROOT, 'data', 'core.json')
    if os.path.exists(gz):
        data = open(gz, 'rb').read()
        if data[:1] != b'{':
            data = _gunzip(data)
        try:
            json.loads(data)
        except Exception:
            sys.exit('core.json.gz did not decode to valid JSON; save the HAR again or download the file directly')
        open(out, 'wb').write(data)
    elif os.path.exists(raw):
        shutil.copy(raw, out)
    print('core.json:', os.path.exists(out))

    # engine chunk: the large chunk that contains the Game.Table enums
    eng = None
    for f in sorted(glob.glob(os.path.join(SITE, '*.js')), key=os.path.getsize, reverse=True):
        if '"Game.Table", "EnumProp"' in open(f, errors='ignore').read() or '"Game.Table","EnumProp"' in open(f, errors='ignore').read():
            eng = f; break
    if not eng:
        sys.exit('engine chunk not found (look for the ~2 MB chunk loaded by the battle-simulator page)')
    print('engine chunk:', os.path.basename(eng))
    src = open(eng, errors='ignore').read()

    # props.txt from EnumProp
    m = re.search(r'"Game\.Table",\s*"EnumProp"\]\s*,\s*_names:\s*new Map\(\[(.*?)\]\)', src, re.S)
    if m:
        pairs = re.findall(r'\[(\d+),\s*"([^"]+)"\]', m.group(1))
        open(os.path.join(ROOT, 'props.txt'), 'w').write(''.join(f'{i} {n}\n' for i, n in pairs))
        print('props.txt:', len(pairs), 'props')
    else:
        print('EnumProp not found; props.txt not written')

    # heroes.json from the engine's hero list
    heroes = dict(re.findall(r'\{"id":(\d+),"slug":"([a-z0-9-]+)"', src))
    json.dump(heroes, open(os.path.join(ROOT, 'heroes.json'), 'w'), indent=0, sort_keys=True)
    print('heroes.json:', len(heroes), 'heroes')

    # pretty engine (optional)
    pretty = os.path.join(ROOT, 'engine.pretty.js')
    if shutil.which('npx') or shutil.which('prettier'):
        cmd = ['prettier'] if shutil.which('prettier') else ['npx', '--yes', 'prettier']
        try:
            with open(pretty, 'w') as fo:
                subprocess.run(cmd + ['--parser', 'babel', eng], stdout=fo, check=True, timeout=900)
            print('engine.pretty.js written')
        except Exception as ex:
            print('prettier failed:', ex)
    else:
        print('node/prettier not found; skipped engine.pretty.js')


if __name__ == '__main__':
    main()
