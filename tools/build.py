#!/usr/bin/env python3
"""Generate the mock sites: python3 tools/build.py (run from repo root)."""
import html, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(__file__))
from content import BUSINESS as B, T
from legal import UI, PRIVACY, IMPRINT, A11Y
from blog import POSTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = "8"  # cache-busting for css/js

THEMES = {
    "warm": {"name": "Warm", "desc": "Die vertrauten Canva-Farben (Rost, Pfirsich, Creme), aufgeräumt und schneller.", "hero": "split"},
    "ruhe": {"name": "Ruhe", "desc": "Hell und luftig: Salbei, Sand und viel Weißraum.", "hero": "center"},
    "abend": {"name": "Abendklang", "desc": "Dunkles Indigo mit Messing-Akzenten, wie Klangschalen bei Kerzenlicht.", "hero": "full"},
}

# Page paths relative to mocks/<theme>/
PATHS = {
    "de": {"home": "", "blog": "blog/", "privacy": "datenschutz/", "imprint": "impressum/", "a11y": "barrierefreiheit/"},
    "en": {"home": "en/", "blog": "en/blog/", "privacy": "en/privacy/", "imprint": "en/imprint/", "a11y": "en/accessibility/"},
}
MONTHS = {"de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}

e = html.escape
WA = "https://wa.me/" + B["phone"].lstrip("+")


def other(lang):
    return "en" if lang == "de" else "de"


def post_path(lang, post):
    return PATHS[lang]["blog"] + post[lang]["slug"] + "/"


def fmt_date(iso, lang):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d}. {MONTHS[lang][m - 1]} {y}" if lang == "de" else f"{d} {MONTHS[lang][m - 1]} {y}"


def inline(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(text))


def mail_link(text=None):
    label = text or f'{B["email_user"]} [at] {B["email_domain"]}'
    return f'<a class="js-mail" data-u="{B["email_user"]}" data-d="{B["email_domain"]}" href="#">{e(label)}</a>'


def pic(name, alt, up, cls="", eager=False, sizes="100vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="{cls}"><source srcset="{up}assets/img/{name}.webp" type="image/webp">'
            f'<img src="{up}assets/img/{name}.jpg" alt="{e(alt)}" {load} decoding="async" sizes="{sizes}"></picture>')


def ld(*objs):
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in objs)


def business_ld(t, url):
    offers = [{"@type": "Offer", "name": o["title"], "description": o["lead"],
               **({"price": o["price"].replace("€", "").replace(" ", ""), "priceCurrency": "EUR"} if any(c.isdigit() for c in o["price"]) else {})}
              for o in t["offers"]]
    return {
        "@context": "https://schema.org", "@type": ["HealthAndBeautyBusiness", "LocalBusiness"],
        "@id": B["site"] + "#business", "name": B["name"], "url": url, "description": t["description"],
        "image": B["site"] + "assets/img/klangraum-bremen.jpg", "telephone": B["phone"],
        "address": {"@type": "PostalAddress", "streetAddress": B["street"], "postalCode": B["zip"],
                    "addressLocality": B["city"], "addressRegion": "Bremen", "addressCountry": "DE"},
        "geo": {"@type": "GeoCoordinates", "latitude": 53.0857, "longitude": 8.8327},
        "areaServed": ["Bremen", "Schwachhausen", "Bremen-Nord", "Delmenhorst", "Achim", "Lilienthal", "Online"],
        "founder": {"@type": "Person", "name": B["person"], "jobTitle": "Klangtherapeutin & NLP Coach"},
        "sameAs": [B["instagram"]], "priceRange": "€€", "knowsLanguage": ["de", "en", "sr"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": t["offers_h"], "itemListElement": offers},
        "review": [{"@type": "Review", "reviewBody": r, "author": {"@type": "Person", "name": a}} for r, a in t["reviews"]],
    }


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(items, 1)]}


def a11y_panel(u):
    toggles = "".join(f'''
      <div class="a11y-row"><span><strong>{e(u["a11y_" + k])}</strong><small>{e(u["a11y_" + k + "_d"])}</small></span>
        <button class="a11y-switch" type="button" role="switch" aria-checked="false" data-a11y="{k}" aria-label="{e(u["a11y_" + k])}"></button></div>'''
                      for k in ("dark", "focus", "contrast", "gray", "read", "links", "motion"))
    sizes = "".join(f'<button type="button" class="a11y-size s-{s}" data-fs="{s}" aria-pressed="{str(s == "md").lower()}" title="{e(u[s])}" aria-label="{e(u[s])}">A</button>'
                    for s in ("sm", "md", "lg", "xl"))
    return f'''<div class="a11y">
      <button class="a11y-btn" type="button" aria-expanded="false" aria-controls="a11y-panel" title="{e(u["a11y_btn"])}"><span aria-hidden="true">Aa</span><span class="sr-only">{e(u["a11y_btn"])}</span></button>
      <div class="a11y-panel" id="a11y-panel" role="dialog" aria-label="{e(u["a11y_title"])}" hidden>
        <p class="a11y-title">{e(u["a11y_title"])}</p>
        <div class="a11y-sizes" role="group" aria-label="{e(u["a11y_size"])}"><span>{e(u["a11y_size"])}</span><div>{sizes}</div></div>
        {toggles}
        <div class="a11y-foot"><button type="button" class="a11y-reset">{e(u["a11y_reset"])}</button><a href="{{A11Y_LINK}}">{e(u["a11y_more"])}</a></div>
        <p class="a11y-note">{e(u["a11y_note"])}</p>
      </div>
    </div>'''


A11Y_BOOT = ("<script>try{var s=JSON.parse(localStorage.getItem('bk-a11y')||'{}'),d=document.documentElement;"
             "if(s.fs)d.setAttribute('data-fs',s.fs);['focus','contrast','gray','read','links','motion'].forEach(function(k){if(s[k])d.classList.add('a11y-'+k)});"
             "if(s.dark===true||(s.dark===undefined&&window.matchMedia('(prefers-color-scheme:dark)').matches))d.classList.add('a11y-dark')}catch(x){}</script>")


def shell(theme, lang, path, alt, title, desc, body, extra_ld="", og_type="website", og_img="klangraum-bremen", preload=None, is_home=False):
    """Wrap a page body in head, header and footer. `path` is relative to mocks/<theme>/, `alt` maps lang -> path."""
    t, u, th = T[lang], UI[lang], THEMES[theme]
    tr = "../" * path.count("/")           # to theme root
    up = "../../" + tr                      # to repo root
    base = f"{B['site']}mocks/{theme}/"
    link = lambda key: (tr + PATHS[lang][key]) or "./"
    home = "" if is_home else link("home")
    nav = "".join(f'<a href="{home}#{i}">{e(l)}</a>' for i, l in t["nav"][:3]) + f'<a href="{link("blog")}">{e(u["blog"])}</a>' + \
          "".join(f'<a href="{home}#{i}">{e(l)}</a>' for i, l in t["nav"][3:])
    ol = other(lang)
    olabel, oname = t["other_lang"][1], t["other_lang"][2]
    other_href = (tr + alt[ol]) or "./"
    panel = a11y_panel(u).replace("{A11Y_LINK}", link("a11y"))
    pre = f'<link rel="preload" href="{up}assets/img/{preload}.webp" as="image" type="image/webp">' if preload else ""
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{base + path}">
<link rel="alternate" hreflang="{lang}" href="{base + path}">
<link rel="alternate" hreflang="{ol}" href="{base + alt[ol]}">
<link rel="alternate" hreflang="x-default" href="{base + alt["de"]}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="{t["locale"]}">
<meta property="og:site_name" content="{B["name"]}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{B["site"]}assets/img/{og_img}.jpg">
<meta property="og:url" content="{base + path}">
<meta name="geo.region" content="DE-HB"><meta name="geo.placename" content="Bremen">
{A11Y_BOOT}
{pre}
<link rel="icon" href="{up}assets/img/icon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="{up}assets/img/icon-180.png">
<link rel="stylesheet" href="{up}assets/css/base.css?v={V}">
<link rel="stylesheet" href="{up}assets/css/{theme}.css?v={V}">
{extra_ld}
</head>
<body class="theme-{theme}">
<a class="skip" href="#main">{"Zum Inhalt" if lang == "de" else "Skip to content"}</a>
<div class="mockbar">Mock: <strong>{th["name"]}</strong> · <a href="{up}index.html">{"alle Varianten" if lang == "de" else "all variants"}</a></div>
<header class="site-header">
  <a class="logo" href="{home or "#main"}">Bremer <em>Klangreise</em></a>
  <nav class="nav" aria-label="{"Hauptnavigation" if lang == "de" else "Main navigation"}">{nav}</nav>
  <div class="header-actions">
    {panel}
    <a class="lang" href="{other_href}" hreflang="{ol}" lang="{ol}" title="{oname}">{olabel}</a>
    <a class="btn small" href="{home}#kontakt">{e(t["cta"])}</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-nav" aria-label="{"Menü" if lang == "de" else "Menu"}"><span></span><span></span></button>
  </div>
  <nav id="mobile-nav" class="mobile-nav" hidden aria-label="{"Mobile Navigation" if lang == "de" else "Mobile navigation"}">{nav}<a href="{other_href}" lang="{ol}">{oname}</a></nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p class="logo">Bremer <em>Klangreise</em></p>
  <p>{e(B["street"])} · {B["zip"]} {B["city"]} · <a href="tel:{B["phone"]}">{B["phone_display"]}</a></p>
  <p class="small">{e(t["footer_note"])}</p>
  <nav class="small footer-links" aria-label="{"Rechtliches" if lang == "de" else "Legal"}"><a href="{link("blog")}">{e(u["blog"])}</a> · <a href="{link("imprint")}">{e(u["imprint"])}</a> · <a href="{link("privacy")}">{e(u["privacy"])}</a> · <a href="{link("a11y")}">{e(u["a11y"])}</a> · <a href="{other_href}" lang="{ol}">{oname}</a></nav>
  <p class="small built-by">{"Entwickelt von" if lang == "de" else "Built by"} <a href="https://github.com/natasha0824inkf" target="_blank" rel="noopener">natasha0824inkf</a></p>
</footer>
<script src="{up}assets/js/main.js?v={V}" defer></script>
</body>
</html>
'''


def post_cards(lang, up, tr, posts, cls="post-list"):
    out = []
    for p in posts:
        c = p[lang]
        out.append(f'''
      <article class="post-item">
        <a class="post-thumb" href="{tr + post_path(lang, p)}" tabindex="-1" aria-hidden="true">{pic(p["img"], "", up, sizes="(min-width: 900px) 320px, 100vw")}</a>
        <div>
          <p class="post-meta"><time datetime="{p["date"]}">{fmt_date(p["date"], lang)}</time> · {p["minutes"]} {e(UI[lang]["min"])}</p>
          <h3><a href="{tr + post_path(lang, p)}">{e(c["title"])}</a></h3>
          <p>{e(c["lead"])}</p>
          <a class="more" href="{tr + post_path(lang, p)}">{e(UI[lang]["read"])} →</a>
        </div>
      </article>''')
    return f'<div class="{cls}">{"".join(out)}</div>'


def home_page(theme, lang):
    t, u, th = T[lang], UI[lang], THEMES[theme]
    path = PATHS[lang]["home"]
    tr = "../" * path.count("/")
    up = "../../" + tr
    here = f"{B['site']}mocks/{theme}/{path}"
    f = t["form"]
    priv = (tr + PATHS[lang]["privacy"])

    hero_img = pic("klangraum-bremen", "Klangraum der Bremer Klangreise in Bremen-Schwachhausen mit Matten und Klangschalen" if lang == "de" else "Bremer Klangreise sound room in Bremen with mats and singing bowls", up, "hero-img", True, "(min-width: 900px) 50vw, 100vw")
    hero_inner = f'''
      <h1>{e(t["h1"])}<span class="tagline">{e(t["tagline"])}</span></h1>
      <p class="lead">{e(t["hero_text"])}</p>
      <p class="hero-cta"><a class="btn" href="#kontakt">{e(t["cta"])}</a>
        <span class="or">{e(t["hero_or"])} <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></span></p>'''
    if th["hero"] == "split":
        hero, preload = f'<section class="hero split"><div class="hero-text">{hero_inner}</div><div class="hero-media"><figure class="arch">{hero_img}<figcaption>{e(t["hero_caption"])}</figcaption></figure></div></section>', "klangraum-bremen"
    elif th["hero"] == "center":
        hero, preload = f'<section class="hero center"><div class="hero-text">{hero_inner}</div><div class="hero-media wide">{pic("klangreise-gruppe", "Gruppen-Klangreise mit Klangschalen" if lang == "de" else "Group sound journey with singing bowls", up, "", True)}</div></section>', "klangreise-gruppe"
    else:
        hero, preload = f'<section class="hero full">{pic("klangschale-sitzung", "", up, "hero-bg", True)}<div class="hero-text">{hero_inner}</div></section>', "klangschale-sitzung"

    offers = "".join(f'''
      <article class="row" id="{o["id"]}">
        <div class="what">
          <h3>{e(o["title"])}</h3>
          <p>{e(o["lead"])}</p>
          <p class="meta">{" · ".join(e(p) for p in o["points"])}</p>
        </div>
        <p class="cost"><strong>{e(o["price"])}</strong><span>{e(o["price_note"])}</span></p>
      </article>''' for o in t["offers"])
    steps = "".join(f'<li><span class="time">{e(tm)}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for tm, (h, p) in zip(t["step_times"], t["steps"]))
    (r1, a1), (r2, a2) = t["reviews"]
    reviews = (f'<figure class="quote big"><blockquote>{e(r1)}</blockquote><figcaption>{e(a1)}</figcaption></figure>'
               f'<figure class="quote small"><blockquote>{e(r2)}</blockquote><figcaption>{e(a2)}</figcaption></figure>')
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t["faq"])
    interests = "".join(f'<option>{e(x)}</option>' for x in f["interests"])
    latest = sorted(POSTS, key=lambda p: p["date"], reverse=True)[:3]

    body = f'''{hero}
<section class="intro">
  <h2>{e(t["intro_h"])}</h2>
  <div class="intro-cols">
    <div class="intro-text">{"".join(f"<p>{e(p)}</p>" for p in t["intro"])}</div>
    <div class="help">
      <p class="help-h">{e(t["help_h"])}</p>
      <ul>{"".join(f"<li>{e(x)}</li>" for x in t["help"])}</ul>
    </div>
  </div>
</section>

<section class="offers" id="angebote">
  <h2>{e(t["offers_h"])}</h2>
  <div class="pricelist">{offers}</div>
  <p class="vat">{e(t["offers_sub"])}</p>
  <div class="notes">
    <p class="hansefit">{t["hansefit"]}</p>
    <details class="terms"><summary>{e(t["terms_h"])}</summary><p>{e(t["terms"])}</p></details>
  </div>
</section>

<section class="about" id="ueber-mich">
  <div class="about-media">{pic("jadranka-portrait", "Jadranka Vujović, Klangtherapeutin und NLP Coach in Bremen" if lang == "de" else "Jadranka Vujović, sound therapist and NLP coach in Bremen", up, "portrait", sizes="(min-width: 900px) 40vw, 100vw")}</div>
  <div class="about-text">
    <h2>{e(t["about_h"])}</h2>
    <p class="hi">{e(t["about_hi"])}</p>
    {"".join(f"<p>{e(p)}</p>" for p in t["about"])}
    <p class="sig">{e(B["person"])}<span>{e(t["about_role"])}</span></p>
  </div>
</section>

<section class="affirm" aria-label="Affirmation">
  {pic("jadranka-meer", "", up, "affirm-bg")}
  <p>{e(t["affirm"][0])}</p>
</section>

<section class="steps" id="ablauf">
  <h2>{e(t["steps_h"])}</h2>
  <p class="steps-lead">{e(t["steps_lead"])}</p>
  <ol>{steps}</ol>
</section>

<section class="reviews" id="stimmen">
  <h2>{e(t["reviews_h"])}</h2>
  <div class="quotes">{reviews}</div>
</section>

<section class="blog-teaser" id="blog">
  <div class="teaser-head"><h2>{e(u["teaser_h"])}</h2><a href="{tr + PATHS[lang]["blog"]}">{e(u["back_blog"])} →</a></div>
  {post_cards(lang, up, tr, latest, "post-list compact")}
</section>

<section class="faq" id="faq">
  <h2>{e(t["faq_h"])}</h2>
  <div class="faq-list">{faq}</div>
</section>

<section class="contact" id="kontakt">
  <div class="contact-info">
    <h2>{e(t["contact_h"])}</h2>
    <p>{e(t["contact_text"])}</p>
    <dl>
      <dt>{e(t["address_l"])}</dt><dd><address>{e(B["name"])}<br>{e(B["street"])}<br>{B["zip"]} {B["city"]}</address><a href="{B["maps"]}" target="_blank" rel="noopener">{e(t["route"])} →</a>
      <div class="map-wrap" id="map-wrap">
        <div class="map-consent" id="map-consent">
          <p class="map-note">{e(t["map_note"])}</p>
          <div class="map-consent-row">
            <button class="btn small" id="map-load-btn" type="button">{e(t["map_load"])}</button>
            <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer" class="map-priv-link">{e(t["map_privacy"])} →</a>
          </div>
        </div>
      </div></dd>
      <dt>{e(t["phone_l"])}</dt><dd><a href="tel:{B["phone"]}">{B["phone_display"]}</a><br><a href="{WA}" target="_blank" rel="noopener">{e(t["whatsapp"])} →</a></dd>
      <dt>{e(t["email_l"])}</dt><dd>{mail_link()}</dd>
      <dt>{e(t["social_l"])}</dt><dd><a href="{B["instagram"]}" target="_blank" rel="noopener">@bremer.klangreise</a></dd>
    </dl>
  </div>
  <form class="contact-form" action="{B["form_action"]}" method="POST" data-ok="{e(f["ok"])}" data-demo="{e(f["demo"])}">
    <input type="hidden" name="_subject" value="{e(f["subject"])}">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="_captcha" value="true">
    <input type="hidden" name="_next" value="{here}?sent=1#kontakt">
    <div class="hp" aria-hidden="true"><label>Website <input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
    <label>{e(f["name"])}<input name="name" required autocomplete="name"></label>
    <label>{e(f["email"])}<input type="email" name="email" required autocomplete="email"></label>
    <label>{e(f["phone"])}<input type="tel" name="telefon" autocomplete="tel"></label>
    <label>{e(f["interest"])}<select name="interesse">{interests}</select></label>
    <label class="full">{e(f["message"])}<textarea name="nachricht" rows="5" required></textarea></label>
    <label class="consent full"><input type="checkbox" name="einwilligung" value="ja" required> <span>{f["consent"].format(priv=priv)}</span></label>
    <button class="btn full" type="submit">{e(f["send"])}</button>
    <p class="form-status full" role="status" hidden></p>
  </form>
</section>'''
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    return shell(theme, lang, path, PATHS_ALL("home"), t["title"], t["description"], body,
                 ld(business_ld(t, here), faq_ld), preload=preload, is_home=True)


def PATHS_ALL(key):
    return {l: PATHS[l][key] for l in PATHS}


def text_page(theme, lang, key, doc):
    u = UI[lang]
    path = PATHS[lang][key]
    tr = "../" * path.count("/")
    base = f"{B['site']}mocks/{theme}/"
    def para(p):
        p = p.replace("{EMAIL}", mail_link())
        if "<ul>" in p:
            pre, _, rest = p.partition("<ul>")
            return (f"<p>{pre}</p>" if pre else "") + "<ul>" + rest
        return f"<p>{p}</p>"
    sid = lambda i: f"s{i}"
    secs = "".join(f'<h2 id="{sid(i)}">{e(h)}</h2>' + "".join(para(p) for p in ps) for i, (h, ps) in enumerate(doc["sections"], 1))
    toc = "".join(f'<li><a href="#{sid(i)}">{e(h)}</a></li>' for i, (h, _) in enumerate(doc["sections"], 1)) if key == "privacy" else ""
    body = f'''<section class="page-head narrow">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{(tr + PATHS[lang]["home"]) or "./"}">{e(u["home"])}</a> / <span aria-current="page">{e(doc["title"])}</span></nav>
  <h1>{e(doc["title"])}</h1>
  <p class="updated">{e(u["updated"])}: {e(doc["updated"])}</p>
</section>
<article class="prose">
  {f'<p class="intro-p">{e(doc["intro"])}</p>' if doc["intro"] else ""}
  {f'<nav aria-label="{"Inhalt" if lang == "de" else "Contents"}"><ul class="toc">{toc}</ul></nav>' if toc else ""}
  {secs}
</article>'''
    crumbs = crumbs_ld([(u["home"], base + PATHS[lang]["home"]), (doc["title"], base + path)])
    return shell(theme, lang, path, PATHS_ALL(key), f'{doc["title"]} – {B["name"]}', doc["intro"][:155] or doc["title"], body, ld(crumbs))


def blog_index(theme, lang):
    u = UI[lang]
    path = PATHS[lang]["blog"]
    tr = "../" * path.count("/")
    up = "../../" + tr
    base = f"{B['site']}mocks/{theme}/"
    posts = sorted(POSTS, key=lambda p: p["date"], reverse=True)
    body = f'''<section class="page-head">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{(tr + PATHS[lang]["home"]) or "./"}">{e(u["home"])}</a> / <span aria-current="page">{e(u["blog_h"])}</span></nav>
  <h1>{e(u["blog_h"])}</h1>
  <p class="lead">{e(u["blog_lead"])}</p>
</section>
<section class="blog-list">{post_cards(lang, up, tr, posts)}</section>'''
    blog_ld = {"@context": "https://schema.org", "@type": "Blog", "name": f'{B["name"]} – {u["blog_h"]}', "url": base + path, "inLanguage": lang,
               "author": {"@type": "Person", "name": B["person"]},
               "blogPost": [{"@type": "BlogPosting", "headline": p[lang]["title"], "url": base + post_path(lang, p), "datePublished": p["date"]} for p in posts]}
    title = f'{u["blog_h"]}: Klangschalen, Meditation & NLP | {B["name"]}' if lang == "de" else f'{u["blog_h"]}: singing bowls, meditation & NLP | {B["name"]}'
    return shell(theme, lang, path, PATHS_ALL("blog"), title, u["blog_lead"], body,
                 ld(blog_ld, crumbs_ld([(u["home"], base + PATHS[lang]["home"]), (u["blog_h"], base + path)])))


def render_blocks(blocks):
    out = []
    for kind, val in blocks:
        if kind == "p":
            out.append(f"<p>{inline(val)}</p>")
        elif kind == "h2":
            out.append(f"<h2>{inline(val)}</h2>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in val) + "</ul>")
        elif kind == "quote":
            q, _, who = val.rpartition(" – ")
            out.append(f'<figure class="pull"><blockquote>{inline(q)}</blockquote><figcaption>{e(who)}</figcaption></figure>')
    return "\n".join(out)


def post_page(theme, lang, post):
    t, u, c = T[lang], UI[lang], post[lang]
    path = post_path(lang, post)
    tr = "../" * path.count("/")
    up = "../../" + tr
    base = f"{B['site']}mocks/{theme}/"
    others = [p for p in sorted(POSTS, key=lambda p: p["date"], reverse=True) if p["id"] != post["id"]][:2]
    body = f'''<article class="post">
  <header class="post-head">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{(tr + PATHS[lang]["home"]) or "./"}">{e(u["home"])}</a> / <a href="{tr + PATHS[lang]["blog"]}">{e(u["blog_h"])}</a></nav>
    <h1>{e(c["title"])}</h1>
    <p class="post-meta"><time datetime="{post["date"]}">{fmt_date(post["date"], lang)}</time> · {post["minutes"]} {e(u["min"])} · {e(u["by"])} {e(B["person"])}</p>
  </header>
  {pic(post["img"], c["title"], up, "post-hero", True, "(min-width: 900px) 900px, 100vw")}
  <div class="prose post-body">
    <p class="intro-p">{e(c["lead"])}</p>
    {render_blocks(c["body"])}
    <aside class="post-cta">
      <h2>{e(u["post_cta_h"])}</h2>
      <p>{e(u["post_cta"])}</p>
      <p><a class="btn" href="{tr + PATHS[lang]["home"]}#kontakt">{e(t["cta"])}</a> <a class="more" href="{tr + PATHS[lang]["home"]}#angebote">{e(t["hero_cta2"])} →</a></p>
    </aside>
    <aside class="author">
      {pic("jadranka-portrait", B["person"], up, "author-img", sizes="96px")}
      <p><strong>{e(B["person"])}</strong><br>{e(t["about"][0])}</p>
    </aside>
  </div>
</article>
<section class="more-posts">
  <h2>{e(u["more_posts"])}</h2>
  {post_cards(lang, up, tr, others, "post-list compact")}
</section>'''
    url = base + path
    art = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": c["title"], "description": c["desc"],
           "image": B["site"] + f'assets/img/{post["img"]}.jpg', "datePublished": post["date"], "dateModified": post["date"],
           "inLanguage": lang, "mainEntityOfPage": url,
           "author": {"@type": "Person", "name": B["person"], "jobTitle": "Klangtherapeutin & NLP Coach", "url": base + PATHS[lang]["home"] + "#ueber-mich"},
           "publisher": {"@id": B["site"] + "#business", "@type": "LocalBusiness", "name": B["name"]}}
    crumbs = crumbs_ld([(u["home"], base + PATHS[lang]["home"]), (u["blog_h"], base + PATHS[lang]["blog"]), (c["title"], url)])
    alt = {l: post_path(l, post) for l in PATHS}
    return shell(theme, lang, path, alt, f'{c["title"]} | {B["name"]}', c["desc"], body, ld(art, crumbs),
                 og_type="article", og_img=post["img"], preload=post["img"])


def picker():
    cards = "".join(f'''
    <a class="card {k}" href="mocks/{k}/"><img src="assets/img/preview-{k}.jpg?v=2" alt="Vorschau {v["name"]}" loading="lazy">
      <span><strong>{v["name"]}</strong>{e(v["desc"])}</span></a>''' for k, v in THEMES.items())
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bremer Klangreise – Entwürfe</title><meta name="robots" content="noindex">
<link rel="icon" href="assets/img/icon-32.png" sizes="32x32"><link rel="stylesheet" href="assets/css/picker.css?v={V}"></head>
<body><main>
<h1>Bremer Klangreise <small>Website-Entwürfe</small></h1>
<p>Drei Richtungen mit denselben Inhalten. Jede Variante ist eine komplette Website auf Deutsch und Englisch – mit Blog, Datenschutz, Impressum und Einstellungen zur Barrierefreiheit (Aa oben rechts).</p>
<div class="cards">{cards}</div>
<p class="note">Alle Varianten: eigene Domain möglich, SEO für Bremen, strukturierte Daten für Google &amp; KI-Suche, spamgeschütztes Kontaktformular an Gmail. Original: <a href="https://bremerklangreise.my.canva.site/">Canva-Seite</a></p>
</main></body></html>
'''


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    count = 0
    for theme in THEMES:
        shutil.rmtree(os.path.join(ROOT, "mocks", theme), ignore_errors=True)
        for lang in PATHS:
            pages = {PATHS[lang]["home"]: home_page(theme, lang),
                     PATHS[lang]["blog"]: blog_index(theme, lang),
                     PATHS[lang]["privacy"]: text_page(theme, lang, "privacy", PRIVACY[lang]),
                     PATHS[lang]["imprint"]: text_page(theme, lang, "imprint", IMPRINT[lang]),
                     PATHS[lang]["a11y"]: text_page(theme, lang, "a11y", A11Y[lang])}
            for p in POSTS:
                pages[post_path(lang, p)] = post_page(theme, lang, p)
            for rel, htmltext in pages.items():
                write(f"mocks/{theme}/{rel}index.html", htmltext)
                count += 1
    write("index.html", picker())
    print("built", count + 1, "pages")
