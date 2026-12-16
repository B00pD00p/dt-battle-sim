"""Round v47 (planned 2026-12-15): wyrmspells for the user's teams.

User (2026-12-15): "let's setup a round to test alternative green spells for slots 2-4 (I mostly only care about
checking drain aura vs reflect for 2 and the options for 3, I have every confidence that wild advance will be best for
slot 4). Wyrmspell testing for the other teams could be good too if you want to throw in some quick ones."

Slots 3 and 4 use only the wyrm's own faction wyrmspells (user, 2026-12-13). Slot 2 (defense aura) tries the UR
Refuge auras (Drain, Physical Resistance, Magic Block; Vitality / Evasive Shield aren't in the live game). A defense
aura other than Reflect hosts Master Damage Reduction + Reflect in its two 30M sub-slots (the tier's Reflect hosts
Master Reduction + Drain), so Reflect isn't lost, just inlaid. One change per team; Green also gets Drain x roar.

- green/: the user's Green (base/green-user.json: Pompey 1, Lilith 3, Arachne 4, Poseidon 6 Overdrive off, Kurumi 7
  Red 1, Atanith 8; jade, Agility / Reflect / Invigorating Roar / Wild Advance). Slot 2 x3, slot 3 (Furious Roar UR,
  Cleansing Roar SSR) x2, Drain with each roar x2. Wild Advance not challenged (user).
- dark/: the user's Dark (v39/base/dark39-user.json). Slot 2 only: round v42 already ran every Dark roar x special.
- ow/: the user's Otherworld, Lupin version (v39/base/ow39-lupin.json). Slot 2 x3, every other Otherworld roar (4) and
  special (5).
- blue/: the user's Blue Tohka (v34/accounts/acct-blue--base.json). Slot 2 x3, every other Arcane roar (2) and
  special (3).

    python3 -I experiments/v47/make.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'experiments/v47')
AGILITY = ['brutality_aura', 'crit_aura', 'swiftstorm_aura', 'master_damage_boost_aura']  # the 30M tier's
TEAMS = {
    'green': ('g47', 'experiments/v47/base/green-user.json',
              ['furious_roar', 'cleansing_roar'], [], True),
    'dark': ('d47', 'experiments/v39/base/dark39-user.json', [], [], False),
    'ow': ('o47', 'experiments/v39/base/ow39-lupin.json',
           ['reincarnation_roar', 'boneclad_roar', 'soulbound_roar', 'soul_siphon_roar'],
           ['graveyard_guardian', 'whisper_of_the_deathless', 'shieldborn_rebirth', 'wither', 'deathrattle_resonance'], False),
    'blue': ('b47', 'experiments/v34/accounts/acct-blue--base.json',
             ['arcane_roar', 'blessed_roar'], ['arcane_frenzy', 'arcane_blessing', 'arcane_legacy'], False),
}
AURAS = ['drain_aura', 'physical_resistance_aura', 'magic_block_aura']

n = 0
for folder, (prefix, src, roars, specials, combos) in TEAMS.items():
    out = os.path.join(HERE, folder)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    base = json.load(open(os.path.join(ROOT, src)))['side']
    assert base['wyrm']['spells'][1] == 'reflect_aura', src

    def write(name, aura=None, roar=None, special=None, note=''):
        global n
        s = copy.deepcopy(base)
        sp = s['wyrm']['spells']
        if aura:
            sp[1] = aura
            s.setdefault('account', {})['subSpells'] = {
                'agility_aura': AGILITY, aura: ['master_damage_reduction_aura', 'reflect_aura']}
        if roar:
            sp[2] = roar
        if special:
            sp[3] = special
        tid = f'{prefix}--{name}'
        with open(os.path.join(out, tid + '.json'), 'w') as f:
            json.dump({'id': tid, 'base': prefix, 'name': tid,
                       'notes': f'{src}; wyrmspells {", ".join(sp)}. {note}'.strip(), 'side': s}, f, indent=1)
            f.write('\n')
        n += 1

    write('base', note='Unchanged.')
    for a in AURAS:
        write(a.replace('_aura', ''), aura=a, note='Defense aura swap; Master Reduction + Reflect inlaid.')
    for r in roars:
        write(r, roar=r, note='Slot 3 swap.')
    for sp_ in specials:
        write(sp_, special=sp_, note='Slot 4 swap.')
    if combos:
        for r in roars:
            write(f'drain+{r}', aura='drain_aura', roar=r, note='Drain and the roar together.')
print(n, 'teams')
