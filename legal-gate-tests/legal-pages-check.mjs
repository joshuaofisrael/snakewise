import { chromium } from 'playwright';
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
const pages = ['/privacy.html','/terms.html','/disclaimer.html','/about.html','/contact.html','/editorial-policy.html','/credits/','/image-policy/'];
const browser = await chromium.launch();
const page = await browser.newPage();
const rows = [];
for(const p of pages){
  const resp = await page.goto(base+p, {waitUntil:'domcontentloaded'});
  const status = resp ? resp.status() : 0;
  const title = await page.title();
  const hasLLC = await page.locator('text=Joshua Israel Ventures LLC').count();
  const hasContact = await page.locator('a[href*="contact"], a[href^="mailto:"]').count();
  const broken = [];
  const hrefs = await page.$$eval('main a[href], footer a[href]', as=>as.map(a=>a.getAttribute('href')).filter(Boolean));
  for(const h of hrefs){
    if(h.startsWith('mailto:') || h.startsWith('tel:') || h.startsWith('http') || h.startsWith('#')) continue;
    const u = new URL(h, base+p);
    const r = await page.request.get(u.toString());
    if(r.status()>=400) broken.push({h, status:r.status()});
  }
  rows.push({page:p, status, title, namesLLC: hasLLC>0, contactPresent: hasContact>0, brokenInternalLinks: broken});
}
await browser.close(); server.close();
fs.writeFileSync(path.join(__dirname,'legal-pages-results.json'), JSON.stringify(rows,null,2));
console.log(JSON.stringify(rows,null,2));
