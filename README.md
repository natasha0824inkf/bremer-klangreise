# Bremer Klangreise

Website for **Bremer Klangreise** – Klangschalen-Meditation & NLP Coaching in Bremen-Schwachhausen (Jadranka Vujovic).
Replaces the Canva site at https://bremerklangreise.my.canva.site/.

**Preview (GitHub Pages):** https://natasha0824inkf.github.io/bremer-klangreise/

## Mocks

Three design directions with identical content. Each is a complete site in German and English:

| Mock | Look | URL |
|---|---|---|
| Warm | Canva palette (rust, peach, cream), arch photo | `/mocks/warm/` · `/mocks/warm/en/` |
| Ruhe | Sage & sand, minimal, centered | `/mocks/ruhe/` · `/mocks/ruhe/en/` |
| Abendklang | Dark indigo & brass, full-bleed photo | `/mocks/abend/` · `/mocks/abend/en/` |

Pages per mock (DE → EN):

| Page | DE | EN |
|---|---|---|
| Home | `/` | `/en/` |
| Blog | `/blog/` + 3 posts | `/en/blog/` + 3 posts |
| Datenschutz | `/datenschutz/` | `/en/privacy/` |
| Impressum | `/impressum/` | `/en/imprint/` |
| Barrierefreiheit | `/barrierefreiheit/` | `/en/accessibility/` |

All pages are `noindex` until a direction is chosen and the site goes live on its own domain.

## Structure

```
index.html              Mock picker
mocks/<theme>/          Generated pages (never edit by hand)
assets/css/             base.css (layout, a11y, blog, legal) + one file per theme
assets/js/main.js       Mobile menu, accessibility panel, bot-safe email links, form status
assets/fonts/           Self-hosted fonts (no Google Fonts → GDPR-friendly)
assets/img/             Optimized photos (webp + jpg), icons
tools/content.py        Home page texts (DE/EN) and business data
tools/legal.py          Datenschutz, Impressum, Barrierefreiheit + UI strings for subpages
tools/blog.py           Blog posts (DE/EN)
tools/build.py          Generator: python3 tools/build.py
```

Edit the files in `tools/`, then run `python3 tools/build.py`.

**New blog post:** add an entry to `POSTS` in `tools/blog.py` (id, date, image, `de` and `en` with slug, title, desc, lead, body) and rebuild. It appears on the blog page, the home page teaser and in "Weitere Beiträge".

## Accessibility

- "Aa" panel in the header (like the Didina site): focus mode, text size (4 steps), high contrast, greyscale (colour blindness), easy-reading font, highlight links, reduce motion, reset
- Settings are applied before first paint (no flicker) and saved in `localStorage` (`bk-a11y`) only
- Skip link, visible focus, semantic headings, alt texts, keyboard and Escape support, `prefers-reduced-motion`
- Voluntary accessibility statement (BFSG does not apply to micro-enterprises)

## Legal pages

- **Datenschutz** (14 sections, DE/EN): GitHub Pages hosting, contact form (FormSubmit), Gmail, WhatsApp, online sessions, PayPal, sensitive data in coaching (Art. 9), external links, localStorage (§ 25 TDDDG), retention, rights, Bremen data protection authority
- **Impressum**: § 5 DDG, § 18 MStV, VSBG, no-healing disclaimer, image credits
- Placeholders are marked in yellow (`.todo`) on the pages
- ⚠️ Drafted carefully, but not legal advice – have the final texts checked (lawyer or a generator such as eRecht24/IT-Recht Kanzlei) before go-live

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

## Trust checklist for German clients

German visitors check for seriousness before they book. Status:

| | Item | Status |
|---|---|---|
| ✅ | Impressum, Datenschutz, Barrierefreiheit reachable from every page | done |
| ✅ | Clear prices incl. "Endpreise", payment & cancellation terms | done |
| ✅ | Full address, phone, map link, response promise | done |
| ✅ | No cookies, no tracking, no Google Fonts → no cookie banner needed | done |
| ✅ | No healing promises (HWG), disclaimer in footer and FAQ | done |
| ✅ | Fast, mobile-friendly, accessible | done |
| ⏳ | **Own domain + email** (`bremer-klangreise.de`, `info@…`) – a Gmail address looks private/unofficial to many Germans | needs decision |
| ⏳ | **Real, professional photos** of Jadranka and the room; remove stock photos | needs photos |
| ⏳ | **Qualifications** with names: NLP Practitioner/Master (institute, year), Klangschalen training (e.g. Peter Hess), memberships | needs info |
| ⏳ | **Reviews**: Google Business Profile reviews (count + stars), full first names, date | ask clients |
| ⏳ | **Widerrufsbelehrung** for sessions booked online/by phone (14-day withdrawal right for consumers) + short AGB | needs legal check |
| ⏳ | Hansefit partner logo/link (official), Gutscheine (vouchers – very popular in DE) | optional |
| ⏳ | Studio info: floor, steps, how to get there by tram/bus, parking | needs info |
| ⏳ | Rechnung on request, VAT status shown in Impressum | needs info |

## Open points (to confirm with Jadranka)

- **Skype was shut down in May 2025** – the Canva site still says "WhatsApp oder Skype". Texts now say "Videoanruf (z. B. WhatsApp)"; confirm which platform she uses
- Impressum: Kleinunternehmerin (§ 19 UStG) or USt-IdNr.; training/certificates
- Studio accessibility (floor, lift, steps) for the Barrierefreiheit page
- Blog posts are drafts – check tone, facts and the contraindication note (pregnancy, pacemaker, implants)
- FormSubmit transfers data to the USA; an EU form service (e.g. Tally, Belgium) would be cleaner for GDPR

- Title: "Klangtherapeutin" (Instagram) vs. "Musiktherapeutin" (Canva)
- Session languages (DE / EN / SR?) – the EN FAQ currently says DE/EN/SR
- "Eine Stunde Klangreise" timeline (step texts and durations) is a draft – check it matches her sessions
- Impressum details (Kleinunternehmer? USt-IdNr.)
- Own photos: the portrait is a low-res crop (537px) – ask for the original. The beach photo (`jadranka-meer`) is unconfirmed. Offer images are Canva stock
- Domain, e.g. `bremer-klangreise.de`
