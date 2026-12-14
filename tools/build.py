#!/usr/bin/env python3
"""Build the static site from src/ + data/ into dist/.

Standard library only — no npm, no pip. Run:  python3 tools/build.py
Then preview:                                 python3 -m http.server -d dist 8000

Template syntax (deliberately tiny):
  {{ site.phone }}              value from data/site.json (HTML-escaped)
  {{ svc.english.time }}        a service from data/site.json "services" by its "key"
  {{ page.title }}              value from the page's front matter
  {{> header }}                 include src/partials/header.html
  {{ media:sermones }}          grid of videos from data/media.json
  {{ media:sermones:6 }}        only the first N videos
  {{ media:sermones:rest }}     all but the first (when the first is shown as featured)
  {{ featured:sermones }}       large player for the newest video (lazy-loaded)
  {{ featured:sermones:eager }} same, for when it is at the top of the page
  {{ services:week }}           service times grouped by day (home page opening)
  {{ services }}                service-times list (in the page's language)
  {{ services:compact }}        service times, compact (footer)
  {{ events }}                  upcoming special events from data/events.json
  {{ photo:congregation }}      labelled empty frame for a photo still to come (data/photo-slots.json)
  {{ announcement }}             bar above the header with the schedule changes from data/events.json
  {{ events:cols }}             the next three events in columns (home page)
  {{ events:next }}             home-page section for the next event (with its flyer); empty when none

Fill-in blanks: in data text, [[what goes here]] renders as a marked blank (for facts the
church still has to send). Search the built site for class="blank" to list them.
  {{ json:site.name }}          value as a JSON string literal (for JSON-LD)

Languages: src/pages/*.html is Spanish (served at /slug/), src/pages/en/*.html is English
(served at /en/slug/). site.json "translations" pairs the Spanish and English slugs for the
language switch and hreflang links. In English pages, {{> header }} uses partials/header-en.html
when it exists.

Front matter values (title, description) may use plain {{ site.* }} / {{ svc.* }} tokens too.

Each page in src/pages/*.html starts with front matter:
  <!--
  title: Historia
  description: One sentence for search engines.
  nav: nosotros
  -->
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = ROOT / "data"
DIST = ROOT / "dist"
# Sub-path the site is served from, e.g. "/la-iglesia-del-pueblo-web" on a GitHub Pages
# project URL. Leave empty when the site is on its own domain (laiglesiadelpueblo.org).
BASE = os.environ.get("SITE_BASE", "").rstrip("/")

TOKEN = re.compile(r"\{\{\s*(>?)\s*([\w.:-]+)\s*\}\}")
FRONT = re.compile(r"\A\s*<!--(.*?)-->", re.S)

TOP_NAV = ("inicio", "nosotros", "ministerios", "media", "eventos", "visitanos", "oracion")
SUB_NAV = ("historia", "lo-que-creemos", "pastores", "credo")


class TemplateError(Exception):
    pass


def esc(v) -> str:
    return html.escape(str(v), quote=True)


BLANK = re.compile(r"\[\[([^\[\]]{1,120})\]\]")
BLANK_PREFIX = {"es": "Por confirmar: ", "en": "To be confirmed: "}


def blanks(escaped: str, lang: str) -> str:
    """Turn [[label]] in already-escaped text into a visible fill-in blank."""
    return BLANK.sub(lambda m: f'<span class="blank"><span class="visually-hidden">{BLANK_PREFIX[lang]}</span>'
                               f'{m.group(1)}</span>', escaped)


def text(value, lang: str) -> str:
    """Escape a data string for the page's language and render its blanks."""
    return blanks(esc(pick(value, lang)), lang)


def lookup(ctx: dict, dotted: str):
    cur = ctx
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise TemplateError(f"unknown token {{{{ {dotted} }}}}")
    return cur


def render_video_card(v: dict) -> str:
    vid = esc(v["id"])
    title = esc(v["title"])
    speaker = esc(v.get("speaker", ""))
    return (
        '<article class="video-card">'
        f'<button class="yt-lite" type="button" data-yt="{vid}" data-title="{title}" '
        f'aria-label="Reproducir: {title}">'
        f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" '
        'width="480" height="360" decoding="async">'
        '<span class="yt-lite__play" aria-hidden="true"></span>'
        "</button>"
        '<div class="video-card__body">'
        f'<h3 class="video-card__title">{title}</h3>'
        f'<p class="video-card__meta">{speaker}</p>'
        "</div></article>"
    )


def media_list(media: dict, key: str) -> list:
    items = media.get(key)
    if not isinstance(items, list):
        raise TemplateError(f"data/media.json has no list named {key!r}")
    return items


def render_grid(items: list) -> str:
    cards = "\n".join(render_video_card(v) for v in items)
    return f'<div class="video-grid">\n{cards}\n</div>'


def long_date(iso: str, lang: str) -> str:
    """'2026-12-13' -> '13 de diciembre de 2026' / 'December 13, 2026' ('' if missing or malformed)."""
    try:
        d = datetime.strptime(iso, "%Y-%m-%d")
    except (TypeError, ValueError):
        return ""
    month = MONTHS[lang][d.month - 1]
    return f"{d.day} de {month} de {d.year}" if lang == "es" else f"{month} {d.day}, {d.year}"


def render_featured(media: dict, key: str, eager: bool, lang: str = "es") -> str:
    items = media_list(media, key)
    if not items:
        return ""
    v = items[0]
    vid, title = esc(v["id"]), esc(v["title"])
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    play = "Play" if lang == "en" else "Reproducir"
    date = long_date(v.get("date", ""), lang)
    when = f'<time datetime="{esc(v["date"])}">{esc(date)}</time>' if date else ""
    return (
        '<div class="featured-video">'
        f'<button class="yt-lite yt-lite--featured" type="button" data-yt="{vid}" '
        f'data-title="{title}" aria-label="{play}: {title}">'
        f'<img src="https://i.ytimg.com/vi/{vid}/maxresdefault.jpg" alt="" {loading} '
        'width="1280" height="720" decoding="async">'
        '<span class="yt-lite__play" aria-hidden="true"></span>'
        "</button>"
        f'<p class="featured-video__caption"><strong>{title}</strong>'
        f'<span>{esc(v.get("speaker", ""))}</span>{when}</p>'
        "</div>"
    )


def render_week(site: dict, page_lang: str = "es", notes: list | None = None) -> str:
    """Service times grouped by day, for the home page's opening, after any schedule notes."""
    days: dict = {}
    for s in site["services"]:
        if page_lang == "en":
            day, time, name, lang = s["day_label_en"], s["time_en"], s["name_en"], ""
        else:
            day, time, name = s["day"], s["time"], s["name"]
            lang = ' lang="en"' if s.get("lang") == "en" else ""
        days.setdefault(day, []).append(
            f'<li><span class="week__time">{esc(time)}</span> <span class="week__name"{lang}>{esc(name)}</span></li>'
        )
    groups = "".join(
        f'<div class="week__day"><h3 class="week__dayname">{esc(day)}</h3><ul>{"".join(rows)}</ul></div>'
        for day, rows in days.items()
    )
    note_html = "".join(
        f'<p class="week-note" data-expires="{esc(n["until"].astimezone(timezone.utc).isoformat())}">'
        f'{text(n["text"], page_lang)}</p>'
        for n in (notes or []) if n["audience"] in (page_lang, "both")
    )
    return f'{note_html}<div class="week">{groups}</div>'


def render_services(site: dict, compact: bool, page_lang: str = "es") -> str:
    rows = []
    for s in site["services"]:
        if page_lang == "en":
            day, time, name, lang = s["day_label_en"], s["time_en"], s["name_en"], ""
        else:
            day, time, name = s["day"], s["time"], s["name"]
            lang = ' lang="en"' if s.get("lang") == "en" else ""
        if compact:
            rows.append(f'<li><span class="services-compact__time">{esc(day)} {esc(time)}</span> <span{lang}>{esc(name)}</span></li>')
        else:
            rows.append(
                '<li class="service">'
                f'<span class="service__day">{esc(day)}</span>'
                f'<span class="service__time">{esc(time)}</span>'
                f'<span class="service__name"{lang}>{esc(name)}</span>'
                "</li>"
            )
    cls = "services-compact" if compact else "services"
    return f'<ul class="{cls}">' + "".join(rows) + "</ul>"


# ---------- Events ----------
MONTHS = {
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
           "septiembre", "octubre", "noviembre", "diciembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
}
WEEKDAYS = {
    "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
EVENT_TEXT = {
    "es": {"add": "Agregar a mi calendario", "more": "Más información",
           "empty": "Por ahora no hay eventos especiales programados. Los anunciamos aquí y en nuestras redes sociales."},
    "en": {"add": "Add to my calendar", "more": "More information",
           "empty": "There are no special events scheduled right now. We announce them here and on social media."},
}
EVENT_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,60}")


def fmt_time(dt: datetime, lang: str) -> str:
    h = dt.hour % 12 or 12
    suffix = ("a.m." if dt.hour < 12 else "p.m.") if lang == "es" else ("AM" if dt.hour < 12 else "PM")
    return f"{h}:{dt.minute:02d} {suffix}"


def fmt_date(dt: datetime, lang: str) -> str:
    wd, month = WEEKDAYS[lang][dt.weekday()], MONTHS[lang][dt.month - 1]
    if lang == "es":
        return f"{wd} {dt.day} de {month}"
    return f"{wd}, {month} {dt.day}"


def pick(value, lang: str) -> str:
    """Event text may be {"es": ..., "en": ...} or a plain string used for both."""
    if isinstance(value, dict):
        return str(value.get(lang) or value.get("es") or value.get("en") or "")
    return str(value or "")


def load_events(path: Path, tz: ZoneInfo, now: datetime) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    out, seen = [], set()
    for i, e in enumerate(data.get("events", [])):
        where = f"data/events.json event #{i + 1}"
        eid = e.get("id", "")
        if not EVENT_ID.fullmatch(eid) or eid in seen:
            raise TemplateError(f"{where}: 'id' must be unique, lowercase letters, digits and dashes")
        seen.add(eid)
        if e.get("audience", "both") not in ("es", "en", "both"):
            raise TemplateError(f"{where}: 'audience' must be es, en or both")
        if e.get("image") and (not e["image"].startswith("/assets/img/") or not pick(e.get("image_alt"), "es")):
            raise TemplateError(f"{where}: 'image' must be under /assets/img/ and needs 'image_alt'")
        if not pick(e.get("title"), "es"):
            raise TemplateError(f"{where}: missing 'title'")
        url = e.get("url", "")
        if url and not url.startswith(("https://", "/")):
            raise TemplateError(f"{where}: 'url' must start with https:// or /")
        if e.get("draft"):  # placeholder with [[blanks]]: no date yet, never expires, no .ics
            out.append({**e, "id": eid, "start": None, "end": None, "url": url,
                        "audience": e.get("audience", "both")})
            continue
        try:
            start = datetime.fromisoformat(e["start"]).replace(tzinfo=tz)
            end = datetime.fromisoformat(e["end"]).replace(tzinfo=tz) if e.get("end") else start + timedelta(hours=2)
        except (KeyError, ValueError):
            raise TemplateError(f"{where}: 'start'/'end' must look like 2027-01-23T19:00")
        if end < start:
            raise TemplateError(f"{where}: ends before it starts")
        if end < now:
            continue  # already over
        out.append({**e, "id": eid, "start": start, "end": end, "url": url,
                    "audience": e.get("audience", "both")})
    far = datetime.max.replace(tzinfo=tz)
    return sorted(out, key=lambda x: x["start"] or far)


def load_schedule_changes(path: Path, tz: ZoneInfo, now: datetime) -> list[dict]:
    """Notes shown above the week plate (holiday times, a cancelled service) until 'until'."""
    if not path.exists():
        return []
    out = []
    for i, n in enumerate(json.loads(path.read_text(encoding="utf-8")).get("schedule_changes", [])):
        where = f"data/events.json schedule_changes #{i + 1}"
        try:
            until = datetime.fromisoformat(n["until"]).replace(tzinfo=tz)
        except (KeyError, ValueError):
            raise TemplateError(f"{where}: 'until' must look like 2027-01-02T00:00")
        if not pick(n.get("text"), "es"):
            raise TemplateError(f"{where}: missing 'text'")
        if n.get("audience", "both") not in ("es", "en", "both"):
            raise TemplateError(f"{where}: 'audience' must be es, en or both")
        if until > now:
            out.append({**n, "until": until, "audience": n.get("audience", "both")})
    return out


def events_for(events: list, lang: str) -> list:
    return [e for e in events if e["audience"] in (lang, "both")]


def event_page(lang: str) -> str:
    return "/en/events/" if lang == "en" else "/eventos/"


def event_when(e: dict, lang: str) -> str:
    if e["draft"]:
        return text(e.get("when") or BLANK_WHEN[lang], lang)
    s, en = e["start"], e["end"]
    if s.date() == en.date():
        when = f"{fmt_date(s, lang)} · {fmt_time(s, lang)} – {fmt_time(en, lang)}"
    else:
        when = f"{fmt_date(s, lang)}, {fmt_time(s, lang)} – {fmt_date(en, lang)}, {fmt_time(en, lang)}"
    return f'<time datetime="{esc(s.isoformat())}">{esc(when[0].upper() + when[1:])}</time>'


BLANK_WHEN = {"es": "[[Fecha y hora]]", "en": "[[Date and time]]"}


def event_links(e: dict, lang: str, extra: str = "") -> str:
    t = EVENT_TEXT[lang]
    links = []
    if not e["draft"]:
        links.append(f'<a class="link-arrow" href="{event_page(lang)}{esc(e["id"])}.ics" download>{t["add"]}</a>')
    if e["url"]:
        ext = ' target="_blank" rel="noopener noreferrer"' if e["url"].startswith("https://") else ""
        links.append(f'<a class="link-arrow" href="{esc(e["url"])}"{ext}>{t["more"]}</a>')
    links.append(extra)
    return "".join(links)


def event_flyer(e: dict, lang: str, cls: str) -> str:
    """The event's flyer, or a marked empty frame when the church hasn't sent one yet."""
    if e.get("image"):
        return (f'<figure class="{cls}"><img src="{esc(e["image"])}" alt="{esc(pick(e["image_alt"], lang))}" '
                f'loading="lazy" decoding="async"></figure>')
    label = {"es": "Flyer del evento", "en": "Event flyer"}[lang]
    return photo_slot(label, {"es": "Imagen vertical, 4:5", "en": "Portrait image, 4:5"}[lang], lang, cls)


def photo_slot(label: str, hint: str, lang: str, cls: str = "") -> str:
    """An empty, labelled frame where one of the church's own photos goes."""
    pending = {"es": "Foto pendiente", "en": "Photo needed"}[lang]
    return (f'<figure class="photo-slot {cls}"><div class="photo-slot__frame">'
            f'<span class="photo-slot__tag">{pending}</span>'
            f'<span class="photo-slot__label">{esc(label)}</span>'
            f'<span class="photo-slot__hint">{esc(hint)}</span></div></figure>')


def render_events(events: list, lang: str) -> str:
    t = EVENT_TEXT[lang]
    items = []
    for e in events_for(events, lang):
        e = {**e, "draft": bool(e.get("draft"))}
        if e["draft"]:
            stamp, date_block = "", ('<div class="event__date" aria-hidden="true">'
                                     f'<span class="event__month">{"Fecha" if lang == "es" else "Date"}</span>'
                                     '<span class="event__day">—</span></div>')
        else:
            s, en = e["start"], e["end"]
            stamp = f' data-end="{esc(en.astimezone(timezone.utc).isoformat())}"'
            date_block = ('<div class="event__date" aria-hidden="true">'
                          f'<span class="event__month">{esc(MONTHS[lang][s.month - 1][:3])}</span>'
                          f'<span class="event__day">{s.day}</span></div>')
        parts = [
            f'<li class="event{" event--flyer" if e.get("image") else ""}"{stamp}>', date_block,
            '<div class="event__body">',
            f'<h3 class="event__title">{text(e["title"], lang)}</h3>',
            f'<p class="event__when">{event_when(e, lang)}</p>',
        ]
        if e.get("location"):
            parts.append(f'<p class="event__where">{text(e["location"], lang)}</p>')
        if pick(e.get("description"), lang):
            parts.append(f'<p>{text(e["description"], lang)}</p>')
        links = event_links(e, lang)
        parts.append((f'<p class="event__links">{links}</p>' if links else "") + "</div>")
        if e.get("image"):
            parts.append(event_flyer(e, lang, "event__flyer"))
        parts.append("</li>")
        items.append("".join(parts))
    hidden = " hidden" if items else ""
    listing = f'<ol class="event-list">{"".join(items)}</ol>' if items else ""
    return (f'<div class="events" data-events>{listing}'
            f'<p class="events__empty" data-events-empty{hidden}>{esc(t["empty"])}</p></div>')


ANNOUNCE_CLOSE = {"es": "Cerrar aviso", "en": "Close notice"}


def render_announcement(notes: list, lang: str) -> str:
    """A thin bar above the header for holiday times or a cancelled service. Empty when none."""
    mine = [n for n in notes if n["audience"] in (lang, "both")]
    if not mine:
        return ""
    until = min(n["until"] for n in mine).astimezone(timezone.utc).isoformat()
    text_html = " ".join(f"<span>{text(n['text'], lang)}</span>" for n in mine)
    return (f'<div class="announce" role="region" aria-label="{"Aviso" if lang == "es" else "Notice"}" '
            f'data-expires="{esc(until)}" data-announce><p>{text_html}</p>'
            f'<button class="announce__close" type="button" data-announce-close hidden>'
            f'<span aria-hidden="true">×</span><span class="visually-hidden">{ANNOUNCE_CLOSE[lang]}</span></button></div>')


def render_event_cols(events: list, lang: str) -> str:
    """Up to three upcoming events side by side, the way a notice board lists them."""
    t = EVENT_TEXT[lang]
    cols = []
    for e in events_for(events, lang)[:3]:
        e = {**e, "draft": bool(e.get("draft"))}
        stamp = "" if e["draft"] else f' data-end="{esc(e["end"].astimezone(timezone.utc).isoformat())}"'
        parts = [f'<li class="event-col event"{stamp}>']
        if e.get("image"):
            parts.append(event_flyer(e, lang, "event-col__flyer"))
        parts.append(f'<h3 class="event-col__title">{text(e["title"], lang)}</h3>')
        if pick(e.get("description"), lang):
            parts.append(f'<p>{text(e["description"], lang)}</p>')
        label = {"es": ("Fecha", "Lugar"), "en": ("When", "Where")}[lang]
        parts.append(f'<p><strong>{label[0]}:</strong> {event_when(e, lang)}</p>')
        if e.get("location"):
            parts.append(f'<p><strong>{label[1]}:</strong> {text(e["location"], lang)}</p>')
        links = event_links(e, lang)
        if links:
            parts.append(f'<p class="event__links">{links}</p>')
        parts.append("</li>")
        cols.append("".join(parts))
    hidden = " hidden" if cols else ""
    listing = f'<ul class="event-cols">{"".join(cols)}</ul>' if cols else ""
    return (f'<div class="events" data-events>{listing}'
            f'<p class="events__empty" data-events-empty{hidden}>{esc(t["empty"])}</p></div>')


NEXT_TEXT = {
    "es": {"title": "Próximo evento", "all": "Todos los eventos"},
    "en": {"title": "Coming up", "all": "All events"},
}


def render_next_event(events: list, lang: str) -> str:
    """Home-page section for the next event, with its flyer. Empty when nothing is planned."""
    mine = events_for(events, lang)
    if not mine:
        return ""
    e = {**mine[0], "draft": bool(mine[0].get("draft"))}
    t = NEXT_TEXT[lang]
    expires = "" if e["draft"] else f' data-expires="{esc(e["end"].astimezone(timezone.utc).isoformat())}"'
    body = [f'<h3 class="next-event__title">{text(e["title"], lang)}</h3>',
            f'<p class="next-event__when">{event_when(e, lang)}</p>']
    if e.get("location"):
        body.append(f'<p class="next-event__where">{text(e["location"], lang)}</p>')
    if pick(e.get("description"), lang):
        body.append(f'<p class="next-event__text">{text(e["description"], lang)}</p>')
    links = event_links(e, lang)
    if links:
        body.append(f'<p class="event__links">{links}</p>')
    return (f'<section class="section next-event" aria-labelledby="next-event-title"{expires}>'
            '<div class="container"><header class="section__header section__header--row">'
            f'<h2 id="next-event-title" class="section__title">{t["title"]}</h2>'
            f'<a class="link-arrow" href="{event_page(lang)}">{t["all"]}</a></header>'
            f'<div class="next-event__grid">{event_flyer(e, lang, "next-event__flyer")}'
            f'<div class="next-event__body">{"".join(body)}</div></div></div></section>')


def ics_text(value: str) -> str:
    return (value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\\n").replace("\n", "\\n"))


def ics_fold(line: str) -> str:
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def render_ics(e: dict, lang: str, site: dict, stamp: datetime) -> str:
    utc = lambda d: d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    page_url = site["url"].rstrip("/") + event_page(lang)
    desc = pick(e.get("description"), lang)
    location = pick(e.get("location"), lang) or site["address"]["full"]
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{site['name']}//Website//{lang.upper()}",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "BEGIN:VEVENT",
        f"UID:{e['id']}@laiglesiadelpueblo.org", f"DTSTAMP:{utc(stamp)}",
        f"DTSTART:{utc(e['start'])}", f"DTEND:{utc(e['end'])}",
        f"SUMMARY:{ics_text(pick(e['title'], lang))}", f"LOCATION:{ics_text(location)}",
    ]
    if desc:
        lines.append(f"DESCRIPTION:{ics_text(desc)}")
    lines += [f"URL:{page_url}", "END:VEVENT", "END:VCALENDAR"]
    return "\r\n".join(ics_fold(l) for l in lines) + "\r\n"


def json_literal(value) -> str:
    # Safe inside <script type="application/ld+json">: "</" can't close the tag.
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def parse_front(text: str) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        raise TemplateError("missing front matter comment")
    meta = {}
    for line in m.group(1).strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def render_plain(text: str, ctx: dict) -> str:
    """Fill {{ a.b }} tokens with unescaped values (front matter; escaped later on output)."""
    def sub(m: re.Match) -> str:
        if m.group(1) or ":" in m.group(2):
            raise TemplateError(f"only plain value tokens allowed in front matter: {m.group(0)}")
        return str(lookup(ctx, m.group(2)))
    return TOKEN.sub(sub, text)


def render(text: str, ctx: dict, partials: dict, depth: int = 0) -> str:
    if depth > 5:
        raise TemplateError("partials nested too deeply")

    def sub(m: re.Match) -> str:
        is_partial, name = m.group(1), m.group(2)
        if is_partial:
            lang = ctx.get("page", {}).get("lang", "es")
            if lang != "es" and f"{name}-{lang}" in partials:
                name = f"{name}-{lang}"          # e.g. header-en.html on English pages
            if name not in partials:
                raise TemplateError(f"unknown partial {name!r}")
            return render(partials[name], ctx, partials, depth + 1)
        parts = name.split(":")
        kind = parts[0]
        if kind == "media" and len(parts) in (2, 3):
            items = media_list(ctx["media"], parts[1])
            if len(parts) == 3:
                if parts[2] == "rest":          # everything after the featured (first) video
                    items = items[1:]
                elif parts[2].isdigit():
                    items = items[: int(parts[2])]
                else:
                    raise TemplateError(f"bad option in {m.group(0)}")
            return render_grid(items)
        if kind == "featured" and len(parts) in (2, 3):
            return render_featured(ctx["media"], parts[1], parts[2:] == ["eager"], ctx["page"]["lang"])
        if name == "services:week":
            return render_week(ctx["site"], ctx["page"]["lang"])
        if name == "announcement":
            return render_announcement(ctx["schedule_changes"], ctx["page"]["lang"])
        if name == "events:cols":
            return render_event_cols(ctx["events"], ctx["page"]["lang"])
        if name == "events:next":
            return render_next_event(ctx["events"], ctx["page"]["lang"])
        if kind == "photo" and len(parts) == 2:
            slot = ctx["photo_slots"].get(parts[1])
            if not slot:
                raise TemplateError(f"no photo slot '{parts[1]}' in data/photo-slots.json")
            lang = ctx["page"]["lang"]
            return photo_slot(pick(slot["label"], lang), pick(slot.get("hint", ""), lang), lang, slot.get("class", ""))
        if name in ("services", "services:compact"):
            return render_services(ctx["site"], name.endswith(":compact"), ctx["page"]["lang"])
        if name == "events":
            return render_events(ctx["events"], ctx["page"]["lang"])
        if kind == "json" and len(parts) == 2:
            return json_literal(lookup(ctx, parts[1]))
        if kind == "raw" and len(parts) == 2:  # trusted, build-generated values only
            return str(lookup(ctx, parts[1]))
        if len(parts) != 1:
            raise TemplateError(f"unknown token {m.group(0)}")
        return esc(lookup(ctx, name))

    return TOKEN.sub(sub, text)


def with_base(text: str) -> str:
    """Prefix root-relative URLs with BASE (no-op when BASE is empty)."""
    if not BASE:
        return text
    for attr in ('href="/', 'src="/', 'srcset="/', 'url=/', '"src": "/', '"start_url": "/'):
        text = text.replace(attr, attr[:-1] + BASE + "/")
    return text.replace(BASE + "//", "//")  # leave protocol-relative URLs alone


def nav_state(nav: str, slug: str) -> tuple[dict, dict]:
    top = {k: "" for k in TOP_NAV}
    sub = {k: "" for k in SUB_NAV}
    if nav == "nosotros":
        top["nosotros"] = " data-current"          # styling only; the real link gets aria-current
    elif nav in top:
        top[nav] = ' aria-current="page"'
    if slug in sub:
        sub[slug] = ' aria-current="page"'
    return top, sub


def page_path(lang: str, slug: str) -> str:
    prefix = "/en" if lang == "en" else ""
    return f"{prefix}/" if slug == "index" else f"{prefix}/{slug}/"


def counterpart(site: dict, lang: str, slug: str) -> str | None:
    """Slug of the same page in the other language, if there is one."""
    pairs = site.get("translations", {})
    if lang == "es":
        return pairs.get(slug)
    return next((es for es, en in pairs.items() if en == slug), None)


def seo_links(site_url: str, path: str, slug: str, alternates: dict) -> str:
    if slug == "404":
        return '<meta name="robots" content="noindex">'
    root = site_url.rstrip("/")
    url = esc(root + path)
    out = [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">']
    for lang, p in sorted(alternates.items()):
        out.append(f'<link rel="alternate" hreflang="{lang}" href="{esc(root + p)}">')
    if "es" in alternates:
        out.append(f'<link rel="alternate" hreflang="x-default" href="{esc(root + alternates["es"])}">')
    return "\n  ".join(out)


LANG_INFO = {
    "es": {"favicon": "/assets/img/favicon-32.png", "touch_icon": "/assets/img/apple-touch-icon.png",
           "locale": "es_US", "skip": "Saltar al contenido", "switch_label": "English",
           "switch_lang": "en", "switch_title": "Read this page in English"},
    "en": {"favicon": "/assets/img/favicon-pueblos-32.png", "touch_icon": "/assets/img/apple-touch-icon-pueblos.png",
           "locale": "en_US", "skip": "Skip to content", "switch_label": "Español",
           "switch_lang": "es", "switch_title": "Leer esta página en español"},
}


def main() -> int:
    site = json.loads((DATA / "site.json").read_text(encoding="utf-8"))
    media = json.loads((DATA / "media.json").read_text(encoding="utf-8"))
    slots_file = DATA / "photo-slots.json"
    photo_slots = json.loads(slots_file.read_text(encoding="utf-8")).get("slots", {}) if slots_file.exists() else {}
    partials = {p.stem: p.read_text(encoding="utf-8") for p in (SRC / "partials").glob("*.html")}
    layout = (SRC / "layout.html").read_text(encoding="utf-8")
    svc = {s["key"]: s for s in site["services"] if s.get("key")}
    tz = ZoneInfo(site.get("timezone", "America/Chicago"))
    now = datetime.now(tz)
    events_file = DATA / "events.json"
    try:
        events = load_events(events_file, tz, now) if events_file.exists() else []
        schedule_changes = load_schedule_changes(events_file, tz, now)
    except TemplateError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 1

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "assets", DIST / "assets")
    for f in (SRC / "static").glob("*"):
        (DIST / f.name).write_text(with_base(f.read_text(encoding="utf-8")), encoding="utf-8")

    pages = [("es", p) for p in sorted((SRC / "pages").glob("*.html"))]
    pages += [("en", p) for p in sorted((SRC / "pages" / "en").glob("*.html"))]
    urls = []
    errors = 0
    for lang, page in pages:
        slug = page.stem
        path = page_path(lang, slug)
        try:
            meta, body = parse_front(page.read_text(encoding="utf-8"))
            body = blanks(body, lang)  # [[label]] in a page renders a fill-in blank
            base_ctx = {"site": site, "svc": svc}
            meta = {k: render_plain(v, base_ctx) for k, v in meta.items()}
            other_lang = LANG_INFO[lang]["switch_lang"]
            other = counterpart(site, lang, slug)
            if slug != "404" and other is None and slug not in site.get("translations", {}).values() \
                    and slug not in site.get("translations", {}):
                raise TemplateError("add this page to 'translations' in data/site.json")
            alternates = {lang: path}
            if other:
                alternates[other_lang] = page_path(other_lang, other)
            info = LANG_INFO[lang]
            switch_href = alternates.get(other_lang, page_path(other_lang, "index"))
            switch = (f'<a class="lang-switch" href="{esc(switch_href)}" hreflang="{other_lang}" '
                      f'lang="{other_lang}" title="{esc(info["switch_title"])}">{esc(info["switch_label"])}</a>')
            es_slug = slug if lang == "es" else (other or "")
            top, sub = nav_state(meta.get("nav", ""), es_slug)
            ctx = {
                "site": site,
                "svc": svc,
                "media": media,
                "events": events,
                "schedule_changes": schedule_changes,
                "photo_slots": photo_slots,
                "page": {**meta, "path": path, "lang": lang, "locale": info["locale"],
                         "skip": info["skip"], "home": page_path(lang, "index"),
                         "favicon": info["favicon"], "touch_icon": info["touch_icon"],
                         "brand": site["name_en"] if lang == "en" else site["name"],
                         "seo": seo_links(site["url"], path, slug, alternates),
                         "switch": switch},
                "nav": top,
                "sub": sub,
                "year": str(date.today().year),
            }
            inner = render(body, ctx, partials)
            # Insert the rendered body directly so data values are never rendered twice.
            marker = "\x00CONTENT\x00"
            out = render(layout, ctx, {**partials, "__content": marker}).replace(marker, inner)
        except TemplateError as e:
            print(f"ERROR {page.relative_to(SRC)}: {e}", file=sys.stderr)
            errors += 1
            continue
        dest = DIST / "404.html" if slug == "404" else DIST / path.lstrip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(with_base(out), encoding="utf-8")
        if slug != "404":
            urls.append(site["url"].rstrip("/") + path)

    # "Add to my calendar" files for each upcoming event, per language.
    for lang in ("es", "en"):
        folder = DIST / event_page(lang).strip("/")
        folder.mkdir(parents=True, exist_ok=True)
        for e in events_for(events, lang):
            if e.get("draft"):
                continue
            (folder / f"{e['id']}.ics").write_bytes(render_ics(e, lang, site, now).encode("utf-8"))

    # Old WordPress URLs -> new pages (GitHub Pages has no server redirects).
    for old, new in site.get("redirects", {}).items():
        d = DIST / old
        d.mkdir(parents=True, exist_ok=True)
        target = esc(new)
        canonical = esc(site["url"].rstrip("/") + new)
        (d / "index.html").write_text(with_base(
            '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
            f'<title>Redirigiendo…</title><meta http-equiv="refresh" content="0; url={target}">'
            f'<link rel="canonical" href="{canonical}"><meta name="robots" content="noindex"></head>'
            f'<body><p><a href="{target}">Continuar</a></p></body></html>\n'), encoding="utf-8")

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{esc(u)}</loc></url>" for u in urls]
    sitemap.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {site['url'].rstrip('/')}/sitemap.xml\n", encoding="utf-8")

    print(f"Built {len(pages) - errors} pages into {DIST.relative_to(ROOT)}/" + (f" (base {BASE})" if BASE else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
