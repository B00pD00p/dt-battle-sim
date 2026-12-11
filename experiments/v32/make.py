"""Round v32: confirmation teams for round v31's screen leaders (analysis/screen_confirm.py).

Needs the v31 screen rows: python3 -I tools/pack_results.py unpack (restores results/v31-screen-*.jsonl).
Run from the repo root: python3 -I experiments/v32/make.py
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ALSO = {  # options the screen didn't rank top-5 but that lead in the sister screen or that the user asked about
    'poseidon': ['loki-armor=loki-crit-damage', 'faust-armor=faust-attack-speed'],
    'gullveig': ['loki-armor=loki-crit-damage', 'kotori-sub=kotori-guardian'],
}
for flex, also in ALSO.items():
    subprocess.run([sys.executable, '-I', 'analysis/screen_confirm.py', f'results/v31-screen-{flex}.jsonl',
                    f'experiments/v31/screen-{flex}', f'experiments/v32/confirm-{flex}', '--top', '5', '--also', *also],
                   check=True, cwd=ROOT)
