// Checks that the engine speed patches don't change results: runs a scenario with and without them and compares
// every battle's full result. Usage: node sim/check_speedups.mjs [scenario.json] [seeds=3] [seconds=120]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const [, , file = 'scenarios/tohka-vs-kurumi.json', seeds = '3', seconds = '120'] = process.argv;
if (process.env.CHECK_CHILD) {
  const { startEngine } = await import('./engine_host.mjs');
  const { buildMatch, installHook } = await import('./scenario.mjs');
  const sc = JSON.parse(fs.readFileSync(file, 'utf8'));
  const eng = await startEngine(); installHook();
  const t = performance.now();
  const r = await eng.run(buildMatch(sc.base || sc), [...Array(+seeds).keys()], { maxFrames: Math.round(seconds * 25) });
  process.stdout.write(JSON.stringify({ ms: Math.round(performance.now() - t), r }));
} else {
  const me = fileURLToPath(import.meta.url);
  const run = extra => JSON.parse(execFileSync(process.execPath, [...process.execArgv, me, file, seeds, seconds], { env: { ...process.env, CHECK_CHILD: '1', ...extra }, maxBuffer: 1 << 28 }));
  const a = run({ DT_NO_SPEEDUPS: '1' }), b = run({});
  const same = JSON.stringify(a.r) === JSON.stringify(b.r);
  console.log(`unpatched ${a.ms} ms, patched ${b.ms} ms (${(a.ms / b.ms).toFixed(2)}x); results ${same ? 'identical' : 'DIFFER'}`);
  if (!same) process.exit(1);
}
