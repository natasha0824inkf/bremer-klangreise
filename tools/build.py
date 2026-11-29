#!/usr/bin/env python3
"""Generate the mock sites: python3 tools/build.py (run from repo root)."""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from content import BUSINESS as B, T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

THEMES = {
    "warm": {"name": "Warm", "desc": "Die vertrauten Canva-Farben (Rost, Pfirsich, Creme), aufgeräumt und schneller.", "hero": "split"},
    "ruhe": {"name": "Ruhe", "desc": "Hell und luftig: Salbei, Sand und viel Weißraum.", "hero": "center"},
    "abend": {"name": "Abendklang", "desc": "Dunkles Indigo mit Messing-Akzenten, wie Klangschalen bei Kerzenlicht.", "hero": "full"},
}

e = html.escape


def pic(name, alt, up, cls="", eager=False, sizes="100vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="{cls}"><source srcset="{up}assets/img/{name}.webp" type="image/webp">'
            f'<img src="{up}assets/img/{name}.jpg" alt="{e(alt)}" {load} decoding="async" sizes="{sizes}"></picture>')


def jsonld(t, url):
    offers = [{"@type": "Offer", "name": o["title"], "description": o["lead"],
               **({"price": o["price"].replace("€", "").replace(" ", ""), "priceCurrency": "EUR"} if any(c.isdigit() for c in o["price"]) else {})}
              for o in t["offers"]]
    biz = {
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
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (biz, faq))


def page(theme, lang):
    t, th = T[lang], THEMES[theme]
    up = "../../" if lang == "de" else "../../../"
    here = f"{B['site']}mocks/{theme}/" + ("" if lang == "de" else "en/")
    alt_de, alt_en = f"{B['site']}mocks/{theme}/", f"{B['site']}mocks/{theme}/en/"
    f = t["form"]
    priv = up + "datenschutz.html"
    nav = "".join(f'<a href="#{i}">{e(l)}</a>' for i, l in t["nav"])
    ol, olabel, oname = t["other_lang"]

    hero_img = pic("klangraum-bremen", "Klangraum der Bremer Klangreise in Bremen-Schwachhausen mit Matten und Klangschalen" if lang == "de" else "Bremer Klangreise sound room in Bremen with mats and singing bowls", up, "hero-img", True, "(min-width: 900px) 50vw, 100vw")
    hero_inner = f'''
      <h1>{e(t["h1"])}<span class="tagline">{e(t["tagline"])}</span></h1>
      <p class="lead">{e(t["hero_text"])}</p>
      <p class="hero-cta"><a class="btn" href="#kontakt">{e(t["cta"])}</a>
        <span class="or">{e(t["hero_or"])} <a href="https://wa.me/{B["phone"].lstrip("+")}" target="_blank" rel="noopener">WhatsApp</a></span></p>'''
    if th["hero"] == "split":
        hero = f'<section class="hero split"><div class="hero-text">{hero_inner}</div><div class="hero-media"><figure class="arch">{hero_img}<figcaption>{e(t["hero_caption"])}</figcaption></figure></div></section>'
    elif th["hero"] == "center":
        hero = f'<section class="hero center"><div class="hero-text">{hero_inner}</div><div class="hero-media wide">{pic("klangreise-gruppe", "Gruppen-Klangreise mit Klangschalen" if lang == "de" else "Group sound journey with singing bowls", up, "", True)}</div></section>'
    else:
        hero = f'<section class="hero full">{pic("klangschale-sitzung", "Klangschalen-Sitzung" if lang == "de" else "Singing bowl session", up, "hero-bg", True)}<div class="hero-text">{hero_inner}</div></section>'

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

    return f'''<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{here}">
<link rel="alternate" hreflang="de" href="{alt_de}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_de}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{t["locale"]}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:image" content="{B["site"]}assets/img/klangraum-bremen.jpg">
<meta property="og:url" content="{here}">
<meta name="geo.region" content="DE-HB"><meta name="geo.placename" content="Bremen">
<link rel="preload" href="{up}assets/img/klangraum-bremen.webp" as="image" type="image/webp">
<link rel="stylesheet" href="{up}assets/css/base.css?v=3">
<link rel="stylesheet" href="{up}assets/css/{theme}.css?v=3">
{jsonld(t, here)}
</head>
<body class="theme-{theme}">
<a class="skip" href="#main">{"Zum Inhalt" if lang == "de" else "Skip to content"}</a>
<div class="mockbar">Mock: <strong>{th["name"]}</strong> · <a href="{up}index.html">{"alle Varianten" if lang == "de" else "all variants"}</a></div>
<header class="site-header">
  <a class="logo" href="#main">Bremer <em>Klangreise</em></a>
  <nav class="nav" aria-label="Hauptnavigation">{nav}</nav>
  <div class="header-actions">
    <a class="lang" href="{ol}" hreflang="{olabel.lower()}" title="{oname}">{olabel}</a>
    <a class="btn small" href="#kontakt">{e(t["cta"])}</a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="mobile-nav" aria-label="Menü"><span></span><span></span></button>
  </div>
  <nav id="mobile-nav" class="mobile-nav" hidden>{nav}<a href="{ol}">{oname}</a></nav>
</header>
<main id="main">
{hero}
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
  <div class="about-media">{pic("jadranka-portrait", "Jadranka Vujovic, Klangtherapeutin und NLP Coach in Bremen" if lang == "de" else "Jadranka Vujovic, sound therapist and NLP coach in Bremen", up, "portrait", sizes="(min-width: 900px) 40vw, 100vw")}</div>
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

<section class="faq" id="faq">
  <h2>{e(t["faq_h"])}</h2>
  <div class="faq-list">{faq}</div>
</section>

<section class="contact" id="kontakt">
  <div class="contact-info">
    <h2>{e(t["contact_h"])}</h2>
    <p>{e(t["contact_text"])}</p>
    <dl>
      <dt>{e(t["address_l"])}</dt><dd><address>{e(B["name"])}<br>{e(B["street"])}<br>{B["zip"]} {B["city"]}</address><a href="{B["maps"]}" target="_blank" rel="noopener">{e(t["route"])} →</a></dd>
      <dt>{e(t["phone_l"])}</dt><dd><a href="tel:{B["phone"]}">{B["phone_display"]}</a><br><a href="https://wa.me/{B["phone"].lstrip("+")}" target="_blank" rel="noopener">{e(t["whatsapp"])} →</a></dd>
      <dt>{e(t["email_l"])}</dt><dd><a class="js-mail" data-u="{B["email_user"]}" data-d="{B["email_domain"]}" href="#kontakt">{e(t["email_js"])}</a></dd>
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
</section>
</main>
<footer class="site-footer">
  <p class="logo">Bremer <em>Klangreise</em></p>
  <p>{e(B["street"])} · {B["zip"]} {B["city"]} · <a href="tel:{B["phone"]}">{B["phone_display"]}</a></p>
  <p class="small">{e(t["footer_note"])}</p>
  <p class="small"><a href="{up}impressum.html">{e(t["imprint"])}</a> · <a href="{priv}">{e(t["privacy"])}</a> · <a href="{ol}">{oname}</a></p>
</footer>
<script src="{up}assets/js/main.js?v=3" defer></script>
</body>
</html>
'''


def picker():
    cards = "".join(f'''
    <a class="card {k}" href="mocks/{k}/"><img src="assets/img/preview-{k}.jpg?v=2" alt="Vorschau {v["name"]}" loading="lazy">
      <span><strong>{v["name"]}</strong>{e(v["desc"])}</span></a>''' for k, v in THEMES.items())
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bremer Klangreise – Entwürfe</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="assets/css/picker.css?v=3"></head>
<body><main>
<h1>Bremer Klangreise <small>Website-Entwürfe</small></h1>
<p>Drei Richtungen mit denselben Inhalten. Jede Variante gibt es auf Deutsch und Englisch (Umschalter oben rechts).</p>
<div class="cards">{cards}</div>
<p class="note">Alle Varianten: eigene Domain möglich, SEO für Bremen, strukturierte Daten für Google &amp; KI-Suche, spamgeschütztes Kontaktformular an Gmail. Original: <a href="https://bremerklangreise.my.canva.site/">Canva-Seite</a></p>
</main></body></html>
'''


def legal(kind):
    title = "Impressum" if kind == "impressum" else "Datenschutzerklärung"
    body = (f'''<h2>Angaben gemäß § 5 DDG</h2><p>{B["person"]}<br>{B["name"]}<br>{B["street"]}<br>{B["zip"]} {B["city"]}</p>
<h2>Kontakt</h2><p>Telefon: {B["phone_display"]}<br>E-Mail: <a class="js-mail" data-u="{B["email_user"]}" data-d="{B["email_domain"]}" href="#">anzeigen</a></p>
<p class="todo">Platzhalter – USt-IdNr./Kleinunternehmer-Hinweis, Berufsbezeichnung und ggf. Aufsichtsbehörde mit Jadranka klären.</p>'''
            if kind == "impressum" else
            '''<p class="todo">Platzhalter – Datenschutzerklärung wird vor dem Livegang erstellt (Hosting: GitHub Pages; Kontaktformular: FormSubmit; keine Cookies, kein Tracking, Schriften lokal eingebunden).</p>''')
    return f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} – Bremer Klangreise</title><meta name="robots" content="noindex"><link rel="stylesheet" href="assets/css/picker.css?v=3"></head>
<body><main><p><a href="index.html">← zurück</a></p><h1>{title}</h1>{body}</main><script src="assets/js/main.js?v=3" defer></script></body></html>
'''


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    for theme in THEMES:
        write(f"mocks/{theme}/index.html", page(theme, "de"))
        write(f"mocks/{theme}/en/index.html", page(theme, "en"))
    write("index.html", picker())
    write("impressum.html", legal("impressum"))
    write("datenschutz.html", legal("datenschutz"))
    print("built", len(THEMES) * 2 + 3, "pages")
