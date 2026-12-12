"""Round v35 (planned 2026-12-11): the user's future teams against the TW field.

User request: "How weak will the Otherworld team be once the Asmo and Loki NPs come out? What about the Dark team with
Gaia and Hypnos? You can compare to TW teams since these are in the future."

Run from the repo root: python3 -I experiments/v35/make.py   (writes teams/)

Teams (global sides; `"npOut": true` on a hero treats that hero's NP as released on global, sim/scenario.mjs):
- ow35--base: the user's Otherworld with Lupin (round v34's base: Kotori, Asmodeus, Faust, Spimo, Lupin, Loki).
- ow35--asmo-np / --loki-np / --both-np: Asmodeus's (Original Sin Blind Box: Lust) and / or Loki's (Horned Helm of
  Trickery) NP out, with the Divinity that owning an NP gives.
- ow35--hera-for-loki and ow35--hera-for-loki-asmo-np: round v34's best TW swap, without and with Asmodeus's NP
  (does Hera still beat Loki once Loki has his NP?).
- dark35--now (Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon) and dark35--future (Gaia for Pompey, Hypnos for
  Atanith; their own NPs on, as on TW).
- green35--kurumi (Pompey, Lilith, Arachne, Kurumi, Poseidon, Chiron) and blue35--base (the field Blue Tohka), the rest
  of the account, for reference.
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'experiments/v35/teams')


def load(p):
    return json.load(open(os.path.join(ROOT, p)))['side']


def write(tid, side, note):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, tid + '.json'), 'w') as f:
        json.dump({'id': tid, 'base': tid.split('--')[0], 'name': tid, 'notes': note, 'side': side}, f, indent=1)
        f.write('\n')


def np_out(side, *heroes):
    s = copy.deepcopy(side)
    for h in s['heroes']:
        if h['hero'] in heroes:
            h['npOut'] = True
    return s


for f in os.listdir(OUT) if os.path.isdir(OUT) else []:
    if f.endswith('.json'):
        os.remove(os.path.join(OUT, f))

ow = load('experiments/v34/ow-swaps/ow34--base.json')
write('ow35--base', copy.deepcopy(ow), "User's Otherworld with Lupin (round v34 base); Asmodeus's and Loki's NPs off, as on global today.")
write('ow35--asmo-np', np_out(ow, 'asmodeus'), "Asmodeus's NP out.")
write('ow35--loki-np', np_out(ow, 'loki'), "Loki's NP out.")
write('ow35--both-np', np_out(ow, 'asmodeus', 'loki'), "Asmodeus's and Loki's NPs out.")
hera = load('experiments/v34/ow-swaps/ow34--hera-for-loki.json')
write('ow35--hera-for-loki', copy.deepcopy(hera), 'Hera for Loki (round v34: +0.42 against the global field).')
write('ow35--hera-for-loki-asmo-np', np_out(hera, 'asmodeus'), "Hera for Loki, Asmodeus's NP out.")
write('dark35--now', load('experiments/v34/accounts/acct-dark--user.json'), "User's planned Dark: Pompey, Crassus, Arachne, Lilith, Atanith, Poseidon.")
write('dark35--future', load('experiments/v34/accounts/acct-dark--future.json'), "User's Dark with Gaia for Pompey and Hypnos for Atanith.")
write('green35--kurumi', load('experiments/v34/accounts/acct-green--poseidon-for-artemis.json'), 'Green Kurumi from the user\'s units: Pompey, Lilith, Arachne, Kurumi, Poseidon, Chiron.')
write('blue35--base', load('experiments/v34/accounts/acct-blue--base.json'), 'Blue Tohka as in the field (Tohka slot 4, Azure Dragon slot 0).')
print(len(os.listdir(OUT)), 'teams in', OUT)
