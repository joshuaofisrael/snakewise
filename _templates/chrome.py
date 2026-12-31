#!/usr/bin/env python3
"""Shared SnakeWise page chrome. Do not touch analytics, ads, or consent."""
from __future__ import annotations

NAV = (
    '<a href="/index.html">Home</a>'
    '<a href="/species/">Species</a>'
    '<a href="/snakes-in/">Snakes by state</a>'
    '<a href="/venomous-or-not.html">ID Guide</a>'
    '<a href="/safety.html">Safety</a>'
    '<a href="/habitats.html">Habitats</a>'
    '<a href="/anatomy.html">Anatomy</a>'
    '<a href="/movement.html">Movement</a>'
    '<a href="/venom-constriction.html">Venom &amp; Constriction</a>'
    '<a href="/myths.html">Myths vs Facts</a>'
    '<a href="/pets.html">Pet Basics</a>'
    '<a href="/glossary.html">Glossary</a>'
    '<a href="/blog/">Blog</a>'
    '<a href="/teachers/">Teachers</a>'
    '<a href="/games/">Games</a>'
)

SAFETY = """<aside class="safety-warning" id="safety-warning" role="note" aria-labelledby="safety-warning-title"><h2 id="safety-warning-title">⚠️ Safety Warning &amp; Disclaimer</h2><p><strong>IMPORTANT: All snakes should be treated as potentially dangerous. Never attempt to handle, capture, approach, or provoke a snake based on information provided on this website.</strong></p><p>The information on this page is provided for general educational and informational purposes only. While we strive for accuracy, content may be generated or assisted by artificial intelligence and may contain errors, omissions, outdated information, or incorrect species identifications.</p><p>We do not guarantee the accuracy of any venom classification, species identification, geographic distribution, or safety assessment. A snake described as nonvenomous or harmless may still pose a risk of injury, and visually similar species may be dangerously venomous.</p><p>This website is not intended to provide professional wildlife identification, medical advice, or instructions for safely interacting with snakes. Never rely on this website to determine whether a snake is safe to approach or handle.</p><p>If you encounter a snake, maintain a safe distance and contact a qualified local wildlife professional when necessary. If bitten, seek immediate medical attention and follow local emergency guidance.</p><p>To the fullest extent permitted by applicable law, the website and its owners, operators, and contributors disclaim liability for losses, injuries, or damages arising from reliance on information published here. Nothing in this disclaimer excludes or limits liability where doing so would be unlawful.</p></aside>"""

FOOTER = """<footer><p>SnakeWise — original educational content about snakes. All text and illustrations are original. For emergencies, contact local emergency services.</p><p class=contact><b>Contact us:</b> use our <a href="/contact.html">contact form</a></p><nav class=flinks aria-label="Legal and site information"><a href="/terms.html">Terms</a> <a href="/privacy.html">Privacy</a> <a href="/disclaimer.html">Disclaimer</a> <a href="/about.html">About</a> <a href="/editorial-policy.html">Editorial policy</a> <a href="/credits/">Credits</a> <a href="/image-policy/">Image policy</a> <a href="/contact.html">Contact</a> <a href="/privacy.html#analytics" data-consent-open>Cookie settings</a></nav></footer><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "94a41346ff174502afd7023a0a4c1c39"}'></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("consent","default",{analytics_storage:"denied"});window.swGA="G-1CZBLC5B5V";</script><script defer src="/consent.js"></script></body></html>"""

HEAD_COMMON = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{description}"><link rel="canonical" href="{canonical}"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&amp;display=swap"><link rel="stylesheet" href="/style.css">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="SnakeWise"><meta name="twitter:card" content="summary_large_image"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="https://snakewise.org/img/og-default.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="SnakeWise logo with a neon snake: snake biology, species, safety and ID"><meta name="twitter:image" content="https://snakewise.org/img/og-default.png">{jsonld}<link rel="icon" href="/favicon.svg" type="image/svg+xml"></head><body>
<header><a class="brand" href="/index.html"><svg role="img" width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><title>{title}</title><path d="M8 54c10 6 26 5 26-5s-17-9-15-19 16-9 21-12" fill="none" stroke="#2fae7a" stroke-width="9" stroke-linecap="round"/><path d="M8 54c10 6 26 5 26-5s-17-9-15-19 16-9 21-12" fill="none" stroke="#ffd23f" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 6"/><ellipse cx="44" cy="16" rx="11" ry="9" fill="#2fae7a"/><circle cx="47" cy="13" r="3.4" fill="#fff"/><circle cx="48" cy="13" r="2.2" fill="#163b31"/><circle cx="48.7" cy="12.2" r=".8" fill="#fff"/><ellipse cx="51" cy="20" rx="2.2" ry="1.4" fill="#ff9fb2"/><path d="M41 20q3 2.6 6 0" fill="none" stroke="#163b31" stroke-width="1.4" stroke-linecap="round"/><path d="M55 17h4l2-2M59 17l2 2" fill="none" stroke="#e5484d" stroke-width="1.5" stroke-linecap="round"/></svg><span>SnakeWise</span></a><button class="menu" aria-label="Menu" onclick="document.body.classList.toggle('open')">☰</button><nav>{nav}</nav></header>
<!-- AD SLOT: top banner (reserved) --><div class="ad-slot" data-slot="top" hidden></div>"""


def head(title: str, description: str, canonical: str, jsonld: str, og_type: str = "article") -> str:
    return HEAD_COMMON.format(
        title=title,
        description=description,
        canonical=canonical,
        jsonld=jsonld,
        og_type=og_type,
        nav=NAV,
    )


def crumbs(*items: tuple[str, str | None]) -> str:
    parts = ['<nav class="crumbs" aria-label="Breadcrumb"><ol>']
    for name, href in items:
        if href:
            parts.append(f"<li><a href=\"{href}\">{name}</a></li>")
        else:
            parts.append(f'<li aria-current="page">{name}</li>')
    parts.append("</ol></nav>")
    return "".join(parts)
