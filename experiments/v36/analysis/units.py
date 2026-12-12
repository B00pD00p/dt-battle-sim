# units.py OLD NEW TEAM [OPP] : per-unit mean damage dealt / taken / time of death for TEAM, old vs new (same battles)
import json, sys, collections
names = {4614:'Tohka',5702:'Artemis',1607:'XuanWu',4607:'Azure',2603:'Ophelia',2601:'Scheher',8503:'wyrm(nymph)',5611:'Kurumi',3608:'Lilith',6610:'Arachne',1704:'Caesar',2503:'Chiron',8502:'wyrm(jade)'}
def side_of(r, team):
    m = r['meta']
    if 'attacker' in m: return 'left' if m['attacker'] == team else ('right' if m['defender'] == team else None)
    if m.get('team') == team: return 'left' if m['sign'] == 1 else 'right'
    return None
def opp_of(r, team):
    m = r['meta']
    if 'attacker' in m: return m['defender'] if m['attacker'] == team else m['attacker']
    return m.get('opp')
def agg(f, team, opp):
    U = collections.defaultdict(lambda: [0, 0, 0, 0, 0]); n = 0; ms = 0; tot = 0
    for r in map(json.loads, open(f)):
        s = side_of(r, team)
        if not s or (opp and opp_of(r, team) != opp): continue
        n += 1; ms += r['ms']
        for u in r['pu']:
            if u[0] != s: continue
            a = U[u[1]]; a[0] += u[2]; a[1] += u[4]; a[2] += (u[5] if u[5] is not None else r['ms']); a[3] += 1; a[4] += u[3]
            tot += u[2]
    return n, ms, tot, U
team = sys.argv[3]; opp = sys.argv[4] if len(sys.argv) > 4 else None
(no, mo, to, Uo), (nn, mn, tn, Un) = agg(sys.argv[1], team, opp), agg(sys.argv[2], team, opp)
print(f'{team} vs {opp or "all"}: battles {no}/{nn}, fight length {mo/no/1000:.1f}s -> {mn/nn/1000:.1f}s, team damage per battle {to/no/1e6:.0f}M -> {tn/nn/1e6:.0f}M')
print(f'{"unit":12s} {"dmg old":>8s} {"dmg new":>8s} {"chg":>6s}   {"taken old":>9s} {"taken new":>9s}   {"alive-until old":>15s} {"new":>6s}')
for h in sorted(Un, key=lambda h: -Un[h][0]):
    o = Uo.get(h, [0, 0, 0, 1, 0]); x = Un[h]
    do, dn = o[0]/no/1e6, x[0]/nn/1e6
    print(f'{names.get(h, h)!s:12s} {do:7.1f}M {dn:7.1f}M {((dn/do-1)*100 if do else 0):+5.0f}%   {o[1]/no/1e6:8.1f}M {x[1]/nn/1e6:8.1f}M   {o[2]/max(o[3],1)/1000:14.1f}s {x[2]/max(x[3],1)/1000:5.1f}s')
