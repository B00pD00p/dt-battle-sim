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
def hitomi(s): H(s, 'arachne')['hero'] = 'hitomi'
def erato(s): H(s, 'chiron')['hero'] = 'erato'
def lfirst(s):                                                   # Lilith's Overdrive first (block F's g30o--lilith-first)
    for slug, o in (('lilith', 0), ('kurumi-tokisaki', 1), ('artemis', 2)): H(s, slug)['order'] = o
CH = {'ares': ares, 'caesar2': caesar2, 'spimo': spimo, 'atanith': atanith, 'scout': scout,
      'hitomi': hitomi, 'erato': erato, 'lfirst': lfirst}
SETS = ['', 'ares', 'caesar2', 'ares+caesar2', 'ares+spimo', 'ares+atanith', 'ares+caesar2+spimo',
        'ares+caesar2+atanith', 'ares+caesar2+scout', 'ares+caesar2+spimo+scout']
# second batch (2026-12-10, after blocks D-F): combinations without Ares, and Lilith's Overdrive first on the leaders
SETS2 = ['', 'caesar2+lfirst', 'caesar2+hitomi', 'caesar2+erato', 'caesar2+atanith', 'caesar2+lfirst+erato',
         'ares+lfirst', 'ares+spimo+lfirst', 'hitomi+erato+lfirst']

def build(sets, out, prefix):
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith('.json'): os.remove(os.path.join(out, f))
    for s in sets:
        d = copy.deepcopy(base)
        for c in filter(None, s.split('+')): CH[c](d['side'])
        tid = prefix + (s or 'base')
        d['id'], d['name'] = tid, 'Green: ' + (s.replace('+', ' + ') or 'base')
        json.dump(d, open(os.path.join(out, tid + '.json'), 'w'), indent=1)
    print(len(sets), 'files in', out)

build(SETS, HERE, 's30--')
build(SETS2, os.path.join(HERE, '..', 'stack2'), 't30--')
