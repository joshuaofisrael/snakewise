#!/usr/bin/env python3
"""Generate species lookup pages and snakes-in-[state] pages from _data/*.json."""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chrome as ch  # noqa: E402

TODAY = "31 December 2026"
DATE_ISO = "2026-12-31"
REVIEWED = "31 December 2026"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def fact_table(sp: dict) -> str:
    rows = [
        ("Scientific name", f"<i>{esc(sp['scientific'])}</i>"),
        ("Range", sp["range"]),
        ("Size", sp["size"]),
        ("Venom status", sp["venom"]),
        ("Habitat", sp["habitat"]),
        ("Conservation status", sp["conservation"]),
    ]
    body = "".join(f"<tr><th scope=\"row\">{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return (
        '<section class="card" id="fact-table"><h2>Quick facts</h2>'
        '<p class="venom-caveat">⚠️ Venom labels may be wrong. Treat every snake as potentially dangerous. '
        '<a href="#safety-warning">See the safety warning above.</a></p>'
        f'<div class="tablewrap"><table><tbody>{body}</tbody></table></div></section>'
    )


def sources_block(sources: list) -> str:
    items = "".join(
        f'<li>{esc(s["name"])}: <a href="{esc(s["url"])}">{esc(s["url"])}</a></li>' for s in sources
    )
    return (
        f'<section class="card"><h2>Sources</h2><p>Checked against the links below. '
        f"Last reviewed {REVIEWED}. We do not invent measurements or range maps.</p>"
        f"<ol>{items}</ol></section>"
    )


def figure(img: dict | None) -> str:
    if not img:
        return ""
    if img.get("ai"):
        cap = 'AI-generated image for illustration, not for identification. <a href="/image-policy/">Source: AI-generated image</a>'
        cls = ' class="photo ai"'
    else:
        credit = img.get("credit", "See credits")
        cap = f'{esc(credit)}. <a href="/credits/">Photo credits</a> · <a href="/image-policy/">Image policy</a>'
        cls = ' class="photo"'
    return (
        f"<figure{cls}><img src=\"{esc(img['src'])}\" width=\"{img['w']}\" height=\"{img['h']}\" "
        f"alt=\"{esc(img['alt'])}\" loading=\"eager\" decoding=\"async\"><figcaption>{cap}</figcaption></figure>"
    )


def taxon_jsonld(sp: dict, url: str) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": f"{sp['common']}: facts, range, size and venom status",
        "description": re.sub(r"<[^>]+>", "", sp["lead"])[:300],
        "datePublished": DATE_ISO,
        "dateModified": DATE_ISO,
        "inLanguage": "en",
        "about": {
            "@type": "Taxon",
            "name": sp["scientific"],
            "alternateName": sp["common"],
            "taxonRank": "species",
        },
        "author": {"@type": "Organization", "name": "SnakeWise", "url": "https://snakewise.org/"},
        "publisher": {"@type": "Organization", "name": "SnakeWise", "url": "https://snakewise.org/"},
        "mainEntityOfPage": url,
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://snakewise.org/"},
            {"@type": "ListItem", "position": 2, "name": "Species", "item": "https://snakewise.org/species/"},
            {"@type": "ListItem", "position": 3, "name": sp["common"], "item": url},
        ],
    }
    return (
        f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
        f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
    )


def species_page(sp: dict) -> str:
    url = f"https://snakewise.org/species/{sp['slug']}.html"
    title = f"{sp['common']} ({sp['scientific']}): Range, Size, Venom &amp; Status | SnakeWise"
    desc = (
        f"{sp['common']} ({sp['scientific']}): range, size, venom status, habitat and conservation status "
        "in one sourced fact table."
    )[:155]
    sections = ""
    for h2, body in sp.get("sections", []):
        sections += f"<h2>{h2}</h2><p>{body}</p>"
    related = ""
    if sp.get("related_blog"):
        related = (
            f'<p class="meta">Deep dive: <a href="{esc(sp["related_blog"])}">related article</a> · '
            f'<a href="/editorial-policy.html">Editorial policy</a></p>'
        )
    next_reads = """<nav class="next-reads" aria-label="Keep reading"><h2>Keep reading</h2><ol>
<li><a class="next-card" href="/species/"><img src="/img/ai/species-header-rock.webp" width="1280" height="720" alt="" loading="lazy" decoding="async"><span>All snake species profiles</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
<li><a class="next-card" href="/snakes-in/"><img src="/img/photos/eastern-garter-snake.webp" width="800" height="533" alt="" loading="lazy" decoding="async"><span>Snakes in each US state</span></a><p class="thumb-note"><a href="/credits/">Photo credits</a></p></li>
<li><a class="next-card" href="/venomous-or-not.html"><img src="/img/ai/post-garter-snake.webp" width="1152" height="864" alt="" loading="lazy" decoding="async"><span>Venomous or not? ID by region</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
<li><a class="next-card" href="/safety.html"><img src="/img/ai/home-hero.webp" width="1152" height="864" alt="" loading="lazy" decoding="async"><span>Snake safety basics</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
</ol></nav>"""
    # mid + end next-reads required by site pattern
    body = f"""<main>{ch.crumbs(("Home", "/"), ("Species", "/species/"), (esc(sp["common"]), None))}
<h1>{esc(sp["common"])}: <i>{esc(sp["scientific"])}</i></h1>
<p class="lead">{sp["lead"]}</p>
{ch.SAFETY}
{figure(sp.get("image"))}
<p class="meta">By the SnakeWise editorial team · Published {TODAY} · Last reviewed {REVIEWED} · Species profile · <a href="/editorial-policy.html">Editorial policy</a></p>
{fact_table(sp)}
<aside class="compare-box" aria-label="Look up related pages"><h2>Look up related pages</h2>
<ul>
<li><a href="/snakes-in/">Snakes in each US state</a></li>
<li><a href="/venomous-or-not.html">Venomous or not ID guide</a></li>
<li><a href="/blog/paradise-flying-snake.html">Paradise flying snake</a> (model profile)</li>
<li><a href="/safety.html">Safety</a></li>
</ul></aside>
{sections}
{next_reads}
{related}
{sources_block(sp["sources"])}
{next_reads}
<section class="cite" aria-label="Cite this page"><h2>Cite this page</h2>
<p><b>APA:</b> SnakeWise. (2026, December 31). <i>{esc(sp["common"])}: facts, range, size and venom status</i>. https://snakewise.org/species/{esc(sp["slug"])}.html</p>
</section>
<p><a href="/species/">← All species profiles</a></p>
</main>{ch.FOOTER}"""
    return ch.head(title, esc(desc), url, taxon_jsonld(sp, url)) + body


def inject_paradise_fact_table(path: Path) -> None:
    """Keep ranking URL; add standardized fact table matching other species pages."""
    t = path.read_text()
    table = """<section class="card" id="fact-table"><h2>Species fact table</h2>
<p class="venom-caveat">⚠️ Venom labels may be wrong. Treat every snake as potentially dangerous. <a href="#safety-warning">See the safety warning above.</a></p>
<div class="tablewrap"><table><tbody>
<tr><th scope="row">Scientific name</th><td><i>Chrysopelea paradisi</i></td></tr>
<tr><th scope="row">Range</th><td>Southeast Asia: Thailand (including Phuket), Myanmar, peninsular and East Malaysia, Singapore, Brunei, Indonesia, the Philippines and India's Andaman Islands (Reptile Database, checked 20 Nov 2026).</td></tr>
<tr><th scope="row">Size</th><td>In the 2005 glide study, 14 snakes ranged from 31.0 to 86.5 cm snout–vent length and from 3.0 to 82.7 g (Socha, O'Dempsey &amp; LaBarbera 2005).</td></tr>
<tr><th scope="row">Venom status</th><td>Colubridae. This page does not rate medical risk of a bite; treat every snake as potentially dangerous.</td></tr>
<tr><th scope="row">Habitat</th><td>Fully arboreal; lowland rainforest canopy (Reptile Database citing Harrington et al. 2018; Socha 2005).</td></tr>
<tr><th scope="row">Conservation status</th><td>Not stated on the sources opened for the 20 Nov 2026 recheck. Check the IUCN Red List for the current assessment.</td></tr>
</tbody></table></div>
<p class="note">This fact table matches the SnakeWise species-lookup format. The glide study narrative below is unchanged.</p>
</section>
"""
    if 'id="fact-table"' in t:
        t = re.sub(r'<section class="card" id="fact-table">.*?</section>', table, t, count=1, flags=re.S)
    else:
        # Replace the old Quick facts ul card with the standardized table, keep a short list if needed
        t = re.sub(
            r"<section class=card><h2>Quick facts</h2><ul>.*?</ul></section>",
            table,
            t,
            count=1,
            flags=re.S,
        )
    # Point nav Species link toward /species/ without removing other links: done sitewide elsewhere
    path.write_text(t)


def state_page(st: dict) -> str:
    url = f"https://snakewise.org/snakes-in/{st['slug']}.html"
    title = f"Snakes in {st['name']}: Venomous Species &amp; Official Sources | SnakeWise"
    if st["venomous"]:
        lead = (
            f"Official sources list venomous snakes in {st['name']}. "
            f"This page summarises what <a href=\"{esc(st['agency_url'])}\">{esc(st['agency'])}</a> "
            f"and related public sources say, then links to SnakeWise species profiles."
        )
    else:
        lead = (
            f"{esc(st['notes'])} "
            f"Source: <a href=\"{esc(st['agency_url'])}\">{esc(st['agency'])}</a>."
        )
    desc = f"Snakes in {st['name']}: venomous species named by {st['agency']}, plus links to SnakeWise profiles."[:155]
    venom_rows = "".join(f"<li>{esc(v)}</li>" for v in st["venomous"]) or "<li>None listed as native venomous land snakes by the cited official sources.</li>"
    common_rows = "".join(f"<li>{esc(c)}</li>" for c in st["common"]) or "<li>See the agency page for the full native list.</li>"
    links = ""
    for slug in st.get("species_links", []):
        links += f'<li><a href="/species/{esc(slug)}.html">{esc(slug.replace("-", " ").title())}</a></li>'
    if not links:
        links = '<li><a href="/species/">Browse all species profiles</a></li>'
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": f"Snakes in {st['name']}",
        "datePublished": DATE_ISO,
        "dateModified": DATE_ISO,
        "about": {"@type": "Place", "name": st["name"], "address": {"@type": "PostalAddress", "addressRegion": st["name"], "addressCountry": "US"}},
        "author": {"@type": "Organization", "name": "SnakeWise", "url": "https://snakewise.org/"},
        "publisher": {"@type": "Organization", "name": "SnakeWise", "url": "https://snakewise.org/"},
        "mainEntityOfPage": url,
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://snakewise.org/"},
            {"@type": "ListItem", "position": 2, "name": "Snakes by state", "item": "https://snakewise.org/snakes-in/"},
            {"@type": "ListItem", "position": 3, "name": st["name"], "item": url},
        ],
    }
    jsonld = (
        f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
        f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
    )
    next_reads = """<nav class="next-reads" aria-label="Keep reading"><h2>Keep reading</h2><ol>
<li><a class="next-card" href="/snakes-in/"><img src="/img/photos/eastern-garter-snake.webp" width="800" height="533" alt="" loading="lazy" decoding="async"><span>All 50 state snake guides</span></a><p class="thumb-note"><a href="/credits/">Photo credits</a></p></li>
<li><a class="next-card" href="/species/"><img src="/img/ai/species-header-rock.webp" width="1280" height="720" alt="" loading="lazy" decoding="async"><span>Species fact tables</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
<li><a class="next-card" href="/venomous-or-not.html#north-america"><img src="/img/ai/post-garter-snake.webp" width="1152" height="864" alt="" loading="lazy" decoding="async"><span>North America ID guide</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
<li><a class="next-card" href="/safety.html"><img src="/img/ai/home-hero.webp" width="1152" height="864" alt="" loading="lazy" decoding="async"><span>What to do around snakes</span></a><p class="thumb-note"><a href="/image-policy/">AI-generated image</a></p></li>
</ol></nav>"""
    body = f"""<main>{ch.crumbs(("Home", "/"), ("Snakes by state", "/snakes-in/"), (esc(st["name"]), None))}
<h1>Snakes in {esc(st["name"])}</h1>
<p class="lead">{lead}</p>
{ch.SAFETY}
<p class="meta">By the SnakeWise editorial team · Published {TODAY} · Last reviewed {REVIEWED} · State lookup · <a href="/editorial-policy.html">Editorial policy</a></p>
<p class="guidance-note" role="note"><strong>In a bite emergency, call local emergency services or Poison Help at 1-800-222-1222. Do not rely on this site.</strong></p>
<section class="card" id="fact-table"><h2>At a glance</h2>
<div class="tablewrap"><table><tbody>
<tr><th scope="row">State</th><td>{esc(st["name"])}</td></tr>
<tr><th scope="row">Official source</th><td><a href="{esc(st["agency_url"])}">{esc(st["agency"])}</a></td></tr>
<tr><th scope="row">Venomous snakes named</th><td>{"None on land per cited sources" if not st["venomous"] else str(len(st["venomous"])) + " named on this page"}</td></tr>
</tbody></table></div>
<p>{esc(st["notes"])}</p>
</section>
<h2>Venomous snakes named for {esc(st["name"])}</h2>
<p class="venom-caveat">⚠️ Lists can change and local presence varies. Treat every snake as potentially dangerous.</p>
<ul>{venom_rows}</ul>
<h2>Common nonvenomous snakes often mentioned</h2>
<p>These names appear frequently in public education materials for the state. They are not a complete checklist.</p>
<ul>{common_rows}</ul>
{next_reads}
<h2>SnakeWise species profiles</h2>
<ul>{links}</ul>
<section class="card"><h2>Sources</h2>
<ol>
<li>{esc(st["agency"])}: <a href="{esc(st["agency_url"])}">{esc(st["agency_url"])}</a></li>
<li>SnakeWise <a href="/venomous-or-not.html#north-america">North America ID guide</a> and <a href="/safety.html">safety page</a></li>
</ol>
<p>Species presence on this page follows the named official source. We do not invent county maps.</p>
</section>
{next_reads}
<p><a href="/snakes-in/">← All state guides</a></p>
</main>{ch.FOOTER}"""
    return ch.head(title, esc(desc), url, jsonld) + body


def hub_species(species: list) -> str:
    url = "https://snakewise.org/species/"
    cards = []
    for sp in species:
        if sp.get("keep_url"):
            href = sp["keep_url"]
        else:
            href = f"/species/{sp['slug']}.html"
        cards.append(
            f'<li><a href="{esc(href)}"><i>{esc(sp["scientific"])}</i> — {esc(sp["common"])}</a></li>'
        )
    title = "Snake Species Lookup: Fact Tables by Scientific Name | SnakeWise"
    desc = "One sourced page per snake species: range, size, venom status, habitat and conservation status. Modeled on the paradise flying snake profile."
    jsonld = f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":"Snake species lookup","url":url,"publisher":{"@type":"Organization","name":"SnakeWise","url":"https://snakewise.org/"}}, ensure_ascii=False)}</script>'
    body = f"""<main>{ch.crumbs(("Home", "/"), ("Species", None))}
<h1>Snake species lookup</h1>
<p class="lead">Each profile answers the same questions: range, size, venom status, habitat and conservation status, with the scientific name (<span class="sci">Taxon</span>) as the primary lookup key — the pattern behind our ranking paradise flying snake page.</p>
{ch.SAFETY}
<p class="meta">Last reviewed {REVIEWED}</p>
<section class="card"><h2>Species profiles</h2>
<ul>{"".join(cards)}</ul>
<p>Also see the longer comparison table on the legacy <a href="/species.html">species overview</a> (URL kept for search equity).</p>
</section>
<aside class="card related"><h2>Also look up</h2>
<ul><li><a href="/snakes-in/">Snakes in each US state</a></li><li><a href="/blog/paradise-flying-snake.html">Paradise flying snake</a></li><li><a href="/venomous-or-not.html">ID guide</a></li></ul>
</aside>
</main>{ch.FOOTER}"""
    return ch.head(title, esc(desc), url, jsonld, og_type="website") + body


def hub_states(states: list) -> str:
    url = "https://snakewise.org/snakes-in/"
    items = "".join(
        f'<li><a href="/snakes-in/{esc(s["slug"])}.html">Snakes in {esc(s["name"])}</a></li>' for s in states
    )
    title = "Snakes in Every US State: Official Source Guides | SnakeWise"
    desc = "Snakes in all 50 US states: venomous species named by state wildlife agencies, with links to SnakeWise species fact tables."
    jsonld = f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":"Snakes by US state","url":url}, ensure_ascii=False)}</script>'
    body = f"""<main>{ch.crumbs(("Home", "/"), ("Snakes by state", None))}
<h1>Snakes in every US state</h1>
<p class="lead">One page per state. Venomous species are named only when a state wildlife agency, Extension service or other official public source says so. Alaska has no snakes; Hawaii has no native land snakes.</p>
{ch.SAFETY}
<ul class="state-index">{items}</ul>
</main>{ch.FOOTER}"""
    return ch.head(title, esc(desc), url, jsonld, og_type="website") + body


def patch_nav_in_file(path: Path) -> bool:
    """Replace the standard site nav with the rebranded nav; leave analytics alone."""
    t = path.read_text()
    if "<nav>" not in t or "SnakeWise" not in t:
        return False
    # Match header nav blocks that list Home ... Games
    new_t, n = re.subn(
        r"(<header>.*?<nav>)(.*?)(</nav></header>)",
        r"\1" + ch.NAV + r"\3",
        t,
        count=1,
        flags=re.S,
    )
    if n:
        path.write_text(new_t)
        return True
    return False


def main() -> None:
    species = json.loads((ROOT / "_data/species.json").read_text())
    states = json.loads((ROOT / "_data/states.json").read_text())
    (ROOT / "species").mkdir(exist_ok=True)
    (ROOT / "snakes-in").mkdir(exist_ok=True)

    # Paradise: keep URL, inject fact table
    paradise = ROOT / "blog/paradise-flying-snake.html"
    inject_paradise_fact_table(paradise)
    print("Updated", paradise.relative_to(ROOT))

    # Species pages (skip keep_url-only entries for file creation — they stay on blog)
    for sp in species:
        if sp.get("keep_url"):
            # Still write a thin redirect/alias page? No — keep equity on blog URL.
            # Add a species/ alias that 301s via meta refresh for discoverability of /species/ path
            alias = ROOT / f"species/{sp['slug']}.html"
            alias.write_text(
                "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                f"<title>{esc(sp['common'])} | SnakeWise</title>"
                f"<link rel=\"canonical\" href=\"https://snakewise.org{sp['keep_url']}\">"
                f"<meta http-equiv=\"refresh\" content=\"0;url={sp['keep_url']}\">"
                f"<script>location.replace('{sp['keep_url']}');</script>"
                f"</head><body><p>Moved to <a href=\"{sp['keep_url']}\">{sp['keep_url']}</a>.</p></body></html>\n"
            )
            print("Alias", alias.relative_to(ROOT), "->", sp["keep_url"])
            continue
        out = ROOT / f"species/{sp['slug']}.html"
        out.write_text(species_page(sp))
        print("Wrote", out.relative_to(ROOT))

    (ROOT / "species/index.html").write_text(hub_species(species))
    print("Wrote species/index.html")

    for st in states:
        out = ROOT / f"snakes-in/{st['slug']}.html"
        out.write_text(state_page(st))
    (ROOT / "snakes-in/index.html").write_text(hub_states(states))
    print("Wrote", len(states), "state pages + snakes-in/index.html")

    # Patch nav on existing HTML (not generated anew above — those already have new nav)
    patched = 0
    for path in ROOT.rglob("*.html"):
        if "_templates" in path.parts or path.parts[-2:] in {("species",), }:
            pass
        rel = str(path.relative_to(ROOT))
        if rel.startswith("species/") or rel.startswith("snakes-in/"):
            continue
        if patch_nav_in_file(path):
            patched += 1
    print("Patched nav on", patched, "existing pages")


if __name__ == "__main__":
    main()
