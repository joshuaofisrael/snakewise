import { chromium } from 'playwright';
import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const TRACK_RE = /googletagmanager|google-analytics|gtag\/js|pagead2|adsbygoogle|doubleclick|fundingchoices|googleads|cloudflareinsights|beacon\.min\.js/i;

function contentType(p){
  if(p.endsWith('.html')) return 'text/html; charset=utf-8';
  if(p.endsWith('.js')) return 'text/javascript; charset=utf-8';
  if(p.endsWith('.css')) return 'text/css; charset=utf-8';
  if(p.endsWith('.svg')) return 'image/svg+xml';
  if(p.endsWith('.png')) return 'image/png';
  if(p.endsWith('.webp')) return 'image/webp';
  if(p.endsWith('.xml')) return 'application/xml';
  if(p.endsWith('.txt')) return 'text/plain';
  return 'application/octet-stream';
}

function startLocal(){
  const server = http.createServer((req,res)=>{
    let u = decodeURIComponent((req.url||'/').split('?')[0]);
    if(u.endsWith('/')) u += 'index.html';
    const fp = path.join(ROOT, u.replace(/^\//,''));
    if(!fp.startsWith(ROOT) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()){
      res.writeHead(404); res.end('not found'); return;
    }
    res.writeHead(200, {'Content-Type': contentType(fp)});
    fs.createReadStream(fp).pipe(res);
  });
  return new Promise(resolve=>server.listen(0,'127.0.0.1',()=>resolve(server)));
}

async function runScenario(browser, base, label, locale, timezoneId, extraHeaders={}){
  const context = await browser.newContext({
    locale, timezoneId, extraHTTPHeaders: extraHeaders
  });
  const page = await context.newPage();
  const hits = [];
  page.on('request', req=>{
    const url = req.url();
    if(TRACK_RE.test(url)) hits.push(url);
  });
  const record = async (phase)=>{
    await page.waitForTimeout(1500);
    const cookies = await context.cookies();
    const ls = await page.evaluate(()=>{
      const o={}; for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i); o[k]=localStorage.getItem(k);} return o;
    });
    const phaseHits = hits.splice(0, hits.length);
    return {phase, trackingRequests: phaseHits, cookies: cookies.map(c=>c.name+ '=' +c.domain), localStorage: ls};
  };
  await page.goto(base + '/', {waitUntil:'domcontentloaded', timeout:60000});
  const before = await record('1_first_load_before_interaction');
  // Attempt Reject / OK if present
  const ok = page.locator('#mtm-consent button.ok, #mtm-consent button.rej, #mtm-consent button');
  if(await ok.count()){ await ok.first().click().catch(()=>{}); }
  const afterReject = await record('2_after_reject_or_ok');
  // Withdraw via cookie settings
  await page.locator('[data-consent-open]').first().click().catch(()=>{});
  await page.waitForTimeout(500);
  if(await ok.count()){ await ok.first().click().catch(()=>{}); }
  const afterWithdraw = await record('3_after_withdraw_cookie_settings');
  // Try Accept if any Accept button exists (should not enable tracking under hold)
  const acc = page.locator('#mtm-consent button.acc, button:has-text("Accept")');
  if(await acc.count()){ await acc.first().click().catch(()=>{}); }
  else {
    // simulate old accept value then reload
    await page.evaluate(()=>{ try{localStorage.setItem('mtm-analytics-consent','granted')}catch(e){} });
    await page.reload({waitUntil:'domcontentloaded'});
  }
  const afterAccept = await record('4_after_accept_attempt');
  await context.close();
  return {label, locale, timezoneId, extraHeaders, before, afterReject, afterWithdraw, afterAccept};
}

const server = await startLocal();
const port = server.address().port;
const localBase = `http://127.0.0.1:${port}`;
const browser = await chromium.launch();
const results = [];
try {
  results.push(await runScenario(browser, localBase, 'local-US', 'en-US', 'America/New_York'));
  results.push(await runScenario(browser, localBase, 'local-EEA-like', 'de-DE', 'Europe/Berlin'));
  results.push(await runScenario(browser, localBase, 'local-US-GPC', 'en-US', 'America/New_York', {'Sec-GPC':'1'}));
  // Live domain
  results.push(await runScenario(browser, 'https://snakewise.org', 'live-US', 'en-US', 'America/New_York'));
  results.push(await runScenario(browser, 'https://snakewise.org', 'live-EEA-like', 'de-DE', 'Europe/Berlin'));
  results.push(await runScenario(browser, 'https://snakewise.org', 'live-US-GPC', 'en-US', 'America/New_York', {'Sec-GPC':'1'}));
} finally {
  await browser.close();
  server.close();
}

const summary = results.map(r=>{
  const phases = [r.before,r.afterReject,r.afterWithdraw,r.afterAccept];
  const allTrack = phases.flatMap(p=>p.trackingRequests);
  return {
    label:r.label, locale:r.locale, timezoneId:r.timezoneId, headers:r.extraHeaders,
    nonessentialTrackingRequestCount: allTrack.length,
    trackingSamples: allTrack.slice(0,10),
    phases: phases.map(p=>({phase:p.phase, trackingCount:p.trackingRequests.length, cookies:p.cookies, localStorage:p.localStorage}))
  };
});
const out = {
  note: 'Real geo-IP cannot be simulated; EEA-like is locale/timezone only. Google Fonts requests are first-party font delivery, not counted as ad/analytics nonessential under this test filter.',
  branchTarget: 'zero nonessential tracking/ad requests on local branch under LEGAL_HOLD_TRACKING',
  summary
};
fs.writeFileSync(path.join(__dirname,'consent-test-results.json'), JSON.stringify(out,null,2));
console.log(JSON.stringify(out,null,2));
