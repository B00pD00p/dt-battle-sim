#!/usr/bin/env python3
"""Round v30 stack check (cloud, 2026-12-10): stack the leaders of blocks A-C and G against the new Blue Tohka.
Run: python3 -I experiments/v30/stack/make.py  (writes experiments/v30/stack/*.json from form/g30f--base.json)"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, '..', 'form', 'g30f--base.json')))

def H(side, slug):
    return next(h for h in side['heroes'] if h['hero'] == slug)

def ares(s): H(s, 'arachne')['hero'] = 'ares'                     # Ares into Arachne's slot 4 and Overdrive order
def caesar2(s): H(s, 'caesar')['pos'] = 2                          # Caesar front middle -> front bottom (slot 2 is empty)
def spimo(s): H(s, 'chiron')['hero'] = 'spimo'
def atanith(s): H(s, 'chiron')['hero'] = 'atanith'
def scout(s): H(s, 'kurumi-tokisaki')['subclass'] = 'Scout'
CH = {'ares': ares, 'caesar2': caesar2, 'spimo': spimo, 'atanith': atanith, 'scout': scout}
SETS = ['', 'ares', 'caesar2', 'ares+caesar2', 'ares+spimo', 'ares+atanith', 'ares+caesar2+spimo',
        'ares+caesar2+atanith', 'ares+caesar2+scout', 'ares+caesar2+spimo+scout']
for f in os.listdir(HERE):
    if f.endswith('.json'): os.remove(os.path.join(HERE, f))
for s in SETS:
    d = copy.deepcopy(base)
    for c in filter(None, s.split('+')): CH[c](d['side'])
    tid = 's30--' + (s or 'base')
    d['id'], d['name'] = tid, 'Green: ' + (s.replace('+', ' + ') or 'base')
    json.dump(d, open(os.path.join(HERE, tid + '.json'), 'w'), indent=1)
print(len(SETS), 'files')
