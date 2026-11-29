# Bremer Klangreise

Website for **Bremer Klangreise** – Klangschalen-Meditation & NLP Coaching in Bremen-Schwachhausen (Jadranka Vujovic).
Replaces the Canva site at https://bremerklangreise.my.canva.site/.

**Preview (GitHub Pages):** https://natasha0824inkf.github.io/bremer-klangreise/

## Mocks

Three design directions with identical content, each in German and English:

| Mock | Look | URL |
|---|---|---|
| Warm | Canva palette (rust, peach, cream), arch photo | `/mocks/warm/` · `/mocks/warm/en/` |
| Ruhe | Sage & sand, minimal, centered | `/mocks/ruhe/` · `/mocks/ruhe/en/` |
| Abendklang | Dark indigo & brass, full-bleed photo | `/mocks/abend/` · `/mocks/abend/en/` |

All mocks are `noindex` until a direction is chosen and the site goes live on its own domain.

## Structure

```
index.html            Mock picker
mocks/<theme>/        Generated pages (DE + en/)
impressum.html        Placeholder – needs Jadranka's details
datenschutz.html      Placeholder
assets/css/           base.css (layout) + one file per theme
assets/js/main.js     Mobile menu, bot-safe email links, form status
assets/fonts/         Self-hosted fonts (no Google Fonts → GDPR-friendly)
assets/img/           Optimized photos (webp + jpg)
tools/content.py      All texts (DE/EN) and business data – edit here
tools/build.py        Generates the pages: python3 tools/build.py
```

Edit `tools/content.py` or the templates in `tools/build.py`, then run `python3 tools/build.py`. Don't edit generated HTML by hand.

## SEO / GEO / AEO

- Keyword-focused titles and descriptions for Bremen (Klangschalen, Klangreise, NLP Coaching, Schwachhausen)
- JSON-LD: `HealthAndBeautyBusiness` with address, geo, offers, reviews, founder; `FAQPage`
- `hreflang` DE/EN, canonical URLs, Open Graph
- FAQ written as direct question/answer pairs for AI answers and featured snippets
- No healing claims (Heilmittelwerbegesetz) – relaxation and wellbeing wording, disclaimer in footer

## Contact form

[FormSubmit](https://formsubmit.co) → Jadranka's Gmail, same approach as the Didina site, with spam protection:

- Form posts to a FormSubmit **random alias**, so the Gmail address is not in the page source
- Honeypot field `_honey` + FormSubmit captcha (`_captcha=true`)
- Required GDPR consent checkbox
- Email address on the page is assembled by JavaScript only (not harvestable from HTML)

**Activation (one-time):** set `form_action` in `tools/content.py` to `https://formsubmit.co/bremer.klangreise@gmail.com`, send one test message,
Jadranka confirms the FormSubmit email, then replace the address with the random alias FormSubmit sends and rebuild.

## SEO roadmap (after a design is chosen)

Goal: grow the business, so the site should rank for every service and nearby area, not just the brand name.

1. **Own domain** (e.g. `bremer-klangreise.de`) pointed at GitHub Pages; remove `noindex`, add `sitemap.xml`, `robots.txt`, `llms.txt`
2. **One landing page per service** – each targets its own search phrase:
   `/klangschalen-meditation-bremen/`, `/klangreise-bremen/`, `/nlp-coaching-bremen/`, `/klangschalenmassage-bremen/`,
   `/firmen-workshops-bremen/` (Firmen, Schulen, Seniorenheime), `/online-coaching/`
3. **Termine page** with `Event` structured data for group sessions (shows in Google event results)
4. **Ratgeber/blog** answering real questions (e.g. "Was ist eine Klangreise?", "Klangschalen bei Stress", "NLP – was ist das?") – feeds Google, AI answers and Instagram
5. **Google Business Profile**: same name/address/phone as the site, categories, photos, ask every client for a review
6. **Local listings & backlinks**: Hansefit partner page, Cylex, Yelp, gelbeseiten, Bremen wellness/yoga directories, Martinsclub-type partners
7. **EN pages** for internationals in Bremen; optionally **SR/BKS** for the ex-YU community
8. Core Web Vitals: already fast (static, self-hosted fonts, webp, no tracking)

## Open points (to confirm with Jadranka)

- Title: "Klangtherapeutin" (Instagram) vs. "Musiktherapeutin" (Canva)
- Session languages (DE / EN / SR?) – the EN FAQ currently says DE/EN/SR
- "Eine Stunde Klangreise" timeline (step texts and durations) is a draft – check it matches her sessions
- Impressum details (Kleinunternehmer? USt-IdNr.)
- Own photos: the portrait is a low-res crop (537px) – ask for the original. The beach photo (`jadranka-meer`) is unconfirmed. Offer images are Canva stock
- Domain, e.g. `bremer-klangreise.de`
