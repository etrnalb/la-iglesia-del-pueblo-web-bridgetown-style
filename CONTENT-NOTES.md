# Content notes

Content was copied from https://laiglesiadelpueblo.org on 2026-12-13. The English pages (`/en/`) come from https://puebloschurch.org (copied 2026-12-13).
This file tracks what still needs the church's input and every wording change made to their text.

## Camino a un 9 de 10 (road to 9 out of 10)

Rating on 2026-12-14: this Bridgetown-style preview is about **7.5/10**; bridgetown.church is about **9/10**. Layout, type and spacing now match Bridgetown closely, and in some ways ours does better: it is shorter (about 6 screens on a computer against 9), service times and directions sit right under the opening photo, the newest sermon video is featured, and the whole site is in two languages. What is left is **content and launch, not design**. Expected effect: real photos and the filled blanks take it to about 8.5; working forms, the church's own web address and the content cleanup take it to 9.

Items in order of impact. "Church" means someone at the church has to answer or send something; "us" means it can be done here once that arrives.

### 1. Real photos (church, then us): the biggest single gain

Today the 10 photos are stills cut from the church's YouTube videos (see "Fotos de los videos" below). They are soft (video is only 1920 px wide) and almost all show the same thing: a stage under blue light. Bridgetown uses sharp, warm photos of people being a church together (kids, conversations, the neighborhood) plus a few daylight street scenes, and that variety is most of why it feels welcoming.

**How to send them:** upload to the GitHub repo in a folder named `fotos-nuevas` (on an iPhone: open the repo in Safari, then Add file, then Upload files), or copy them into that folder on the computer. Each one is then checked face by face at full size (no one caught mid-word or with eyes squeezed shut), cropped for its spot, resized, saved as JPG + WebP, and swapped into both languages.

**What helps most:** daylight, candid photos of people together (greeting at the door, kids' ministry, Da Spot, young adults, a meal); at least 2000 px wide (any recent phone camera is fine); horizontal, except the tall spot in the home grid. Get the church's OK to publish them, and parents' permission for any photo with children.

| Spot | Best kind of photo | Shape | File now |
|---|---|---|---|
| Home, opening photo | The whole room: stage and congregation together | Wide | `alabanza-escenario` |
| Home, grid next to service times (1) | A singer or worship leader, close | Tall | `coro-piano` |
| Home, grid (2) | A musician, or people greeting each other | Square-ish | `musicos` |
| Home, grid (3) | Kids, teens or a small group | Square-ish | `percusion` |
| Home, band under the grid | The congregation during worship | Wide | `alabanza-congregacion` |
| Home, band by "Ministerios" | Ministries in action: kids, Da Spot, young adults, the school, Radio Aleluya | Wide | `alabanza-banda` |
| Sermones / Sermons | Pastor Ruben preaching (he should sit right of center; the title goes bottom left) | Wide | `predica-pastor-ruben` |
| Visítanos / Visit | The building outside, the entrance, people arriving | Wide | `navidad-congregacion` |
| Ministerios / Ministries | Kids, Da Spot or young adults in action | Wide | `navidad-banda` |
| Eventos / Events | A past event or a full room | Wide | `navidad-escenario` |

Also wanted (dashed "Foto pendiente" frames today): see the photo rows in "Espacios por llenar" below. One daylight outdoor photo (the building, the neighborhood, Pasadena) would also let us add a light band between the dark stage photos, the way Bridgetown uses Portland street scenes.

### 2. Fill in the blanks (church)

The dashed, tinted phrases on the site are placeholders. While they show, the site reads as a preview. All of them are listed in "Espacios por llenar" below. The most visible:
- the **next event** and its flyer (home page and Events page);
- the **Christmas and New Year schedule** (the bar at the top of every page);
- the **kids' ministry, Da Spot and Pueblos Young Adults** details on the Ministries page (question 22).

### 3. Forms that really send (church decides, then us)

The contact and prayer forms open the visitor's email app with the message filled in. On a phone with no email account set up, nothing happens, which feels broken. The church needs a free account with a form service (Formspree, Basin or similar) **owned by the church**, by someone trusted with prayer requests. Then we connect it, add it to the security policy and run a security review. Details in "Formularios" below; where messages go is questions 6 and 12.

### 4. Launch on the church's own address (church decides, then us)

1. **Pick one design:** the original site (`la-iglesia-del-pueblo-web`), the Hallmark preview, or this Bridgetown-style preview. The chosen one is merged into the main site repo, so there is one site, not three. The church's photos and answers then go straight into the final site.
2. **Domain:** point `laiglesiadelpueblo.org` at GitHub Pages. Whoever manages the domain adds the DNS records GitHub lists (four A records for the bare domain, and a CNAME for `www` to `etrnalb.github.io`); then we set the custom domain in the repo and turn on HTTPS. The old WordPress links are already mapped to the new pages (`redirects` in `data/site.json`). `puebloschurch.org` can point to `/en/` later (question 20).
3. **Let search engines in:** remove the `noindex` line from `src/layout.html` (the previews keep it on purpose).
4. **Automatic videos:** turn the 3-hourly YouTube check back on (`.github/workflows/update-videos.yml`; this preview runs it by hand only).
5. **Link previews:** replace `assets/img/og-image.jpg` with a real photo so texted and shared links show a good card.

### 5. Content cleanup (church approves)

- **Tú or usted** (question 14): the home page mixes "Ven… te haremos bien" (tú) and "Conozca… su vida" (usted). Pick one and the whole site is made to match.
- **Wording fixes** (table at the end of this file): about 20 corrections to machine-translated doctrinal text (for example "naturaleza de buceo" to "naturaleza divina"). They are already on the site; please approve or change them.
- **Logo files** (questions 4 and 21): the logos were copied off the old sites and can look soft on phone screens. Original SVG/AI or high-resolution PNG files fix that.
- **English pages** (question 19): written new or combined from puebloschurch.org; someone should read them once.

## Preguntas para la iglesia (questions for the church)

1. ✅ **Answered 2026-12-13: Sunday 12:00 p.m.** **English service time:** the home page says **12:00 p.m.** on Sunday, and the News page says **12:30 p.m.** On puebloschurch.org, the footer says 12:00 p.m., the Calendar page says 12:30 p.m. and Visit Us says "12:30am". The new site uses 12:00 p.m. (edit it in `data/site.json`). Which is right?
2. **Visítanos page** on the old site lists only Sunday 8 & 10 a.m. and Saturday 7 p.m. The Calendario page also lists a **Saturday 8:00 a.m. prayer service**, which the new site includes. Is it still held?
3. **Photo of Pastor Roberto Ruben Villarreal:** now uses a screenshot of a photo taken in the Radio Aleluya studio (added 2026-12-13). Please confirm the church is OK using it, and send the original file if you have it (sharper than a screenshot).
4. **Logos:** we're using the logo PNG from the current site. Please send the original files (SVG/AI/high-res PNG) and any brand colors.
5. **Photos:** real photos of services, worship, kids and ministries would make the site much warmer. The building photo is used now.
6. **Contact email:** forms go to `info@lidp.org` (found on the current site). Is that still monitored? Should prayer requests go elsewhere?
7. **Pueblo's Church (English ministry):** what short description should appear on the Ministries page?
8. **Events:** there is now an Events page (`/eventos/`, `/en/events/`). It is empty until events are added to `data/events.json` (see the README). Please send upcoming events: name, date, start/end time, place, a short description, and whether it is for the Spanish side, the English side or both.
9. **School and radio text** said "durante los últimos quince/trece años", which is out of date. The new text says "desde entonces". OK?
10. **News:** the second article's date reads "3 de julio del 201?" on the old site and was dropped. Know the year?
11. **Prayer page:** the old page was empty. The new intro text and Filipenses 4:6 were added. Please approve or change them.
12. **Prayer requests:** they go to `info@lidp.org`, and the form tells people so. Is there a pastors-only address for prayer requests? Set it as `prayer_email` in `data/site.json`. The checkbox now asks for confidential handling instead of promising "solo para los pastores".
13. **Name spelling:** the history page says "Roberto **Rubén** Villarreal"; the bios say "Ruben". Which is correct?
14. **Tú or usted?** The home page mixes "Conozca… su vida" (usted) with "Ven… te haremos bien" (tú). Should the site use one form throughout?
15. **Historia wording:** "El siguiente servicio las únicas personas allí eran…" reads better as "En el siguiente servicio, las únicas personas allí eran…". OK to change?
17. ✅ **Answered 2026-12-13: no longer held; removed from the site.** **Thursday online service:** puebloschurch.org lists "Thursdays Online: 7:00pm". The new site shows it (Spanish and English). Is it still held, and where do people watch it (Facebook, YouTube)?
18. ✅ **Answered 2026-12-13: Pastor Ruben is the Senior Pastor; both languages updated.** **Pastor Ruben's title:** the Spanish bio says he is **co-pastor** with his father; the English bio on puebloschurch.org says **Senior Pastor**. The English page uses "Senior Pastor" and the Spanish page "Co-pastor". Which is current?
19. **English pages:** the Pueblo's Church site had no text for Prayer, Visit or Events; those English pages were written new, translated from the Spanish pages. Please review them. The English History page combines the Pueblo's Church history with a translation of the Spanish history.
20. **puebloschurch.org:** once the English pages are approved, that domain could point to `/en/` on the new site. OK?
21. **Pueblo's Church logo:** the English pages use the white script logo and the tab icon from puebloschurch.org (added 2026-12-13). Please send the original files if you have them.
16. **Sermon videos:** the Spanish channel often has 2-3 uploads of the same sermon (Saturday live, Sunday 10 a.m. live, pre-recorded). The site keeps the newest one. Is there a version you prefer to show?
22. **Kids, teens and young adults (added 2026-12-14):** the church has a kids' ministry, a teen ministry called **Da Spot**, and **Pueblos Young Adults**. They are now on the Ministries page (Spanish and English) with blanks, and the home page mentions them. For each one please send: a two- or three-line description, ages, day and time, where it meets (room or place), a photo (with parents' permission for minors). Does the kids' ministry have its own name? Do Da Spot and Pueblos Young Adults have logos? Instagram links were added 2026-12-14 (`ministries` in `data/site.json`): Da Spot → @pueblosyouth (the account is named "Pueblo's Youth"; please confirm that is Da Spot), Pueblos Young Adults → @pyahtx.

## Fotos de los videos (photos taken from the church's videos)

This design leans on large photographs. Until the church sends real ones, the photos in `assets/img/fotos/` are stills taken from the church's own YouTube worship videos (Abre los Cielos, Clamo a Cristo, Medley Coritos, the December 13, 2026 service "El Regalo De Su Paz" (the Events photo and the percussion photo), and its English service "The Gift of His Peace", where the Sermons photo of Pastor Ruben is from), cropped to remove the lyrics and the channel logo. Each still was checked at full size so no one is caught mid-word or with an odd expression. Please confirm the church is OK using them, and replace them with real photos when possible (landscape, at least 2000 px wide for the full-width bands).

## Espacios por llenar (fill in the blanks)

The preview marks everything the church still has to send. Blanks in text look like a dashed, tinted phrase; missing photos are dashed frames labelled “Foto pendiente”. When an answer comes in, edit the file named below, rebuild, and the blank disappears.

| Where it shows | What we need | Edit |
|---|---|---|
| Home, service times box | Christmas and New Year's schedule: any changed or extra services (dates and times), or “no changes” | `data/events.json` → `schedule_changes` (or delete the entry) |
| Home “Próximo evento” and the Events page | The next event: name, date, start and end time, place, two or three lines about it, Spanish/English/both | `data/events.json` → replace the `draft` entry with a real one |
| Same | The event's flyer (portrait, 4:5, the one posted on Facebook works) | save under `assets/img/eventos/`, set `image` and `image_alt` |
| Home, about section | Photo: the congregation during worship (with permission) | `data/photo-slots.json` `congregation` → replace `{{ photo:congregation }}` in both home pages |
| Visítanos / Visit | Photo: the main entrance and the parking lot | `entrance` |
| Historia / History | Old photo of the first church on Shaver Street (1981), if one exists | `shaver` |
| Ministerios / Ministries | Photos: a Pueblo's Church service, students in class (parents' permission), the Radio Aleluya studio, the Aleluya TV studio or a broadcast | `english`, `school`, `radio`, `tv` |
| Ministerios / Ministries, "Niños, adolescentes y jóvenes" | Kids' ministry (official name, if any), Da Spot and Pueblos Young Adults: description, ages, day and time, place (Instagram links are in) | `src/pages/ministerios.html` and `src/pages/en/ministries.html`: replace each `[[…]]` with the real text (question 22) |

## Formularios (forms)

Contact and prayer forms currently open the visitor's email app with the message filled in (no server, nothing stored).
To receive submissions directly, pick a form service the church controls (for example Formspree, Basin, or Netlify Forms), then:
- set the form's `action` to the service URL and remove `data-mailto-form`,
- add the service's origin to `form-action` in the CSP (`src/layout.html`),
- have the security-auditor agent review it, since prayer requests are sensitive.

## Wording fixes made to the church's text (please approve)

### Lo que creemos
| Original | New | Why |
|---|---|---|
| "Tu palabra es una luz para mis pies y una luz a mi camino" | "Lámpara es a mis pies tu palabra, y lumbrera a mi camino" (Salmos 119:105, RVR1960) | Machine translation; replaced with the standard Spanish Bible text |
| "Cuanto más lo leemos, lo estudiemos y lo apliquemos, más reflejaremos nuestra vida más de Dios" | "Cuanto más la leemos, la estudiamos y la aplicamos, más reflejará nuestra vida a Dios" | Grammar |
| "detalles o detalles" | "detalles" | Repeated word |
| "Sostiene todo lo que está en Sus manos" | "Sostiene todo en Sus manos" | Clarity |
| "Sostensor" | "Sustentador" | Not a Spanish word |
| "JESUS CHRISTO" | "Jesucristo" | Spelling |
| "sólo hay camino a Dios" | "sólo hay un camino a Dios" | Missing word |
| "naturaleza de buceo" | "naturaleza divina" | Mistranslation ("divine" read as "diving") |
| "se sienta a la diemiyos de Dios Padre" | "se sienta a la diestra de Dios Padre" | Garbled word |
| "volverá … para aquellos … y establecer Su reinado" | "volverá … por aquellos …, y establecerá Su reinado" | Grammar |
| "dondequiera ir" | "dondequiera que vayamos" | Grammar |
| "con quien es" | "con quien Él es" | Clarity |
| "no descuidemos nuestro encuentro juntos" | "no dejando de congregarnos" (Hebreos 10:25, RVR1960) | Standard Bible text |
| "Es importante que nuestro crecimiento espiritual tenga comunión" | "Es importante para nuestro crecimiento espiritual tener comunión" | Grammar |
| "siempre es, … ayudarnos" | "siempre es, … para ayudarnos" | Grammar |

### Credo (Apostles' Creed)
| Original | New |
|---|---|
| "Sufrida bajo Poncio Pilato" | "padeció bajo Poncio Pilato" |
| "a juzgar a los rápidos y a los muertos" | "a juzgar a los vivos y a los muertos" ("quick" mistranslated) |
| "Se levantó de entre los muertos" / "Y se sienta" / "De ahí vendrá" | "resucitó…" / "y está sentado" / "desde allí vendrá" (standard Spanish wording) |

### Historia
- "Iglesia de Pueblo" → "La Iglesia del Pueblo" (consistent name)
- "pasando por su bicicleta" → "pasando en su bicicleta"
- Hechos 5:42: "enseñar y y predicar" → "enseñar y predicar"

### Pastores
- Pastor Roberto's bio: "la Royal Christian School de Pueblo" → "la Escuela Cristiana Real de Pueblo" (same name as elsewhere)

### Noticias
- The old summary said the English service is now at 12:30 p.m.; the new site fills in the current time from `data/site.json` (12:00 p.m.). See question 1.
- The Houston Chronicle photo is used only as the thumbnail for its own article, as on the old site. Don't reuse it elsewhere: the newspaper likely owns the copyright.

### English pages (from puebloschurch.org)
- What We Believe: "validity of the entire Bible" → "the validity…"; "only way to God" → "only one way"; "the opportunity eternal salvation" → "the opportunity of eternal salvation"; "its movement" (Holy Spirit) → "His movement"; small grammar fixes.
- Bible quotes on the English pages use the King James Version (public domain), so the wording is exact: Psalm 119:105, Romans 8:26 and Hebrews 10:25 were paraphrased on the old site; Philippians 4:6, Acts 2:47 and Acts 5:42 match the Spanish pages.
- Creed: "– The Apostles" → "— The Apostles' Creed".
- Pastor Ruben's bio: "Houston Texas" → "Houston, Texas"; split into two paragraphs. Pastor Roberto's English bio is translated from the Spanish one.
- Ministries: "For the last fifteen/thirteen years" → "Since then" (same as the Spanish pages, question 9).
- News: the Chronicle excerpts are replaced by a short summary in our own words, with a link to the article.
- Pastor Ruben's Spanish bio (confirmed by the church, 2026-12-13): "Co-pastor" → "Pastor principal"; "Actualmente es co-pastor de La Iglesia del Pueblo, junto con su padre" → "Actualmente es el pastor principal de La Iglesia del Pueblo y de Pueblo's Church".
