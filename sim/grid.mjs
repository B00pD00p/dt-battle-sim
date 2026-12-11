// Artifact grid: artifacts are rectangles (sim/artifacts.json, from dtwiki) placed on the wyrm's grid pages
// (8x8, plus a 6x6 second page on near-max accounts). Exact backtracking packer.
import fs from 'node:fs';
import { catalog } from './catalog.mjs';

let _data;
export function artifactData() {
  if (!_data) _data = JSON.parse(fs.readFileSync(new URL('./artifacts.json', import.meta.url), 'utf8'));
  return _data;
}

export function sizeOf(art) {
  const c = catalog();
  const a = c.artifact(art);
  if (!a) throw new Error(`unknown artifact ${art}`);
  const s = artifactData().sizes[a.name];
  if (!s) throw new Error(`no size for artifact ${a.name}`);
  return s;
}

export function isGlobal(art) {
  const a = catalog().artifact(art);
  return !artifactData().notGlobal.includes(a?.name);
}

// Can these rectangles ([w, h]) be placed on the pages without overlap? rotate: allow 90-degree turns.
export function fits(rects, pages, { rotate = false } = {}) {
  const grids = pages.map(([w, h]) => ({ w, h, cells: new Uint8Array(w * h) }));
  const free = grids.reduce((n, g) => n + g.w * g.h, 0);
  if (rects.reduce((n, [w, h]) => n + w * h, 0) > free) return false;
  const order = rects.map((r, i) => i).sort((a, b) => rects[b][0] * rects[b][1] - rects[a][0] * rects[a][1]);
  const canPlace = (g, x, y, w, h) => {
    if (x + w > g.w || y + h > g.h) return false;
    for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) if (g.cells[j * g.w + i]) return false;
    return true;
  };
  const set = (g, x, y, w, h, v) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) g.cells[j * g.w + i] = v; };
  const place = k => {
    if (k === order.length) return true;
    const [w0, h0] = rects[order[k]];
    const shapes = rotate && w0 !== h0 ? [[w0, h0], [h0, w0]] : [[w0, h0]];
    for (const g of grids) for (const [w, h] of shapes) for (let y = 0; y + h <= g.h; y++) for (let x = 0; x + w <= g.w; x++) {
      if (!canPlace(g, x, y, w, h)) continue;
      set(g, x, y, w, h, 1);
      if (place(k + 1)) return true;
      set(g, x, y, w, h, 0);
    }
    return false;
  };
  return place(0);
}

// Default loadout for a tier: walk the candidates in order (the wyrm's own list first), keep each artifact that is
// owned (level > 0), allowed (global) and still fits.
// noCommons: skip quality-2 artifacts (Sisyphus Monolith, Wings of Icarus); user rule 2026-12-07, applied to the default
// packing from 2026-12-08 (before, teams without an explicit artifact list got one of them).
export function packLoadout(candidates, { pages, rotate = false, levelOf = () => 20, globalOnly = true, noCommons = true } = {}) {
  const out = [];
  for (const a of candidates) {
    if (levelOf(a) <= 0) continue;
    if (globalOnly && !isGlobal(a)) continue;
    if (noCommons && catalog().artifact(a)?.quality === 2) continue;
    if (out.includes(a)) continue;
    if (fits([...out, a].map(sizeOf), pages, { rotate })) out.push(a);
  }
  return out;
}
