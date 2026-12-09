import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import fs from 'fs';
const frames = fs.readFileSync('/tmp/bad.txt', 'utf8').trim().split(/\s+/).map(Number);
const serveUrl = await bundle({entryPoint: './src/index.ts'});
const browser = await openBrowser('chrome', {browserExecutable: '/usr/bin/google-chrome', chromiumOptions: {gl: 'swangle'}});
const comp = await selectComposition({serveUrl, id: 'ToonShip', puppeteerInstance: browser});
for (const f of frames) {
  const out = `/home/claude/work/047/ship/${String(f + 1).padStart(4, '0')}.png`;
  await renderStill({composition: comp, serveUrl, frame: f, output: out, puppeteerInstance: browser});
  console.log('ok', f);
}
await browser.close({silent: true});
