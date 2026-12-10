"""Mechanics as tests, data part (testing plan item 4): every number below is one docs/mechanics-notes.md relies on,
read back from the game data. Run after the site ships new data or a new engine chunk; a failure means a documented
mechanic changed (or was written down wrong), so the note and any finding built on it need a look.

Usage: python3 -I tools/mechtests.py [--core local/data/core.json]
The engine-behaviour part is sim/mechtests.mjs.
"""
import argparse, base64, json, os, re, struct, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(core):
    T = json.load(open(core))['tables']
    cache = {}

    def tab(name):
        if name not in cache:
            t = T[name]; cache[name] = {r[t['cols'].index('id')]: dict(zip(t['cols'], r)) for r in t['rows']} if 'id' in t['cols'] else None
        return cache[name]
    return tab


def ints(v):
    raw = base64.b64decode(v); n = struct.unpack('<i', raw[:4])[0]
    return list(struct.unpack(f'<{n}i', raw[4:4 + 4 * n])) if len(raw) == 4 + 4 * n else None


def text(v):
    raw = base64.b64decode(v); return raw[8:].decode('utf8', 'replace') if len(raw) > 8 else ''


def tests(tab, engine_src):
    t = []
    def check(name, ref, got, want):
        t.append((name, ref, got == want, got, want))
    bf, ask, prop = tab('BuffFactor'), tab('ASkill'), tab('Prop')
    check('Kurumi Time-Eating Castle damage reduction', 'Unit notes, Kurumi', bf[56112401]['factor_param'], '901;100')
    check('Kurumi talent buffs +20 / +10 Damage Reduction', 'Unit notes, Kurumi', (bf.get(561112301, {}).get('factor_param'), bf.get(561112302, {}).get('factor_param')), ('901;20', '901;10'))
    check('Arachne Overdrive cost', 'Unit notes, Arachne', ask[66102001]['cost'], 12)
    check('Arachne Overdrive cooldown (ms)', 'Unit notes, Arachne', ints(ask[66102001]['__BIN__cd_duration']), [3000])
    check('Arachne free-Overdrive buff', 'Unit notes, Arachne', bf[66102302]['factor_param'], '80;-99')
    check('Tohka / Kurumi Overdrive base cost', 'Overdrive cost', (ask[46142001]['cost'], ask[56112001]['cost']), (3, 3))
    check('Pool A caps 1,500 (Crit, Crit Resist, Dodge, Accuracy, Block, Break)', 'Crit pools',
          [prop[i]['Limit'] for i in (601, 602, 611, 612, 621, 622)], [1500] * 6)
    check('Crit Damage A cap 150', 'Crit pools', prop[603]['Limit'], 150)
    check('Team energy max 20, start 0 (arena copy 10)', 'Team energy', (tab('CopyModel')[10]['TeamPower'], tab('CopyModel')[10]['InitialTeamPower']), (20, 0))
    haste = [r['Value'] for r in tab('BattleConstAttr').values() if r['Attr'] == 730]
    check('Haste base value 100', 'Cooldowns and Haste', haste, [100])
    hs = tab('HeroesStar')
    check('StarMag: star 13 (Red 1) 1.64, star 19 (Diamond) 2.12', 'Stats / Round v26', (hs[13]['StarMag'], hs[19]['StarMag']), (1.64, 2.12))
    hsk, bsk, trig = tab('HeroesSkill'), tab('BattleSkill'), tab('BuffTrigger')
    def tier(hero, star):
        return set(ints(bsk[hsk[hero * 100 + star]['TalentSkill']]['__BIN__pskill_id']))
    check('Tohka talent L7 (PSkill 46141008) only from star 19', 'Unit notes, Tohka; Round v26',
          (46141008 in tier(4614, 18), 46141008 in tier(4614, 19), tier(4614, 19) - tier(4614, 18)), (False, True, {46141008}))
    check('Kurumi talent L7 (PSkill 561113001) only from star 19', 'Unit notes, Kurumi; Round v26',
          (561113001 in tier(5611, 18), tier(5611, 19) - tier(5611, 18)), (False, {561113001}))
    check('Kurumi talent from star 9 (PSkill 561111001, kept at Red 1) = Bonus Damage +0.5 x Attack Speed %', 'Unit notes, Kurumi',
          (561111001 in tier(5611, 12), trig[561113401]['prop_id'], trig[561113401]['formula']), (True, 801, '(S.P_151>0)?(0.5*S.P_151):(0)'))
    ua, uc = tab('UniversalAction'), tab('UniversalCondition')
    check('Kurumi talent L7 = +50 Attack Speed when her cheat death fires (marker 561111201 gates action 56111204)', 'Unit notes, Kurumi',
          (ua[56111204]['action_param_id'], ua[56111204]['action_param'], uc[int(ua[56111204]['condition'])]['func'],
           tab('PSkill')[56111002]['trigger_event']), (151, '50', 'S.Buff_N_561111201>=1', 27))
    check('Wyrm starting energy (PprMax): blue 5, gold 2, green 3, black 3', 'Team energy',
          [tab('Myths')[i]['PprMax'] for i in (8503, 8504, 8502, 8506)], [5, 2, 3, 3])
    check('Star Crystal Bow rank 1 = Crit B +400', 'Crit pools', text(bsk[97031]['__BIN__attribute']), '605_400')
    sanct = {int(x) for x in bf[26032401]['factor_param'].split(',')}
    check('Ophelia Sanctuary: blocks tags 4 / 8 / 15 / 25 / 29 / 30 and the stat debuffs 202, 206-218 (even); not 204 (Max HP -30%, '
          'a plain debuff), Healing Down 226 or Heal Block 230', 'Simulator input facts',
          ({4, 8, 15, 25, 29, 30} <= sanct, {202, 206, 208, 210, 212, 214, 216, 218} <= sanct, bool({204, 226, 230} & sanct)), (True, True, False))
    m = re.search(r'LogicInterval\D{0,20}(\d+)', engine_src)
    check('Logic frame 40 ms', 'Engine basics', m and int(m.group(1)), 40)
    return t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--core', default=os.path.join(HERE, 'local', 'data', 'core.json'))
    o = ap.parse_args()
    eng = os.path.join(HERE, 'local', 'engine.pretty.js')
    src = open(eng, encoding='utf8', errors='replace').read() if os.path.exists(eng) else ''
    res = tests(load(o.core), src)
    bad = 0
    for name, ref, ok, got, want in res:
        bad += not ok
        print(f'{"ok  " if ok else "FAIL"} {name}  [{ref}]' + ('' if ok else f'\n     data: {got!r}\n     notes: {want!r}'))
    print(f'\n{len(res) - bad} of {len(res)} documented values match the data')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
