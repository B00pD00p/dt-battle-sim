# Round v45: Green Kurumi from the user's roster (30M)

User (2026-12-15): no Caesar, Athena, Prometheus or Dvalin, and no EX units beyond those he named; "try different team
comps". Generator: `make.py` (its docstring has the choices).

Base: Green with Poseidon, Kurumi Red 1: Pompey 1, Lilith 3, Arachne 4, Poseidon 6, Kurumi 7, Chiron 8; jade, Invigorating
Roar + Wild Advance; Overdrive order Kurumi, Poseidon, Lilith, Chiron, Pompey, Arachne. 26 one-change variants:

| Slot | Tried |
|---|---|
| Tank (Pompey, 1) | Heidren, Drasill, Oberonnie |
| Flex (Poseidon, 6) | Atanith, Crassus, Jing, Himiko, Huginn & Muninn, Talos, Tamamo, Nanalie, Caligula, Titania |
| Flex as a warrior (slot 5) | Hitomi, Asteros, Marylis, Siegfried, Tyrfing |
| Flex as a second tank (slot 0) | Heidren |
| Lilith (3) | Pan Junbao, White Tiger |
| Arachne (4) | Talos, Tamamo |
| Chiron (8) | Caligula, Titania, Atanith |

New units run at the tier's default (Diamond, Divinity 1, site builds); Kurumi stays Red 1. 6 seeds, global field
(`experiments/v31/field`) and TW field: 4,212 battles, about 30 minutes on the PC.

Read-out: `python3 -I analysis/paired.py global=results/v45-green-global.jsonl tw=results/v45-green-tw.jsonl --units --md`
(6 seeds: leads; the best ones get fresh seeds and a combined team next).
