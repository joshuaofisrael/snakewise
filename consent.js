/* LEGAL_HOLD_TRACKING=true (animal site COPPA gate, 2027-01)
 * GA4 measurement ID G-1CZBLC5B5V and Cloudflare beacon token 94a41346ff174502afd7023a0a4c1c39
 * are retained for reversible restore but are NOT loaded while this hold is active.
 * AdSense remains detached (no adsbygoogle script; ads.txt left intact / empty).
 */
(function(){
  var HOLD = true; // LEGAL_HOLD_TRACKING
  var K = 'mtm-analytics-consent';
  var ACK = 'mtm-tracking-hold-ack';
  var G = 'G-1CZBLC5B5V'; // retained; not fetched while HOLD
  var BEACON = '94a41346ff174502afd7023a0a4c1c39'; // retained; not fetched while HOLD
  var d = document;
  window.swGA = G;
  window.swLegalHold = { tracking: HOLD, lookalikeLab: true, beaconToken: BEACON, gaId: G };

  function close(){ var b=d.getElementById('mtm-consent'); if(b)b.remove(); }
  function showHeldNotice(){
    if(d.getElementById('mtm-consent')) return;
    var b=d.createElement('div');
    b.id='mtm-consent';
    b.setAttribute('role','status');
    b.setAttribute('aria-label','Tracking disabled notice');
    b.style.cssText='position:fixed;left:8px;right:8px;bottom:8px;z-index:9999;max-width:560px;margin:0 auto;background:#1f2a1f;color:#fff;padding:10px 12px;border-radius:8px;font:14px/1.4 system-ui,sans-serif;box-shadow:0 2px 10px rgba(0,0,0,.3)';
    b.innerHTML='Nonessential analytics and ads are disabled on SnakeWise while child-directed classroom and game content is reviewed. <a href="/privacy.html#analytics" style="color:#cfe8a9">Privacy details</a> <button type="button" class="ok" style="margin-left:6px;padding:4px 10px">OK</button>';
    b.querySelector('.ok').onclick=function(){ try{localStorage.setItem(ACK,'1'); localStorage.setItem(K,'held-denied');}catch(e){} close(); };
    d.body.appendChild(b);
  }

  // Never load gtag/ads/beacon while held. Prior Accept is ignored.
  try { localStorage.setItem(K, 'held-denied'); } catch(e) {}
  if (typeof gtag === 'function') {
    try {
      gtag('consent','update',{
        ad_storage:'denied', analytics_storage:'denied',
        ad_user_data:'denied', ad_personalization:'denied'
      });
    } catch(e) {}
  }

  // GPC / Sec-GPC: treat as reject (already denied; no fetch).
  d.addEventListener('click', function(e){
    var t=e.target.closest && e.target.closest('[data-consent-open]');
    if(t){ e.preventDefault(); showHeldNotice(); }
  });

  var ack=null; try{ack=localStorage.getItem(ACK)}catch(e){}
  if(!ack){
    if(document.readyState==='loading') d.addEventListener('DOMContentLoaded', showHeldNotice);
    else showHeldNotice();
  }
})();
