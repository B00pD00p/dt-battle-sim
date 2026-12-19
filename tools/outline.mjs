#!/usr/bin/env node
// Read the big docs a section at a time instead of whole (Node only, no Python needed).
//
//   node tools/outline.mjs docs/mechanics-notes.md            headings: line, ~tokens, title
//   node tools/outline.mjs docs/*.md                          several files
//   node tools/outline.mjs docs/mechanics-notes.md -s kurumi  print every section whose heading matches
//   node tools/outline.mjs docs/findings.md -s "setup used" -s "current state"
//
// A section runs from its heading to the next heading of the same or a higher level,
// so "Unit notes" prints all unit subsections, "Kurumi" only hers.
// ~tokens is characters / 3.5 (the docs are dense with ids and numbers).
import { readFileSync } from "node:fs";

const files = [];
const wanted = [];
const args = process.argv.slice(2);
for (let i = 0; i < args.length; i++) {
  if (args[i] === "-s" || args[i] === "--section") wanted.push(String(args[++i] ?? "").toLowerCase());
  else files.push(args[i]);
}
if (!files.length) {
  console.error('usage: node tools/outline.mjs FILE... [-s "heading text"]...');
  process.exit(2);
}

function sections(lines) {
  const heads = [];
  let fence = false;
  lines.forEach((line, i) => {
    if (line.startsWith("```")) fence = !fence;
    if (fence) return;
    const m = /^(#{1,6})\s+(.*)$/.exec(line);
    if (m) heads.push({ start: i, level: m[1].length, title: m[2].trim() });
  });
  return heads.map((h, k) => {
    let end = lines.length;
    for (let j = k + 1; j < heads.length; j++) if (heads[j].level <= h.level) { end = heads[j].start; break; }
    const next = k + 1 < heads.length ? heads[k + 1].start : lines.length;
    return { ...h, end, next };
  });
}

const kTok = (ls) => (ls.reduce((a, l) => a + l.length + 1, 0) / 3.5 / 1000).toFixed(1);

for (const path of files) {
  const lines = readFileSync(path, "utf8").split("\n");
  const secs = sections(lines);
  if (!wanted.length) {
    console.log(`== ${path}  (${lines.length} lines, ~${kTok(lines)}k tokens)`);
    for (const s of secs)
      console.log(`${String(s.start + 1).padStart(6)} ${kTok(lines.slice(s.start, s.next)).padStart(5)}k  ${"  ".repeat(s.level - 1)}${s.title.slice(0, 110)}`);
    continue;
  }
  const hits = secs.filter((s) => wanted.some((w) => s.title.toLowerCase().includes(w)));
  if (!hits.length) { console.error(`== ${path}: no heading matches ${JSON.stringify(wanted)}`); continue; }
  const printed = [];
  for (const s of hits) {
    if (printed.some((p) => p.start <= s.start && s.start < p.end)) continue; // inside a printed parent
    printed.push(s);
    console.log(`== ${path}:${s.start + 1}-${s.end}`);
    console.log(lines.slice(s.start, s.end).join("\n").trimEnd() + "\n");
  }
}
