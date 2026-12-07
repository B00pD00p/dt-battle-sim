"""Report for analysis/substat_ehp.mjs: effective-HP gain per top-quality gear line, per unit and averaged.
Usage (repo root): python3 analysis/substat_report.py
EHP gain = damage taken without the line / damage taken with it - 1 (HP: the Max HP gain itself).
Groups: guardians and priests ('support') vs everyone else ('damage'). Crit Resist and Block are scaled by observed / expected crits (blocks) on that unit, which corrects for hits
that can't crit or be blocked."""
import json
# group by class (Heroes.Post): 1 guardian, 2 priest = 'support'; 3-6 assassin / warrior / archer / mage = 'damage'
_H = json.load(open('local/data/core.json'))['tables']['Heroes']; _c = _H['cols']
_slug = json.load(open('local/heroes.json'))
POST = {_slug.get(str(r[_c.index('id')])): r[_c.index('Post')] for r in _H['rows']}
E = json.load(open('results/substat-ehp-30m.json')); F = json.load(open('results/substat-factors-30m.json'))
rows = []
for k, g in E.items():
    if g['tot'] <= 0: continue
    f = F[k]; T = g['tot']
    calC = min(1, g['crits'] / g['expCrits']) if g['expCrits'] > 0 else 0
    calB = min(1, g['blks'] / g['expBlks']) if g['expBlks'] > 0 else 0
    eh = lambda d: (T / (T - d) - 1) * 100
    rows.append(dict(k=k, role='support' if POST.get(k.split('|')[1]) in (1, 2) else 'damage', cresA=f['cresA'], blkA=f['blkA'], hp=f['hpGain'] * 100, pdef=eh(g['dDef']), mdef=eh(g['dMdef']),
                     cres=eh(g['dCres'] * calC), blk=eh(g['dBlk'] * calB), phys=g['phys'] / T, mag=g['mag'] / T, tru=g['tru'] / T, taken=T / g['hpMax']))
rows.sort(key=lambda r: (r['role'], r['k']))
S = ['hp', 'pdef', 'mdef', 'cres', 'blk']
print(f"{'team|unit':36s} {'group':7s} taken/HP phys  mag true |   HP  PDef  MDef CritRes Block (EHP % per line)")
for r in rows:
    print(f"{r['k']:36s} {r['role']:7s} {r['taken']:6.2f}  {r['phys']:.2f} {r['mag']:.2f} {r['tru']:.2f} | {r['hp']:5.2f} {r['pdef']:5.2f} {r['mdef']:5.2f}  {r['cres']:5.2f}  {r['blk']:5.2f}   CritRes A {r['cresA']:.0f}, Block A {r['blkA']:.0f}")
for role in ('damage', 'support'):
    R = [r for r in rows if r['role'] == role]; w = [r['taken'] for r in R]
    print(role, len(R), 'units, weighted by damage taken / HP:', {s: round(sum(r[s] * x for r, x in zip(R, w)) / sum(w), 2) for s in S})
