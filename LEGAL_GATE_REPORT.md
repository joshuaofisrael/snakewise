# LEGAL GATE REPORT — snakewise.org (2027-01)

Branch: `legal-gate-2027-01`  
Operator: Joshua Israel Ventures LLC  
Scope: conservative legal-risk remediation; **no claim of zero risk or legal compliance**.  
Deploy: **not performed** (draft PR only).

## Overlapping open PRs (do not merge this gate blindly with them)

| PR | Title | Overlap note |
|----|-------|--------------|
| **#22** (pending) | Rebrand SnakeWise as species + state lookup | Large IA rebrand; adds species/state pages with **venom status** fact tables. Would reintroduce field-usable venom labels unless restacked after this gate. Analytics/ads left alone on that PR. |
| #21 | Deepen thin snake guides… | Content expansion; may conflict on blog/species copy. |
| #20 | AdSense readiness long guides | Conflicts with this gate’s AdSense disable. |
| #19 | Load GA4 with Consent Mode v2 | Conflicts with this gate’s tracking hold (animal-site disable). |
| #18 | Content quality fixes | Lower conflict risk; review on merge order. |

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved / owner |
|--------|-----------|----------------|----------|------------------|----------|--------------|--------------------|
| snakewise.org | https://snakewise.org/venomous-or-not.html | Status column used green **Harmless** / red **Venomous** visual labels as identification verdicts | P0 | Live+repo: `td class="h">Harmless`, `td class="v">Venomous`; FAQ called UK snakes “harmless” | Removed Status column and verdict cells; fail-closed field rule (don’t handle/approach; treat unknown as dangerous; don’t rely on visual ID; US bite: 911 + Poison Control 1-800-222-1222); FAQ/JSON-LD rewritten | Local page serves fail-closed copy; live still has old Harmless/Venomous labels until deploy | Live still serves old page until Joshua deploys; qualified herpetologist/vet review of remaining feature notes — **qualified engineer/vet review** |
| snakewise.org | https://snakewise.org/games/lookalike-lab/ | Interactive quiz forced venomous/harmless verdicts usable in the field | P0 | Live+repo quiz buttons `Venomous`/`Harmless` and fact cards `b.h>harmless` | `LEGAL_HOLD_LOOKALIKE_LAB=true`: hold page at same URL (200, not 404); original copied to `_legal_hold/lookalike-lab/` | Hold page local 200; axe clean | Restore only after safety review — **counsel + qualified reviewer**; Joshua |
| snakewise.org | https://snakewise.org/species.html | Table cells “Harmless” / “Harmless burrower” / “Constrictor (harmless)” | P0 | Repo species comparison table | Replaced with non-verdict wording + field rule note | Grep: no `>Harmless<` status cells remain | Broader species/blog prose may still discuss venom academically — monitor |
| snakewise.org | https://snakewise.org/safety.html | Bite guidance lacked explicit US 911 + 1-800-222-1222 | P0 | Prior “call emergency services or poison control” only | Fail-closed banner + explicit 911 and Poison Control numbers | Present in local HTML | Non-US emergency routing remains generic — acceptable; not medical advice |
| snakewise.org | sitewide scripts | GA4 `G-1CZBLC5B5V` + Cloudflare beacon loaded; privacy claimed opt-in GA + AdSense while child-directed games/teachers exist | P0 | Live: gtag + beacon on first load; `consent.js` could grant analytics; `/games/`, `/teachers/` K-12 | `LEGAL_HOLD_TRACKING=true`: beacon not fetched; consent.js never loads gtag/ads; Consent Mode denied for ad_storage/analytics_storage/ad_user_data/ad_personalization; IDs retained in comments/config; ads.txt untouched/empty; privacy documents child-directed portions and disabled tracking/ads; no child ID collection for analytics/ads | **Local consent test: 0 nonessential tracking/ad requests** before interaction, after OK/reject, after Cookie settings, after Accept attempt, US + EEA-like locale, and Sec-GPC:1. **Live still loads GA4+beacon** (not deployed) | Deploy required for live fix — **Joshua**; COPPA classification / certified CMP if ads return — **counsel**; Google Fonts still requested (disclosed) |
| snakewise.org | https://snakewise.org/privacy.html | Policy described opt-in GA4 and active AdSense; weak child-directed documentation | P0 | Prior analytics/advertising/children sections | Updated 2027-01-01: tracking/ads disabled; COPPA gate section lists `/games/` and `/teachers/` | Legal-pages check 200; internal links OK | Not a compliance certification — **counsel** |
| snakewise.org | photo assets under `/img/photos/` and `/img/ai/` | Need asset-level licence manifest (attribution ≠ permission) | P0/P1 | `/credits/` lists CC BY/CC0/PDM; `img/ai/licence-record.json` | Added `license-manifest.csv`; spot-checked Rough Green Snake Commons → CC BY 2.0 on 2027-01-01 | Manifest committed | AI tool ToS / training-data rights unverified; Public Domain Mark ≠ license — **counsel**; remaining Commons files not each re-fetched live (light requests) |
| snakewise.org | /privacy /terms /disclaimer /about /contact /editorial-policy /credits /image-policy | Legal inventory | P1 | Automated legal-pages check | No broken internal links on checked pages; privacy/terms/disclaimer name Joshua Israel Ventures LLC | See `legal-gate-tests/legal-pages-results.json` | about/contact/editorial-policy/credits/image-policy body text did not match “Joshua Israel Ventures LLC” string in automation — operator naming consistency — **Joshua** |
| snakewise.org | / , /venomous-or-not.html , /safety.html | WCAG automated target | P1 | axe-core Playwright | **no finding** (0 violations) on `/`, `/venomous-or-not.html`, `/safety.html`, `/privacy.html`, `/games/lookalike-lab/` for wcag2a/aa + 2.1/2.2 aa tags | Automation ≠ conformance guarantee | Manual keyboard/screenreader pass — **Joshua** |
| snakewise.org | live vs repo | Live Cloudflare Pages may differ | monitor | Live still has Harmless labels + loads GA4/beacon | Repo-side fixes ready; recorded live-ahead behavior | Consent live run documents pre-deploy tracking | Deploy approval — **Joshua** (never by this agent) |
| snakewise.org | paid checkout / TaxDeedPack / CoasterMap-type scrapes | N/A to this repo | no finding | No order flow, no RCDB/CruiseMapper/F1 datasets in tree | Left alone | — | — |
| snakewise.org | AdSense script in pages | Detached slots already hidden | no finding (post-fix) | No `adsbygoogle` fetch on local branch | Hold keeps ads disabled | Local consent filter: 0 ads requests | Re-enable path needs CMP — **Joshua/counsel** |

## Tests actually run

1. **Local static serve** of branch files (Python/Node http) — not a Cloudflare deploy.
2. **Consent test** (`legal-gate-tests/consent-test.mjs`): Playwright fresh contexts; US (`en-US`, `America/New_York`) and EEA-like (`de-DE`, `Europe/Berlin`; **real geo-IP cannot be simulated**); phases before interaction / after reject-or-OK / after Cookie settings withdraw / after Accept attempt; plus `Sec-GPC: 1`.  
   - Branch local: **0** googletagmanager / google-analytics / pagead2 / adsbygoogle / doubleclick / fundingchoices / cloudflareinsights requests across all phases.  
   - Live snakewise.org: still requests gtag + beacon (and can set `_ga` cookies) — expected until deploy.
3. **Accessibility**: `@axe-core/playwright` on home, venomous-or-not, safety, privacy, lookalike-lab hold — **0 violations** recorded (`legal-gate-tests/a11y-results.json`).
4. **Legal-pages + link check**: privacy, terms, disclaimer, about, contact, editorial-policy, credits, image-policy — all HTTP 200 locally; no broken same-origin links in main/footer (`legal-gate-tests/legal-pages-results.json`).
5. **Licence spot check**: Wikimedia Commons Rough Green Snake file page referenced CC BY 2.0 on 2027-01-01 (light request).

## Unresolved (owners)

- **Joshua**: deploy approval only after review; merge ordering vs PR **#22** (and #19/#20 tracking/ads PRs); decide fate of held Lookalike Lab.
- **Counsel**: COPPA/child-directed classification; whether sitewide tracking disable is sufficient; AI illustration tool terms; Public Domain Mark photos; reinstating personalized ads (Google-certified CMP for EEA/UK/CH).
- **Qualified herpetologist/vet review**: any future restoration of venomous-or-not verdicts or Lookalike Lab scoring UI.

## Explicit non-actions

- No merge, no deploy, no wrangler/Cloudflare changes, no external contact, no new ads, no purchases, no legal filings.
