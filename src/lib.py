# -*- coding: utf-8 -*-
"""Layout, shared components and helpers for the dvyhun.pp.ua static site."""
import json, os, re, glob, hashlib, html, datetime
from PIL import Image

from data import (SITE, LOCATIONS, PLANS, STATE_FEES, CARS, INSTRUCTORS, TEACHERS, DOCS,
                  HOME_FAQ, SKILLS, DIRECTORIES, COURSE_OPTIONS)
from icons import icon, learner, smile_underline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
E = html.escape


def asset_hash(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def fmt(n):
    return f"{n:,}".replace(",", " ")


_dim = {}


def dim(rel):
    if rel not in _dim:
        with Image.open(os.path.join(ROOT, rel)) as im:
            _dim[rel] = im.size
    return _dim[rel]


class Page:
    """Holds per-page context (relative root etc.)."""

    def __init__(self, path):
        self.path = path  # '' for home, 'kontakty/' etc.
        depth = path.count("/")
        self.R = "../" * depth

    def u(self, p=""):
        return self.R + p

    def pic(self, base, widths, alt, sizes="100vw", cls="", eager=False, ext="webp"):
        """base like 'assets/img/practice/p8581' -> uses -{w}.webp variants."""
        if widths:
            files = [f"{base}-{w}.{ext}" for w in widths]
        else:
            files = [f"{base}.{ext}"]
        srcset = ", ".join(f"{self.u(f)} {dim(f)[0]}w" for f in files)
        big = files[-1]
        w, h = dim(big)
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        c = f' class="{cls}"' if cls else ""
        ss = f' srcset="{srcset}" sizes="{sizes}"' if len(files) > 1 else ""
        return (f'<img{c} src="{self.u(big)}"{ss} width="{w}" height="{h}" alt="{E(alt)}" '
                f'{load} decoding="async">')


# --------------------------------------------------------------------------------------
# Navigation
NAV = [
    ("Курси B", "pidgotovka-vodiyiv-dlya-legkovyh-avtomobiliv/"),
    ("Уроки водіння", "uroky-vodinnya-ternopil/"),
    ("Іспит у ТСЦ", "pidgotovka-do-ekzamenu-drive/"),
    ("Ціни й оплата", "documentu-oplata/"),
    ("Про школу", "about-us/", [
        ("Про нас і команда", "about-us/", "users"),
        ("Відгуки учнів", "vidguky/", "star"),
        ("Блог і поради", "blog/", "book"),
    ]),
    ("Контакти", "kontakty/"),
]


def header(pg):
    items = []
    for it in NAV:
        if len(it) == 3:
            label, href, sub = it
            active = any(pg.path == s[1] for s in sub)
            subs = "".join(
                f'<li><a href="{pg.u(h)}"{" aria-current=\"page\"" if pg.path == h else ""}>{icon(ic, 18)}<span>{l}</span></a></li>'
                for l, h, ic in sub)
            items.append(
                f'<li class="nav__item nav__item--dd{" is-active" if active else ""}">'
                f'<button class="nav__link" type="button" aria-expanded="false" aria-haspopup="true">{label}{icon("chev-down", 16)}</button>'
                f'<ul class="nav__dd">{subs}</ul></li>')
        else:
            label, href = it
            cur = ' aria-current="page"' if pg.path == href else ""
            items.append(f'<li class="nav__item"><a class="nav__link" href="{pg.u(href)}"{cur}>{label}</a></li>')
    drawer_links = []
    for it in NAV:
        if len(it) == 3:
            for l, h, ic in it[2]:
                drawer_links.append((l, h))
        else:
            drawer_links.append((it[0], it[1]))
    dl = "".join(
        f'<li><a href="{pg.u(h)}"{" aria-current=\"page\"" if pg.path == h else ""}>{l}{icon("chev-right", 18)}</a></li>'
        for l, h in [("Головна", "")] + drawer_links)
    return f'''
<a class="skip" href="#main">Перейти до змісту</a>
<header class="hdr" data-hdr>
  <div class="wrap hdr__in">
    <a class="brand" href="{pg.u()}" aria-label="Автошкола «Двигун» — на головну">
      <img src="{pg.u('assets/img/logo-96.webp')}" width="44" height="44" alt="">
      <span class="brand__txt"><b>Двигун</b><small>Автошкола · Тернопіль</small></span>
    </a>
    <nav class="nav" aria-label="Головне меню"><ul class="nav__list">{''.join(items)}</ul></nav>
    <div class="hdr__act">
      <a class="hdr__phone" href="{SITE['phone_href']}">
        <span class="hdr__phone-ic">{icon('phone', 18)}</span>
        <span><b>097 034 91 91</b><small>{SITE['hours_short']}</small></span>
      </a>
      <button class="btn btn--lime btn--sm hdr__cta" type="button" data-open-form>Записатися</button>
      <a class="hdr__call" href="{SITE['phone_href']}" aria-label="Зателефонувати">{icon('phone', 20)}</a>
      <button class="burger" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Відкрити меню">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" hidden>
  <div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Меню сайту">
    <nav aria-label="Мобільне меню"><ul class="drawer__nav">{dl}</ul></nav>
    <div class="drawer__foot">
      <button class="btn btn--lime btn--lg btn--block" type="button" data-open-form>Записатися на навчання</button>
      <a class="btn btn--ghost-dark btn--lg btn--block" href="{SITE['phone_href']}">{icon('phone', 18)} {SITE['phone']}</a>
      <p class="drawer__hours">{icon('clock', 16)} {SITE['hours']}</p>
      {socials('drawer__soc')}
    </div>
  </div>
</div>'''


def socials(cls=""):
    return (f'<div class="soc {cls}">'
            f'<a href="{SITE["telegram"]}" target="_blank" rel="noopener" aria-label="Telegram">{icon("telegram", 20)}</a>'
            f'<a href="{SITE["instagram"]}" target="_blank" rel="noopener" aria-label="Instagram">{icon("instagram", 20)}</a>'
            f'<a href="{SITE["facebook"]}" target="_blank" rel="noopener" aria-label="Facebook">{icon("facebook", 20)}</a>'
            f'</div>')


def footer(pg):
    col = lambda title, links: (f'<div class="ftr__col"><p class="ftr__h">{title}</p><ul>' +
                                "".join(f'<li><a href="{pg.u(h)}">{l}</a></li>' for l, h in links) + '</ul></div>')
    year = datetime.date.today().year
    locs = "".join(
        f'<li><a href="{l["map"]}" target="_blank" rel="noopener">{icon("pin", 18)}<span><b>{l["address"]}</b><small>{l["tag"]}</small></span></a></li>'
        for l in LOCATIONS)
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__top">
      <div class="ftr__brand">
        <a class="brand brand--light" href="{pg.u()}">
          <img src="{pg.u('assets/img/logo-96.webp')}" width="52" height="52" alt="" loading="lazy">
          <span class="brand__txt"><b>Двигун</b><small>Автошкола · Тернопіль</small></span>
        </a>
        <p class="ftr__tag">Обирайте для себе відповідальне водіння! Готуємо водіїв категорії «B» понад 15 років.</p>
        {socials('soc--light')}
      </div>
      {col('Навчання', [('Курси категорії B', 'pidgotovka-vodiyiv-dlya-legkovyh-avtomobiliv/'), ('Уроки водіння', 'uroky-vodinnya-ternopil/'), ('Іспит у ТСЦ і автопарк', 'pidgotovka-do-ekzamenu-drive/'), ('Ціни, документи, оплата', 'documentu-oplata/')])}
      {col('Автошкола', [('Про нас і команда', 'about-us/'), ('Відгуки учнів', 'vidguky/'), ('Блог і поради', 'blog/'), ('Контакти', 'kontakty/')])}
      <div class="ftr__col ftr__contact">
        <p class="ftr__h">Контакти</p>
        <a class="ftr__phone" href="{SITE['phone_href']}">{SITE['phone']}</a>
        <p class="ftr__hours">{SITE['hours']}</p>
        <ul class="ftr__locs">{locs}</ul>
      </div>
    </div>
    <div class="ftr__bot">
      <p>© {year} Автошкола «Двигун». Всі права захищено.</p>
      <ul>
        <li><a href="{pg.u('privacy-policy/')}">Політика конфіденційності</a></li>
        <li><a href="{pg.u('terms/')}">Договір оферти</a></li>
        <li><a href="{pg.u('refund-policy/')}">Оплата та повернення</a></li>
      </ul>
    </div>
  </div>
</footer>
<div class="mbar" data-mbar>
  <a class="mbar__btn" href="{SITE['phone_href']}">{icon('phone', 20)}<span>Дзвінок</span></a>
  <a class="mbar__btn" href="{SITE['telegram']}" target="_blank" rel="noopener">{icon('telegram', 20)}<span>Telegram</span></a>
  <button class="mbar__cta" type="button" data-open-form>Записатися</button>
</div>
{modal(pg)}'''


def lead_form(pg, fid, submit="Отримати консультацію", dark=False, compact=False):
    opts = "".join(f'<option>{E(o)}</option>' for o in COURSE_OPTIONS)
    return f'''
<form class="lead-form{' lead-form--compact' if compact else ''}" data-lead-form novalidate>
  <div class="field">
    <label for="{fid}-name">Ваше ім'я</label>
    <input id="{fid}-name" name="your-name" type="text" autocomplete="name" placeholder="Як до вас звертатися" maxlength="60">
  </div>
  <div class="field">
    <label for="{fid}-phone">Телефон <span aria-hidden="true">*</span></label>
    <input id="{fid}-phone" name="your-phone" type="tel" inputmode="tel" autocomplete="tel" required placeholder="+38 (0__) ___-__-__" aria-describedby="{fid}-phone-err">
    <p class="field__err" id="{fid}-phone-err"></p>
  </div>
  <div class="field">
    <label for="{fid}-course">Що вас цікавить</label>
    <div class="select"><select id="{fid}-course" name="course" data-course-select>{opts}</select>{icon('chev-down', 18)}</div>
  </div>
  <fieldset class="field seg">
    <legend>Коробка передач</legend>
    <div class="seg__row">
      <label><input type="radio" name="gear" value="МКПП" checked><span>Механіка</span></label>
      <label><input type="radio" name="gear" value="АКПП"><span>Автомат</span></label>
      <label><input type="radio" name="gear" value="Ще не знаю"><span>Ще не знаю</span></label>
    </div>
  </fieldset>
  <button class="btn btn--lime btn--lg btn--block" type="submit"><span>{submit}</span>{icon('arrow', 20)}</button>
  <p class="form__note">Зателефонуємо протягом 15 хвилин у робочий час. Надсилаючи форму, ви погоджуєтеся на обробку персональних даних згідно з <a href="{pg.u('privacy-policy/')}">політикою конфіденційності</a>.</p>
  <div class="form__status" role="status" aria-live="polite"></div>
</form>
<div class="form-ok" hidden>
  <div class="form-ok__ic">{icon('check', 28)}</div>
  <p class="form-ok__t">Дякуємо! Заявку отримано</p>
  <p class="form-ok__d">Адміністратор зателефонує вам найближчим часом у робочий час ({SITE['hours_short']}), підкаже дати старту групи й відповість на запитання.</p>
  <a class="btn btn--ghost btn--block" href="{SITE['telegram']}" target="_blank" rel="noopener">{icon('telegram', 18)} Наш Telegram-канал</a>
</div>'''


def modal(pg):
    return f'''
<dialog class="modal" id="lead-modal" aria-labelledby="lead-modal-title">
  <div class="modal__box">
    <button class="modal__x" type="button" data-close-modal aria-label="Закрити">{icon('x', 22)}</button>
    <div class="modal__head">
      {learner(34)}
      <div>
        <p class="modal__title" id="lead-modal-title">Запис на навчання</p>
        <p class="modal__sub" data-modal-sub>Залиште номер — підкажемо дати старту найближчої групи та підберемо графік.</p>
      </div>
    </div>
    {lead_form(pg, 'm')}
  </div>
</dialog>'''


def layout(pg, title, desc, body, schema=None, og_image="assets/img/og-cover.jpg", body_cls="", noindex=False, canonical=None, head_extra=""):
    css = "assets/css/styles.css"
    js = "assets/js/main.js"
    canon = canonical if canonical is not None else SITE["base"] + pg.path
    ld = ""
    if schema:
        for s in (schema if isinstance(schema, list) else [schema]):
            ld += f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n'
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_extra}<script>document.documentElement.classList.add("js")</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{canon}">
<meta property="og:locale" content="uk_UA">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Автошкола «Двигун» Тернопіль">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE['base']}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#111516">
<link rel="icon" href="{pg.u('favicon.ico')}" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="{pg.u('assets/img/icon-192.png')}">
<link rel="apple-touch-icon" href="{pg.u('assets/img/icon-180.png')}">
<link rel="manifest" href="{pg.u('site.webmanifest')}">
<link rel="preload" href="{pg.u('assets/fonts/unbounded-cyrillic.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{pg.u('assets/fonts/manrope-cyrillic.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pg.u(css)}?v={asset_hash(css)}">
{ld}</head>
<body class="{body_cls}">
{header(pg)}
<main id="main">
{body}
</main>
{footer(pg)}
<script src="{pg.u(js)}?v={asset_hash(js)}" defer></script>
</body>
</html>
'''


# --------------------------------------------------------------------------------------
# Shared components

def crumbs(pg, items):
    """items: list of (label, href or None)."""
    li = [f'<li><a href="{pg.u()}">Головна</a></li>']
    for label, href in items:
        if href is None:
            li.append(f'<li aria-current="page">{label}</li>')
        else:
            li.append(f'<li><a href="{pg.u(href)}">{label}</a></li>')
    return f'<nav class="crumbs" aria-label="Хлібні крихти"><ol>{"".join(li)}</ol></nav>'


def crumbs_schema(pg, items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Головна", "item": SITE["base"]}]
    for i, (label, href) in enumerate(items, start=2):
        lst.append({"@type": "ListItem", "position": i, "name": re.sub("<[^>]+>", "", label),
                    "item": SITE["base"] + (href if href is not None else pg.path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}


def sec_head(eyebrow, title, lead="", cls="", center=False, hid=None):
    idattr = f' id="{hid}"' if hid else ""
    return (f'<div class="shead{" shead--center" if center else ""} {cls}">'
            f'{f"<p class=eyebrow>{eyebrow}</p>" if eyebrow else ""}'
            f'<h2{idattr}>{title}</h2>'
            f'{f"<p class=shead__lead>{lead}</p>" if lead else ""}</div>')


def plan_cards(pg, heading=True, hid="prices"):
    cards = []
    for p in PLANS:
        feat = "".join(f'<li>{icon("check", 18)}<span>{f}</span></li>' for f in p["features"])
        badge = f'<span class="plan__badge">{p["badge"]}</span>' if p.get("badge") else ""
        save = f'<p class="plan__save">{icon("zap", 16)} {p["save"]}</p>' if p.get("save") else ""
        note = f'<span class="plan__note">{p["note"]}</span>' if p["note"] else '<span class="plan__note">&nbsp;</span>'
        feat_cls = " plan--featured" if p["id"] == "full" else ""
        cards.append(f'''
<article class="plan{feat_cls} reveal">
  {badge}
  <header class="plan__head">
    <p class="plan__dur">{icon('calendar', 16)} {p['duration']}</p>
    <h3 class="plan__name">{p['name']}</h3>
    <p class="plan__lead">{p['lead']}</p>
  </header>
  <div class="plan__price"><b>{fmt(p['price'])}</b><span>грн</span>{note}</div>
  {save}
  <ul class="plan__list">{feat}</ul>
  <button class="btn {'btn--lime' if p['id'] == 'full' else 'btn--dark'} btn--block" type="button" data-open-form data-course="{E(p['name'] if p['id'] != 'full' else COURSE_OPTIONS[0])}">Записатися на курс {icon('arrow', 18)}</button>
</article>''')
    head = sec_head("Тарифи категорії B", "Оберіть свій формат навчання",
                    "Окремо теорія, лише практика водіння або повний курс під ключ. Ціна фіксується при записі — без прихованих платежів.",
                    center=True) if heading else ""
    return f'''
<section class="sec sec--prices" id="{hid}" aria-label="Вартість навчання">
  <div class="wrap">
    {head}
    <div class="plans">{''.join(cards)}</div>
    <ul class="plans__terms">
      <li>{icon('wallet', 20)}<span><b>Оплата частинами</b> — 2 або 3 рівні платежі без переплат</span></li>
      <li>{icon('qr', 20)}<span><b>QR-код або IBAN</b> — <a href="{pg.u('documentu-oplata/')}#oplata">реквізити для оплати</a></span></li>
      <li>{icon('fuel', 20)}<span><b>Пальне на практиці</b> оплачується окремо</span></li>
      <li>{icon('shield', 20)}<span><b>Гарантія повернення</b> — <a href="{pg.u('refund-policy/')}">умови</a></span></li>
    </ul>
  </div>
</section>'''


def calculator(pg):
    plans = "".join(
        f'<label class="calc__opt"><input type="radio" name="calc-plan" value="{p["price"]}" data-label="{E(p["name"])}"{" checked" if p["id"] == "full" else ""}>'
        f'<span class="calc__opt-in"><span class="calc__radio"></span><span class="calc__opt-t"><b>{p["name"]}</b><small>{p["short"]} · {p["duration"]}</small></span><span class="calc__opt-p">{fmt(p["price"])} грн</span></span></label>'
        for p in PLANS)
    fees = "".join(
        f'<label class="calc__fee"><input type="checkbox" checked data-min="{f["min"]}" data-max="{f["max"]}" data-label="{E(f["name"])}">'
        f'<span class="calc__check">{icon("check", 14)}</span><span>{f["name"]}{f" <small>({f["hint"]})</small>" if f.get("hint") else ""}</span>'
        f'<b>{fmt(f["min"])}{"–" + fmt(f["max"]) if f["max"] != f["min"] else ""} грн</b></label>'
        for f in STATE_FEES)
    return f'''
<section class="sec sec--calc" id="calc" aria-labelledby="calc-title">
  <div class="wrap calc">
    <div class="calc__intro">
      {sec_head('Прозорий бюджет', 'Скільки коштує отримати права в Тернополі', 'Порахуйте повний бюджет: навчання в автошколі та офіційні збори в сервісному центрі МВС. Жодних «сюрпризів» після запису.', hid='calc-title')}
      <form class="calc__form" data-calc onsubmit="return false">
        <fieldset><legend class="calc__legend"><span>1</span> Пакет навчання</legend>{plans}</fieldset>
        <fieldset><legend class="calc__legend"><span>2</span> Державні збори в ТСЦ МВС</legend>{fees}</fieldset>
      </form>
    </div>
    <aside class="calc__sum" aria-live="polite">
      <p class="calc__sum-l">Орієнтовний бюджет</p>
      <p class="calc__total" data-calc-total>13 520 – 13 570 грн</p>
      <ul class="calc__break" data-calc-break></ul>
      <p class="calc__parts" data-calc-parts></p>
      <p class="calc__excl">{icon('info', 16)} Окремо: пальне під час практики та медична довідка 083/о.</p>
      <button class="btn btn--lime btn--lg btn--block" type="button" data-open-form data-calc-cta>Зафіксувати ціну та записатися</button>
      <a class="calc__more" href="{pg.u('documentu-oplata/')}">Документи та способи оплати {icon('arrow', 16)}</a>
    </aside>
  </div>
</section>'''


def journey(pg, steps=None, title="Шлях до посвідчення водія", eyebrow="Крок за кроком", lead="Від заявки до прав категорії «B» — близько 2,5–3 місяців. На кожному етапі ми поруч."):
    steps = steps or [
        ("Запис у групу", "Залишаєте заявку або телефонуєте. Підкажемо дату старту найближчої групи та зарезервуємо місце.", "Сьогодні"),
        ("Теорія ПДР", "64 академічні години: правила, знаки, безпека руху й пробні тести перед іспитом у ТСЦ. Вечірні групи.", "4 тижні"),
        ("Теоретичний іспит", "Комп'ютерний тест на 20 питань у сервісному центрі МВС. Результат діє цілий рік.", "1 день"),
        ("Практика за кермом", "20 занять: спершу автодром, далі — реальний трафік Тернополя й маршрути ТСЦ № 6141.", "8 тижнів"),
        ("Іспит і права", "Готуємо документи, бронюємо талон. Складаєте на тому ж авто, на якому навчалися.", "Фініш"),
    ]
    li = "".join(f'''
<li class="road__step reveal">
  <span class="road__n">{i:02d}</span>
  <span class="road__t">{t}</span>
  <h3>{h}</h3>
  <p>{d}</p>
</li>''' for i, (h, d, t) in enumerate(steps, 1))
    return f'''
<section class="sec sec--road" aria-labelledby="road-title">
  <div class="wrap">
    {sec_head(eyebrow, title, lead, cls='shead--light', hid='road-title')}
    <ol class="road" style="--n:{len(steps)}">{li}</ol>
  </div>
</section>'''


def autopark(pg, heading=True):
    cards = "".join(f'''
<li class="car" data-gear="{c['gear']}">
  <div class="car__img">{pg.pic(f"assets/img/cars/{c['id']}", [480, 900], c['name'], sizes="(max-width: 640px) 80vw, 340px")}</div>
  <div class="car__body">
    <div class="car__top"><h3>{c['name']}</h3>{'<span class="tag tag--new">Новинка</span>' if c.get('new') else ''}</div>
    <ul class="car__spec">
      <li class="car__gear car__gear--{'auto' if c['gear'] == 'АКПП' else 'man'}">{icon('gear', 16)}{c['gear_full']} ({c['gear']})</li>
      <li>{icon('fuel', 16)}Бензин</li>
      <li>{icon('snow', 16)}Кондиціонер</li>
    </ul>
  </div>
</li>''' for c in CARS)
    head = (f'<div class="park__head">{sec_head("Навчальний автопарк", "7 авто — оберіть свою коробку", "Сертифіковані легковики з дублюючими педалями для інструктора та додатковими дзеркалами. Класична механіка або комфортний автомат — залежно від ваших планів.")}'
            f'<div class="park__ctrl"><div class="chips" role="group" aria-label="Фільтр за коробкою передач">'
            f'<button type="button" class="chip is-on" data-gear-filter="all" aria-pressed="true">Усі</button>'
            f'<button type="button" class="chip" data-gear-filter="МКПП" aria-pressed="false">Механіка</button>'
            f'<button type="button" class="chip" data-gear-filter="АКПП" aria-pressed="false">Автомат</button></div>'
            f'<div class="park__arrows"><button type="button" class="arrow-btn" data-scroll="-1" aria-label="Попередні авто">{icon("chev-left", 20)}</button>'
            f'<button type="button" class="arrow-btn" data-scroll="1" aria-label="Наступні авто">{icon("chev-right", 20)}</button></div></div></div>') if heading else ""
    return f'''
<section class="sec sec--park" id="avtopark" aria-label="Навчальний автопарк">
  <div class="wrap">
    {head}
    <ul class="park" data-park tabindex="0" aria-label="Список навчальних автомобілів">{cards}</ul>
  </div>
</section>'''


def reviews_list():
    with open(os.path.join(SRC, "content", "reviews.json"), encoding="utf-8") as f:
        return json.load(f)


def review_card(pg, r):
    txt = "".join(f"<p>{E(p)}</p>" for p in re.split(r"\n+", r["text"]) if p.strip())
    return f'''
<figure class="review reveal">
  <div class="review__stars" aria-label="Оцінка 5 з 5">{icon('star', 16) * 5}</div>
  <blockquote class="review__txt">{txt}</blockquote>
  <figcaption class="review__by">
    <img src="{pg.u('assets/img/reviews/' + r['key'] + '.webp')}" width="44" height="44" alt="" loading="lazy">
    <span><a href="{r['url']}" target="_blank" rel="noopener nofollow">{E(r['name'])}</a><small>Відгук у Google · {r['when']}</small></span>
  </figcaption>
</figure>'''


def rating_card(pg, light=False):
    return f'''
<div class="rating{' rating--light' if light else ''}">
  <div class="rating__g" aria-hidden="true"><svg viewBox="0 0 48 48" width="34" height="34"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 13 4 4 13 4 24s9 20 20 20 20-9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg></div>
  <div class="rating__n"><b>{SITE['rating']}</b><span class="rating__stars">{icon('star', 18) * 5}</span></div>
  <p class="rating__c">{SITE['reviews_count']} відгуків у Google Картах</p>
  <div class="rating__act">
    <a class="btn btn--ghost btn--sm" href="{SITE['google_reviews']}" target="_blank" rel="noopener">Усі відгуки {icon('external', 16)}</a>
    <a class="link" href="{SITE['google_write']}" target="_blank" rel="noopener">Залишити відгук</a>
  </div>
</div>'''


def reviews_section(pg, limit=6, title="Що кажуть випускники", link=True):
    rs = reviews_list()
    order = ["4401e01e", "a83e846a", "384a53fc", "c423c551", "144a0e70", "58900da2", "94b52f9e", "3002e873", "15262d76", "d37cbcbe"]
    rs.sort(key=lambda r: order.index(r["key"]) if r["key"] in order else 99)
    cards = "".join(review_card(pg, r) for r in rs[:limit])
    more = f'<div class="reviews__more"><a class="btn btn--ghost" href="{pg.u("vidguky/")}">Читати всі відгуки {icon("arrow", 18)}</a></div>' if link else ""
    return f'''
<section class="sec sec--reviews" id="vidguky" aria-labelledby="rev-title">
  <div class="wrap">
    <div class="reviews__head">
      {sec_head('Відгуки', title, 'Справжні відгуки з Google Карт — без редагувань і прикрас. Більшість нових учнів приходить до нас за порадою друзів.', hid='rev-title')}
      {rating_card(pg)}
    </div>
    <div class="reviews">{cards}</div>
    {more}
  </div>
</section>'''


def faq_section(pg, items, title="Часті запитання", lead="Відповіді про ціни, розстрочку, документи, вибір МКПП або АКПП та іспити в ТСЦ МВС.", hid="faq"):
    det = "".join(f'''
<details class="faq__item"{' open' if i == 0 else ''}>
  <summary><span>{q}</span><span class="faq__pm" aria-hidden="true"></span></summary>
  <div class="faq__a"><p>{a}</p></div>
</details>''' for i, (q, a) in enumerate(items))
    return f'''
<section class="sec sec--faq" id="{hid}" aria-labelledby="{hid}-title">
  <div class="wrap faq">
    <div class="faq__side">
      {sec_head('Питання та відповіді', title, lead, hid=hid + '-title')}
      <div class="ask">
        <p class="ask__t">Не знайшли відповіді?</p>
        <p class="ask__d">Адміністратор підкаже все про групи, графік та оплату.</p>
        <a class="ask__phone" href="{SITE['phone_href']}">{icon('phone', 18)} {SITE['phone']}</a>
        <button class="btn btn--dark btn--block" type="button" data-open-form>Поставити запитання</button>
      </div>
    </div>
    <div class="faq__list">{det}</div>
  </div>
</section>'''


def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def docs_section(pg, more=True):
    items = "".join(f'''
<li class="doc reveal">
  <span class="doc__ic">{icon(d['icon'], 22)}</span>
  <div><p class="doc__when">{d['when']}</p><h3>{d['title']}</h3><p>{d['text']}</p></div>
</li>''' for d in DOCS)
    link = f'<a class="link" href="{pg.u("documentu-oplata/")}#dokumenty">Зразки копій для ID-картки та паспорта-книжечки {icon("arrow", 16)}</a>' if more else ""
    return f'''
<section class="sec sec--docs" id="dokumenty-short" aria-labelledby="docs-title">
  <div class="wrap docs">
    <div class="docs__side">
      {sec_head('Документи', 'Що потрібно для зарахування', 'Щоб забронювати місце на старті навчання, вистачить копії паспорта й коду. Медичну довідку та фото можна донести до початку практики.', hid='docs-title')}
      <div class="docs__min">{learner(30)}<p><b>Мінімум для запису:</b> паспорт + ідентифікаційний код. Решту — пізніше.</p></div>
      {link}
    </div>
    <ul class="docs__list">{items}</ul>
  </div>
</section>'''


def cta_final(pg, title="Запишіться у найближчу групу", lead="Залиште ім'я та номер — адміністратор зателефонує, підкаже дати старту групи та допоможе підібрати зручний графік.", fid="f"):
    locs = "".join(f'''
<li><span class="cta__loc-ic">{icon('pin', 18)}</span><span><b>{l['address']}</b><small>{l['tag']} · {l['district']}</small></span></li>''' for l in LOCATIONS)
    return f'''
<section class="sec sec--cta" id="zapys" aria-labelledby="cta-title">
  <div class="wrap cta">
    <div class="cta__info">
      <p class="eyebrow eyebrow--lime">Консультація безкоштовна</p>
      <h2 id="cta-title">{title}</h2>
      <p class="cta__lead">{lead}</p>
      <ul class="cta__perks">
        <li>{icon('check', 18)} Підкажемо найближчі дати старту</li>
        <li>{icon('check', 18)} Допоможемо обрати МКПП чи АКПП</li>
        <li>{icon('check', 18)} Зафіксуємо ціну на момент запису</li>
      </ul>
      <div class="cta__quick">
        <a class="cta__phone" href="{SITE['phone_href']}"><small>Або зателефонуйте</small><b>{SITE['phone']}</b></a>
        <a class="cta__tg" href="{SITE['telegram']}" target="_blank" rel="noopener">{icon('telegram', 20)} Telegram</a>
      </div>
      <ul class="cta__locs">{locs}</ul>
    </div>
    <div class="cta__form card-form">
      <p class="card-form__t">Заявка на навчання</p>
      {lead_form(pg, fid)}
    </div>
  </div>
</section>'''


def page_hero(pg, crumbs_items, eyebrow, title, lead, actions="", aside="", cls=""):
    return f'''
<section class="phero {cls}">
  <div class="wrap phero__in">
    <div class="phero__main">
      {crumbs(pg, crumbs_items)}
      <p class="eyebrow">{eyebrow}</p>
      <h1>{title}</h1>
      <p class="phero__lead">{lead}</p>
      {f'<div class="phero__act">{actions}</div>' if actions else ''}
    </div>
    {f'<div class="phero__aside">{aside}</div>' if aside else ''}
  </div>
</section>'''


def std_actions(pg, primary="Записатися на навчання", course=None, second=("Вартість навчання", "documentu-oplata/#prices")):
    dc = f' data-course="{E(course)}"' if course else ""
    s = f'<a class="btn btn--ghost btn--lg" href="{pg.u(second[1])}">{second[0]}</a>' if second else ""
    return f'<button class="btn btn--lime btn--lg" type="button" data-open-form{dc}>{primary} {icon("arrow", 20)}</button>{s}'


def org_schema():
    return {
        "@context": "https://schema.org",
        "@type": "DrivingSchool",
        "@id": SITE["base"] + "#school",
        "name": "Автошкола «Двигун»",
        "alternateName": "Автошкола Двигун Тернопіль",
        "url": SITE["base"],
        "logo": SITE["base"] + "assets/img/icon-512.png",
        "image": SITE["base"] + "assets/img/og-cover.jpg",
        "telephone": "+380970349191",
        "priceRange": "6000–12500 UAH",
        "address": {"@type": "PostalAddress", "streetAddress": "вул. Протасевича, 2", "addressLocality": "Тернопіль", "addressCountry": "UA"},
        "department": [{"@type": "DrivingSchool", "name": "Філія автошколи «Двигун»", "telephone": "+380970349191",
                        "address": {"@type": "PostalAddress", "streetAddress": "вул. Академіка Сахарова, 5Б", "addressLocality": "Тернопіль", "addressCountry": "UA"}}],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "10:00", "closes": "15:00"}],
        "aggregateRating": {"@type": "AggregateRating", "ratingValue": SITE["rating"], "reviewCount": SITE["reviews_count"], "bestRating": "5"},
        "sameAs": [SITE["instagram"], SITE["facebook"], SITE["telegram"]],
    }


def course_schema():
    return {"@context": "https://schema.org", "@type": "Course", "name": "Курси водіння категорії B",
            "description": "Теоретична та практична підготовка водіїв категорії B у Тернополі: теорія ПДР 4 тижні, практика 8 тижнів на МКПП або АКПП.",
            "provider": {"@id": SITE["base"] + "#school"},
            "offers": [{"@type": "Offer", "name": p["name"], "price": p["price"], "priceCurrency": "UAH", "category": "Paid"} for p in PLANS],
            "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Onsite", "location": "Тернопіль, вул. Протасевича, 2"}}


