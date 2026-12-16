// Lilith in Crit Resist armor (set 203, pieces 160007-460007) in place of her default Haste armor, weapon and accessory
// kept, in the ruins teams that have her. Run: node experiments/lilith-cr/make.mjs
import fs from 'node:fs';
import { catalog } from '../../sim/catalog.mjs';
const cat = await catalog();
const def = cat.hero('lilith').gear;
for (const t of ['dark', 'green-poseidon', 'green-artemis']) {
  const team = JSON.parse(fs.readFileSync(`experiments/ruins/teams/${t}.json`, 'utf8'));
  const h = team.side.heroes.find(h => h.hero === 'lilith');
  h.gear = [160007, 260007, 360007, 460007, ...(h.gear || def).slice(4)];
  team.name = `${t}-lilith-cr`;
  team.notes = `${team.notes} Lilith in 4 Crit Resist armor pieces (set 203) instead of Haste.`;
  fs.writeFileSync(`experiments/lilith-cr/teams/${team.name}.json`, JSON.stringify(team, null, 1));
  console.log(team.name, JSON.stringify(h));
}
