"""Compare two snapshots of the simulator's game data (core.json.gz and Copy.*.json.gz), table by table.

Usage (inputs are untrusted site files, so run with python3 -I):
  python3 -I tools/diff_data.py OLD_SITE_DIR NEW_SITE_DIR [--table NAME] [--max 40] [--json out.json]

Each *_DIR is a folder holding core.json.gz (and optionally Copy.*.json.gz), e.g. an old local/site and a new one.
Reports, per table: rows added / removed (by id) and every changed field of rows present in both. __BIN__ fields
(base64 int lists) are decoded so the report shows the numbers. Rows are labelled with a name where the table has one.
Added 2026-12-11 for the hideoutgacha redeploy.
"""
import argparse, base64, glob, gzip, json, os, struct, sys, zlib


def load_gz(path):
    b = open(path, 'rb').read()
    if b[:1] != b'{':
        try:
            b = gzip.decompress(b)
        except (OSError, EOFError):
            b = zlib.decompressobj(31).decompress(b)  # the site's files lack a gzip end marker
    return json.loads(b)


def load_site(d):
    tables = dict(load_gz(os.path.join(d, 'core.json.gz'))['tables'])
    for f in sorted(glob.glob(os.path.join(d, '*.json.gz'))):
        name = os.path.basename(f)
        if name == 'core.json.gz':
            continue
        t = load_gz(f)
        if 'cols' in t and 'rows' in t:  # a shard such as Copy.0: one table split over files
            key = name.split('.')[0]
            if key in tables:
                tables[key] = {'cols': tables[key]['cols'], 'rows': tables[key]['rows'] + t['rows']}
            else:
                tables[key] = t
    return tables


def ints(s):
    try:
        b = base64.b64decode(s or '')
    except Exception:
        return s
    if len(b) < 4:
        return []
    n = struct.unpack_from('<i', b, 0)[0]
    if n < 0 or 4 + 4 * n != len(b):
        return s
    return list(struct.unpack_from('<%di' % n, b, 4))


NAME_COLS = ('Name', 'name', 'LangName', 'DisplayName', 'LangDisplayName', 'Slug', 'slug')


def rows_by_id(t):
    cols = t['cols']
    idc = cols.index('id') if 'id' in cols else None
    out = {}
    for i, r in enumerate(t['rows']):
        k = r[idc] if idc is not None else i
        out[str(k)] = dict(zip(cols, r))
    return out


def label(row):
    for c in NAME_COLS:
        if row.get(c) not in (None, ''):
            return str(row[c])[:40]
    return ''


def val(col, v):
    return ints(v) if col.startswith('__BIN__') else v


def diff(old, new, only=None):
    rep = {'tables_added': sorted(set(new) - set(old)), 'tables_removed': sorted(set(old) - set(new)), 'tables': {}}
    for name in sorted(set(old) & set(new)):
        if only and name != only:
            continue
        a, b = old[name], new[name]
        if a == b:
            continue
        ra, rb = rows_by_id(a), rows_by_id(b)
        t = {'cols_added': [c for c in b['cols'] if c not in a['cols']],
             'cols_removed': [c for c in a['cols'] if c not in b['cols']],
             'added': [(k, label(rb[k])) for k in rb if k not in ra],
             'removed': [(k, label(ra[k])) for k in ra if k not in rb],
             'changed': []}
        for k in ra.keys() & rb.keys():
            if ra[k] == rb[k]:
                continue
            ch = {}
            for c in set(ra[k]) | set(rb[k]):
                x, y = ra[k].get(c), rb[k].get(c)
                if x != y:
                    ch[c.replace('__BIN__', '')] = [val(c, x), val(c, y)]
            if ch:
                t['changed'].append((k, label(rb[k]), ch))
        t['changed'].sort(key=lambda x: (len(x[0]), x[0]))
        rep['tables'][name] = t
    return rep


def short(v, n=120):
    s = json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n - 3] + '...'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('old'); ap.add_argument('new')
    ap.add_argument('--table'); ap.add_argument('--max', type=int, default=40); ap.add_argument('--json')
    a = ap.parse_args()
    rep = diff(load_site(a.old), load_site(a.new), a.table)
    if a.json:
        json.dump(rep, open(a.json, 'w'), ensure_ascii=False, indent=1)
    if rep['tables_added']: print('tables added:', ', '.join(rep['tables_added']))
    if rep['tables_removed']: print('tables removed:', ', '.join(rep['tables_removed']))
    print('tables changed:', len(rep['tables']))
    for name, t in rep['tables'].items():
        print(f"\n## {name}: +{len(t['added'])} rows, -{len(t['removed'])} rows, {len(t['changed'])} changed")
        if t['cols_added']: print('  columns added:', t['cols_added'])
        if t['cols_removed']: print('  columns removed:', t['cols_removed'])
        for k, l in t['added'][:a.max]: print(f'  + {k} {l}')
        for k, l in t['removed'][:a.max]: print(f'  - {k} {l}')
        for k, l, ch in t['changed'][:a.max]:
            print(f'  ~ {k} {l}: ' + '; '.join(f'{c} {short(x, 60)} -> {short(y, 60)}' for c, (x, y) in sorted(ch.items())))
        more = len(t['changed']) - a.max
        if more > 0: print(f'  ... {more} more changed rows (--table {name} --max N)')


if __name__ == '__main__':
    main()
