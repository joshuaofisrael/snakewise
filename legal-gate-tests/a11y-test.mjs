import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
function contentType(p){
  if(p.endsWith('.html')) return 'text/html; charset=utf-8';
  if(p.endsWith('.js')) return 'text/javascript; charset=utf-8';
  if(p.endsWith('.css')) return 'text/css; charset=utf-8';
  if(p.endsWith('.svg')) return 'image/svg+xml';
  return 'application/octet-stream';
}
const server = http.createServer((req,res)=>{
  let u = decodeURIComponent((req.url||'/').split('?')[0]);
  if(u.endsWith('/')) u += 'index.html';
  const fp = path.join(ROOT, u.replace(/^\//,''));
  if(!fp.startsWith(ROOT) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()){ res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, {'Content-Type': contentType(fp)});
  fs.createReadStream(fp).pipe(res);
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const port = server.address().port;
const base = `http://127.0.0.1:${port}`;
const pages = ['/', '/venomous-or-not.html', '/safety.html', '/privacy.html', '/games/lookalike-lab/'];
const browser = await chromium.launch();
const out = [];
for(const p of pages){
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto(base+p, {waitUntil:'domcontentloaded'});
  const results = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']).analyze();
  out.push({page:p, violations: results.violations.map(v=>({id:v.id, impact:v.impact, description:v.description, nodes:v.nodes.length, sample:v.nodes.slice(0,2).map(n=>n.target)})) , passes: results.passes.length});
  await context.close();
}
await browser.close(); server.close();
fs.writeFileSync(path.join(__dirname,'a11y-results.json'), JSON.stringify(out,null,2));
console.log(JSON.stringify(out,null,2));
