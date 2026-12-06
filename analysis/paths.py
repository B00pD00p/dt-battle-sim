"""Local file locations. Everything here lives under local/ (git-ignored) and is
built by tools/build_local.py from files you download yourself (see docs/data-sources.md).
Override the root with the DT_LOCAL environment variable."""
import glob, os
ROOT = os.environ.get('DT_LOCAL') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'local')
CORE = os.path.join(ROOT, 'data', 'core.json')            # simulator game data (decompressed core.json.gz)
PROPS = os.path.join(ROOT, 'props.txt')                     # "id Name" per line, from the engine's EnumProp
HEROES = os.path.join(ROOT, 'heroes.json')                  # {"hero id": "slug"}
WIKI_CHARS = os.path.join(ROOT, 'wiki', 'characters.json')  # dtwiki.org/data/enUS/characters.json
ENGINE_PRETTY = os.path.join(ROOT, 'engine.pretty.js')      # prettier-formatted battle engine chunk
def _first(pattern):
    m = sorted(glob.glob(os.path.join(ROOT, 'site', pattern)))
    return m[0] if m else os.path.join(ROOT, 'site', pattern)
ENGINE_JS = _first('97801.*.js')          # battle engine chunk (hash changes per site deploy)
PAGE_JS = _first('page-*.js') if not glob.glob(os.path.join(ROOT, 'site', 'page-d1e565*.js')) else _first('page-d1e565*.js')
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
