"""Round v40 (planned 2026-12-12): fresh-seed confirmation of round v39's leads.

Run from the repo root after `python3 -I tools/pack_results.py unpack`: python3 -I experiments/v40/make.py

- confirm-dark/: the Dark screen's top 4 leads (t >= 2) one at a time and together (analysis/screen_confirm.py), 8 seeds:
  Sealed Magic Bottle for Eye of Horus, Reflect + Shield Resistance inlay, Dreamcatcher for Sea God's Trident, Sage's
  Stone for Solomon's Ring. New team files, so every battle is new.
- confirm-ow/: the Otherworld screen's lead, Sage's Stone for Zeus's Thunder, and Dagda's Cauldron for it (--also), 8 seeds.
- swaps-now/, swaps-future/: copies of round v39's swap files with the same ids (base, Gaia for Pompey, Hypnos for
  Atanith; base, Urd / Drake / Catherine / D'Artagnan for Crassus), run to 6 seeds: seeds 2-5 are the fresh ones
  (seeds 0-1 repeat the screen's battles exactly and are left out of the confirmation numbers).
"""
import os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V39, HERE = os.path.join(ROOT, 'experiments/v39'), os.path.join(ROOT, 'experiments/v40')
run = lambda *a: subprocess.run([sys.executable, '-I', *a], cwd=ROOT, check=True)
run('analysis/screen_confirm.py', 'results/v39-screen-dark.jsonl', 'experiments/v39/screen-dark', 'experiments/v40/confirm-dark', '--top', '4', '--min-t', '2')
run('analysis/screen_confirm.py', 'results/v39-screen-ow.jsonl', 'experiments/v39/screen-ow', 'experiments/v40/confirm-ow', '--top', '1', '--min-t', '2',
    '--also', 'zeus-slot=zeuss_thunder>dagdas_cauldron')
for folder, ids in [('swaps-now', ['d39n--base', 'd39n--gaia-for-pompey', 'd39n--hypnos-for-atanith']),
                    ('swaps-future', ['d39f--base'] + [f'd39f--{c}-for-crassus' for c in ['urd', 'drake', 'catherine', 'dartagnan']])]:
    out = os.path.join(HERE, folder)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith('.json'): os.remove(os.path.join(out, f))
    for i in ids:
        shutil.copy(os.path.join(V39, folder, i + '.json'), out)
print({d: len([f for f in os.listdir(os.path.join(HERE, d)) if f.endswith('.json')]) for d in ['confirm-dark', 'confirm-ow', 'swaps-now', 'swaps-future']})
