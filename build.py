#!/usr/bin/env python3
"""Static site builder for The Brickyard on Main (brickyardonmain.com).

PREVIEW (default): noindex/nofollow everywhere, robots.txt disallows all, no CNAME,
no analytics. Deployed to https://thesgtpepper.github.io/brickyardonmain/

GO LIVE: flip LIVE_MODE = True, rebuild, push. That writes CNAME (www.brickyardonmain.com),
removes noindex, writes robots.txt + sitemap.xml, switches canonicals and turns on GA4.
(DNS must then be pointed at GitHub Pages separately.)
"""
LIVE_MODE = False   # <-- the one-line launch switch

import json, os, re, shutil, html as H
from bs4 import BeautifulSoup, Comment

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "prod")
LIVE_DOMAIN = "www.brickyardonmain.com"
SITE_URL = f"https://{LIVE_DOMAIN}" if LIVE_MODE else "https://thesgtpepper.github.io/brickyardonmain"
GA4_ID = "G-8FEVBR9G9G"   # existing GA4 property from the live site; only emitted when LIVE_MODE

exec(open(os.path.join(ROOT, "content", "sitecopy.py"), encoding="utf-8").read())
MAN = {v["slug"]: v for v in json.load(open(os.path.join(ROOT, "assets", "manifest.json"))).values() if "error" not in v}
IDX = json.load(open(os.path.join(ROOT, "content", "idx.json")))
ORDER = json.load(open(os.path.join(ROOT, "content", "page_order.json")))
POSTS = json.load(open(os.path.join(ROOT, "content", "posts.json")))
BLOG_ORDER = json.load(open(os.path.join(ROOT, "content", "blog_order.json")))

PHONE_DISPLAY, PHONE_TEL = "(740) 251-2559", "+17402512559"
EMAIL = "hello@brickyardonmain.com"
ADDRESS = ("135 South Main Street", "Marion, OH 43302")
MAPS = "https://www.google.com/maps/place/The+Brickyard+on+Main/@40.5879096,-83.1289626,15z/data=!4m6!3m5!1s0x88391bda659527a7:0x28c0ad435dab78bb!8m2!3d40.5879096!4d-83.1289626!16s%2Fg%2F11h1hrlhm2"
SOCIAL = [("Instagram", "https://www.instagram.com/brickyardonmain/"), ("Facebook", "https://www.facebook.com/brickyardonmain/"), ("TikTok", "https://www.tiktok.com/@thebrickyard")]
HB_PID = "5ce1fbaf278ecd58e6021c55"   # live HoneyBook placement (company PID)

# images that are logos / text graphics, not photography
NON_PHOTO = {IDX[i] for i in (0, 4, 5, 6, 7, 29, 78, 118, 166, 220)} | {s for s in MAN if "screen-shot" in s or "signature" in s or "til-death" in s}
def I(n): return IDX[n]
def photos_for(page, skip=()):
    return [s for s in ORDER.get(page, []) if s not in NON_PHOTO and s in MAN and s not in skip]

USED = set()
REL = ""   # set per page

def u(path):
    """Relative URL for an internal path like 'weddings/' or '' (home) or 'contact-us/#inquire'."""
    if path.startswith(("http", "mailto:", "tel:", "#")): return path
    path = path.lstrip("/")
    return (REL + path) or "./"

def esc(s): return H.escape(s, quote=True)

def pic(slug, alt="", cls="", sizes="100vw", eager=False, ratio=None):
    m = MAN[slug]; USED.add(slug); f = m["files"]
    srcset = ", ".join(f"{u('img/' + f[k])} {k[4:]}w" for k in ("webp800", "webp1600") if k in f)
    if "webp800" in f and "webp1600" in f:
        srcset = f"{u('img/' + f['webp800'])} 800w, {u('img/' + f['webp1600'])} {min(1600, m['w'])}w"
    elif "webp1600" in f:
        srcset = f"{u('img/' + f['webp1600'])} {m['w']}w"
    load = 'fetchpriority="high" loading="eager"' if eager else 'loading="lazy"'
    alt = alt or m.get("alt") or "The Brickyard on Main wedding venue in Marion, Ohio"
    alt = re.sub(r"\bbrickard\b", "Brickyard", alt, flags=re.I)
    style = f' style="aspect-ratio:{ratio}"' if ratio else ""
    return (f'<picture class="{cls}"><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="{u("img/" + f["fallback"])}" width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}" {load} decoding="async"{style}></picture>')

def big(slug):
    f = MAN[slug]["files"]; USED.add(slug)
    return u("img/" + f.get("webp1600", f["fallback"]))

# ---------------------------------------------------------------- layout
NAV = [("Weddings", "weddings/"), ("Venues", "venues/"), ("Events", "corporate-events/"), ("Gallery", "photos/"),
       ("What You Get", "inclusions/"), ("FAQ", "faq/"), ("About", "about/"), ("Blog", "blog/")]

def head(title, desc, path, og_img=None, extra=""):
    robots = "" if LIVE_MODE else '<meta name="robots" content="noindex, nofollow">\n'
    canon = SITE_URL + "/" + path
    og = SITE_URL + "/img/" + MAN[og_img]["files"]["fallback"] if og_img else SITE_URL + "/img/" + MAN[I(2)]["files"]["fallback"]
    ga = ""
    if LIVE_MODE and GA4_ID:
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
              f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Brickyard on Main">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1c1a18">
<link rel="icon" type="image/png" sizes="32x32" href="{u('brand/favicon-32.png')}">
<link rel="apple-touch-icon" href="{u('brand/apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Jost:wght@300;400;500;600&display=swap">
<link rel="stylesheet" href="{u('assets/site.css')}?v={CSS_VER}">
{extra}{ga}
</head>
"""

def header(active):
    links = "".join(f'<li><a href="{u(p)}"{" aria-current=\"page\"" if active == p else ""}>{n}</a></li>' for n, p in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <div class="bar">
    <a class="brand" href="{u('')}" aria-label="The Brickyard on Main — home"><img src="{u('brand/logo-white.png')}" width="402" height="179" alt="The Brickyard — 135 South Main"></a>
    <nav class="nav" aria-label="Main"><ul>{links}</ul></nav>
    <div class="bar-cta">
      <a class="tel" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
      <a class="btn btn-solid btn-sm" href="{u('contact-us/#inquire')}">Book a Tour</a>
      <button class="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="mnav" data-menu><span></span><span></span></button>
    </div>
  </div>
  <div class="mnav" id="mnav" hidden>
    <ul>{links}<li><a href="https://urban501.com/" rel="noopener">URBAN501 ↗</a></li></ul>
    <div class="mnav-foot"><a class="btn btn-solid" href="{u('contact-us/#inquire')}">Inquire / Book a Tour</a><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL}</a></div>
  </div>
</header>
"""

def footer():
    soc = "".join(f'<a href="{h}" rel="noopener" target="_blank">{n}</a>' for n, h in SOCIAL)
    cols = "".join(f'<li><a href="{u(p)}">{n}</a></li>' for n, p in NAV + [("Shotgun Ceremony", "shotgun-ceremony/"), ("Photo Ops", "shots/"), ("Contact", "contact-us/")])
    return f"""<section class="cta-band">
  <div class="wrap">
    <p class="eyebrow light">Ready to learn more?</p>
    <h2 class="display light">Let’s do this thing.</h2>
    <p class="lede light">Reach out to learn more about our packages, pricing, date availability, and tour availability.</p>
    <div class="btns center"><a class="btn btn-light" href="{u('contact-us/#inquire')}">Inquire / Book a Tour</a><a class="btn btn-ghost-light" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a></div>
  </div>
</section>
<footer class="site-footer">
  <div class="wrap fgrid">
    <div>
      <img class="flogo" src="{u('brand/logo-white.png')}" width="402" height="179" alt="The Brickyard — 135 South Main" loading="lazy">
      <p class="small">At Brickyard on Main in Marion, Ohio, we celebrate love in all its beautiful forms, embracing diversity and inclusion to create a welcoming space where every love story is honored and cherished.</p>
    </div>
    <div>
      <h3>Visit</h3>
      <p><a href="{MAPS}" rel="noopener" target="_blank">{ADDRESS[0]}<br>{ADDRESS[1]}</a></p>
      <p><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p class="soc">{soc}</p>
    </div>
    <div>
      <h3>Explore</h3>
      <ul class="flinks">{cols}</ul>
    </div>
    <div>
      <h3>Sister venue</h3>
      <p><a href="https://urban501.com/" rel="noopener">URBAN501 ↗</a><br><span class="small">322 W. Center Street, Marion</span></p>
    </div>
  </div>
  <div class="wrap fbase small"><span>© The Brickyard on Main</span><span><a href="{u('privacy-policy/')}">Privacy Policy</a></span></div>
</footer>
<div class="mbar"><a href="tel:{PHONE_TEL}">Call</a><a class="hi" href="{u('contact-us/#inquire')}">Inquire / Book a Tour</a></div>
<div class="lb" data-lb hidden><button class="lb-x" aria-label="Close">×</button><button class="lb-p" aria-label="Previous">‹</button><img alt=""><button class="lb-n" aria-label="Next">›</button></div>
<script src="{u('assets/site.js')}?v={CSS_VER}" defer></script>
</body></html>
"""

def honeybook_block(heading=True):
    h = f"""<p class="eyebrow">Let’s do this</p><h2 class="display">Inquire &amp; book a tour</h2>
<p class="lede">Reach out to learn more about our packages, pricing, date availability, and tour availability.</p>""" if heading else ""
    return f"""<section class="section inquire" id="inquire">
  <div class="wrap inquire-grid">
    <div class="inquire-copy">
      {h}
      <ul class="contact-list">
        <li><span>Call</span><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
        <li><span>Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><span>Visit</span><a href="{MAPS}" rel="noopener" target="_blank">{ADDRESS[0]}, {ADDRESS[1]}</a></li>
      </ul>
    </div>
    <div class="hb-wrap">
      <div class="hb-p-{HB_PID}-1"></div>
      <img height="1" width="1" style="display:none" src="https://www.honeybook.com/p.png?pid={HB_PID}" alt="">
      <noscript><p>Our inquiry form needs JavaScript. Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call {PHONE_DISPLAY}.</p></noscript>
      <p class="hb-fallback small">Form not loading? Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
    </div>
  </div>
</section>
<script>(function(h,b,s,n,i,p,e,t){{h._HB_=h._HB_||{{}};h._HB_.pid=i;t=b.createElement(s);t.type="text/javascript";t.async=!0;t.src=n;e=b.getElementsByTagName(s)[0];e.parentNode.insertBefore(t,e);}})(window,document,"script","https://widget.honeybook.com/assets_users_production/websiteplacements/placement-controller.min.js","{HB_PID}");</script>
"""

def page_hero(slug, eyebrow, title, sub="", cls="", pos="center"):
    return f"""<section class="phero {cls}">
  {pic(slug, sizes="100vw", eager=True, cls="phero-img")}
  <div class="phero-shade"></div>
  <div class="wrap phero-copy" style="--pos:{pos}">
    <p class="eyebrow light">{eyebrow}</p>
    <h1 class="display light">{title}</h1>
    {f'<p class="lede light">{sub}</p>' if sub else ''}
  </div>
</section>"""

def gallery(slugs, cls="masonry"):
    items = "".join(f'<a class="g-item" href="{big(s)}" data-lbi>{pic(s, sizes="(max-width:700px) 50vw, 33vw")}</a>' for s in slugs)
    return f'<div class="{cls}" data-gallery>{items}</div>'

PAGES = {}   # path -> html
def emit(path, title, desc, body, active=None, og=None, extra_head=""):
    global REL
    depth = path.count("/")
    REL = "../" * depth
    html = head(title, desc, path, og, extra_head) + "<body>\n" + header(active) + f'<main id="main">{body()}</main>\n' + footer()
    PAGES[path] = html

def paras(lst, cls=""): return "".join(f'<p class="{cls}">{esc(p)}</p>' for p in lst)

# ---------------------------------------------------------------- pages
def home():
    t = "".join(f'<figure class="quote"><blockquote>“{esc(q)}”</blockquote><figcaption>— {esc(a)}</figcaption></figure>' for q, a in TESTIMONIALS)
    real = [("the-warricks", "The Warricks", "Jayden & Blake", I(21)), ("the-magnos", "The Magnos", "Kelsey & Andrew", I(9)), ("the-cullens", "The Cullens", "Paul & Leah", I(10))]
    rw = "".join(f'<a class="rw-card" href="{u(p + "/")}">{pic(s, sizes="(max-width:700px) 100vw, 33vw", ratio="4/5")}<span class="rw-meta"><span class="eyebrow light">{c}</span><span class="rw-title">{n}</span><span class="rw-more">Read the story →</span></span></a>' for p, n, c, s in real)
    press = "".join(f'<img src="{u("img/" + MAN[I(i)]["files"]["fallback"])}" width="{MAN[I(i)]["w"]}" height="{MAN[I(i)]["h"]}" alt="{a}" loading="lazy">' for i, a in ((4, "The Knot Best of Weddings 2022"), (6, "The Knot"), (5, "WeddingWire"), (7, "The Columbus Dispatch")))
    for i in (4, 5, 6, 7): USED.add(I(i))
    strip = [I(n) for n in (14, 15, 12, 51, 38, 16, 46, 55)]
    return f"""
<section class="hero">
  {pic(I(2), sizes="100vw", eager=True, cls="hero-img", alt="Couple under string lights in the alley beside The Brickyard on Main")}
  <div class="hero-shade"></div>
  <div class="wrap hero-copy">
    <p class="eyebrow light">The Brickyard on Main · Downtown Marion, Ohio</p>
    <h1 class="display xl light">Love <em>looks good</em><br>on you.</h1>
    <p class="lede light">A sophisticated urban-style wedding venue — metropolitan modernity meets historic refinement.</p>
    <div class="btns"><a class="btn btn-light" href="{u('contact-us/#inquire')}">Schedule a Tour</a><a class="btn btn-ghost-light" href="{u('weddings/')}">Celebrate Your Love</a></div>
  </div>
</section>

<section class="section intro">
  <div class="wrap split">
    <div class="split-copy">
      <p class="eyebrow">Built for love</p>
      <h2 class="display">Bold. Modern. <em>Chic.</em></h2>
      <p class="lede">Located in downtown Marion, Ohio, The Brickyard On Main is a sophisticated urban-style wedding venue. This property flawlessly combines metropolitan modernity with historic refinement, making it the perfect space to celebrate life’s most precious moments.</p>
      <a class="link" href="{u('venues/')}">Explore the space →</a>
    </div>
    <div class="split-media duo">
      {pic(I(45), sizes="(max-width:900px) 60vw, 30vw", cls="duo-a", ratio="4/5")}
      {pic(I(51), sizes="(max-width:900px) 45vw, 22vw", cls="duo-b", ratio="2/3")}
    </div>
  </div>
</section>

<section class="facts">
  <div class="wrap facts-grid">
    <div><span class="num">225</span><span class="lbl">guest capacity</span></div>
    <div><span class="num">1830s</span><span class="lbl">limestone &amp; brick history</span></div>
    <div><span class="num">BYO</span><span class="lbl">bring any caterer you’d like</span></div>
    <div><span class="num">9AM</span><span class="lbl">rental time starts</span></div>
  </div>
</section>

<section class="section casey">
  <div class="wrap split rev">
    <div class="split-media">{pic(I(3), sizes="(max-width:900px) 100vw, 45vw", ratio="4/5", alt="Casey Hoffman, Chief Amazement Officer at The Brickyard on Main")}</div>
    <div class="split-copy">
      <p class="eyebrow">Chief Amazement Officer</p>
      <h2 class="display">I’m Casey.</h2>
      <p>I’m your go-to person at The Brickyard. I have a knack for understanding what couples envision, and I love turning those ideas into reality. I like to keep things laid back and warm in every planning meeting, helping you create your dream wedding experience. I can not wait to get to know you and help bring every detail you’ve been dreaming about to life!</p>
      <p class="sig">– Casey</p>
      <a class="btn btn-solid" href="{u('contact-us/#inquire')}">Talk to Casey</a>
    </div>
  </div>
</section>

<section class="press"><div class="wrap"><p class="eyebrow center">You may have seen us featured in</p><div class="press-row">{press}</div></div></section>

<section class="section quotes">
  <div class="wrap">
    <p class="eyebrow center">That’s what she said.</p>
    <h2 class="display center">Candid testimonials from real couples</h2>
    <div class="quote-grid">{t}</div>
  </div>
</section>

<section class="section dark rw">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow light">Real weddings</p><h2 class="display light">Get the story. Get ideas. <em>Get inspired.</em></h2></div><a class="link light" href="{u('blog/')}">All stories →</a></div>
    <div class="rw-grid">{rw}</div>
  </div>
</section>

<section class="strip" aria-label="Gallery preview">{''.join(f'<a href="{u("photos/")}">{pic(s, sizes="(max-width:700px) 50vw, 25vw", ratio="1/1")}</a>' for s in strip)}</section>
<div class="center pad-sm"><a class="btn btn-solid" href="{u('photos/')}">View our gallery</a></div>

<section class="section promo">
  <div class="wrap promo-grid">
    <a class="promo-card" href="https://urban501.com/" rel="noopener">
      {pic(I(181), sizes="(max-width:900px) 100vw, 50vw", ratio="4/3", alt="The courtyard at URBAN501 under string lights")}
      <div class="promo-copy"><p class="eyebrow">Not your vibe?</p><h3 class="display sm">Check out our new venue</h3>
      <ul class="ticks"><li>Fresh New Intimate Space</li><li>Dedicated Cocktail Lounge</li><li>Gorgeous Outdoor Courtyard</li></ul><span class="link">Explore URBAN501 →</span></div>
    </a>
    <a class="promo-card" href="{u('shotgun-ceremony/')}">
      {pic(I(76), sizes="(max-width:900px) 100vw, 50vw", ratio="4/3")}
      <div class="promo-copy"><p class="eyebrow">A simple mini-mony?</p><h3 class="display sm">Our Shotgun Ceremony may be for you</h3>
      <p>Fast, Intimate, Unforgettable: Skip The Courthouse And Tie The Knot In Style With Up To 20 Of Your Favorite People. Behold: Our Shotgun Ceremony.</p><span class="link">Learn more →</span></div>
    </a>
  </div>
</section>
{honeybook_block()}
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"EventVenue","name":"The Brickyard on Main","url":SITE_URL+"/","telephone":"+1-740-251-2559","email":EMAIL,"maximumAttendeeCapacity":225,"address":{"@type":"PostalAddress","streetAddress":ADDRESS[0],"addressLocality":"Marion","addressRegion":"OH","postalCode":"43302","addressCountry":"US"},"geo":{"@type":"GeoCoordinates","latitude":40.5879096,"longitude":-83.1289626},"sameAs":[h for _,h in SOCIAL]})}</script>
"""

def about():
    g = photos_for("about", skip={I(33), I(3)})
    return page_hero(I(13), "About our venue", "Meet the <em>dream team</em>") + f"""
<section class="section">
  <div class="wrap split">
    <div class="split-media">{pic(I(33), sizes="(max-width:900px) 100vw, 45vw", ratio="4/5", alt="Casey Hoffman")}</div>
    <div class="split-copy">
      <p class="eyebrow">Chief Amazement Officer</p>
      <h2 class="display">Meet Casey Hoffman</h2>
      <p>Casey is the beating heart of Brickyard on Main in Marion, OH. With an intuitive understanding of couples’ dreams, Casey turns visions into reality. She brings warmth and attentiveness to every planning meeting, helping couples craft their perfect wedding experience.</p>
      <p>Casey’s expertise goes beyond venue management; she’s a trusted confidante and a steadfast support during your wedding journey. Her passion and attention to detail ensure that each wedding at Brickyard on Main is a celebration filled with love and enchantment.</p>
      <p>Allow Casey Hoffman to guide you in creating a day that mirrors your love story, making it a celebration that echoes with joy and forever memories.</p>
      <a class="btn btn-solid" href="{u('contact-us/#inquire')}">Talk to Casey</a>
    </div>
  </div>
</section>
<section class="mission"><div class="wrap narrow center"><p class="eyebrow">Mission statement</p><p class="display md">Creating destinations for life’s best memories and defining Marion as a place to gather and celebrate.</p></div></section>
<section class="section"><div class="wrap">{gallery(g)}</div></section>
"""

def weddings():
    rates = "".join(f'<div class="rate"><p class="eyebrow">{n}</p><p class="rate-when">{w}</p><dl>' + "".join(f"<div><dt>{d}</dt><dd>{p}</dd></div>" for d, p in rows) + "</dl></div>" for n, w, rows in RATES)
    g = photos_for("weddings", skip={I(59), I(185), I(188)})
    return page_hero(I(59), "Chic downtown weddings", "Insanely fun urban vibes <em>without the big city price tag</em>") + f"""
<section class="section">
  <div class="wrap narrow center">
    <p class="eyebrow">An incredible experience from start to finish</p>
    <p class="lede big">When it comes to planning and bringing your vision to life, The Brickyard is all about elevating every detail and surpassing expectations. Whether you lean towards a casual affair, embrace black-tie elegance, or fall somewhere in between, The Brickyard is your versatile venue that caters to all styles.</p>
  </div>
</section>
<section class="section stone" id="rates">
  <div class="wrap">
    <p class="eyebrow center">Wedding rates</p>
    <h2 class="display center">Pick your season</h2>
    <div class="rates">{rates}</div>
    <p class="center small muted">Reach out to learn more about our packages, pricing, date availability, and tour availability.</p>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="split-media">{pic(I(185), sizes="(max-width:900px) 100vw, 45vw", ratio="4/5")}</div>
    <div class="split-copy"><p class="eyebrow">Say “I do” outside</p><h2 class="display">The Courtyard</h2>
      <p>For those seeking to exchange vows on-site, The Brickyard offers a wonderful option with our enchanting outdoor courtyard. If you’re looking to infuse a city vibe into your special day, we’ve got you covered with a trendy alley just steps away from our venue, complete with charming string lights overhead.</p></div>
  </div>
</section>
<section class="section">
  <div class="wrap split rev">
    <div class="split-media">{pic(I(188), sizes="(max-width:900px) 100vw, 45vw", ratio="4/5")}</div>
    <div class="split-copy"><p class="eyebrow">Cheers to that</p><h2 class="display">Bar Services</h2>
      <p>We’ll do what we can to get the party started with our well-stocked bar, thoughtfully designed with multiple access points. Tailoring to your preferences, we offer open bars at a flat cost per head or cash bars with options like soda, beer, wine, and mixed drinks.</p>
      <a class="link" href="{u('inclusions/')}">See everything that’s included →</a></div>
  </div>
</section>
<section class="section dark">
  <div class="wrap">
    <p class="eyebrow light center">Take a look around</p>
    <button class="yt" data-yt="N-kCY_vl1qg" data-start="31" aria-label="Play The Brickyard on Main video">{pic(I(14), sizes="(max-width:1100px) 100vw, 1100px", ratio="16/9")}<span class="yt-play" aria-hidden="true"></span></button>
  </div>
</section>
<section class="section"><div class="wrap">{gallery(g)}</div></section>
"""

def venues():
    imgs = {"brickyard": [I(54), I(14)], "urban501": [I(180), I(181), I(182)], "dock": [I(183), I(184)]}
    out = []
    for i, v in enumerate(VENUES):
        ims = imgs[v["key"]]
        media = f'<div class="v-media">{pic(ims[0], sizes="(max-width:900px) 100vw, 50vw", ratio="4/5")}' + (f'<div class="v-thumbs">' + "".join(pic(s, sizes="25vw", ratio="1/1") for s in ims[1:]) + "</div>" if len(ims) > 1 else "") + "</div>"
        more_href = v["more"][1] if v["more"][1].startswith("http") else u(v["more"][1])
        out.append(f"""<section class="section venue {'rev' if i % 2 else ''}" id="{v['key']}">
  <div class="wrap vgrid">
    {media}
    <div class="v-copy">
      <p class="eyebrow">{v['kicker']}</p><h2 class="display">{v['name']}</h2>
      <p class="lede">{v['intro']}</p>
      <details open><summary>Venue space</summary>{paras(v['space'].split(chr(10)+chr(10)))}</details>
      <details><summary>Best suited for</summary><p>{v['suited']}</p></details>
      <details><summary>{v['whyh']}</summary><p>{v['why']}</p></details>
      <a class="btn btn-solid" href="{more_href}">{v['more'][0]}</a>
    </div>
  </div>
</section>""")
    return page_hero(I(50), "Our venues", "Choose your vibe <em>for your wedding or event</em>") + "".join(out)

def inclusions():
    items = "".join(f'<div class="inc"><span class="inc-n">{i+1:02d}</span><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for i, (h, p) in enumerate(INCLUSIONS))
    g = photos_for("inclusions", skip={I(53)})
    return page_hero(I(53), "What you get", "Included with your wedding or event <em>at The Brickyard on Main</em>") + f"""
<section class="section"><div class="wrap"><div class="inc-grid">{items}</div></div></section>
<section class="section"><div class="wrap">{gallery(g, "row")}</div></section>
"""

def faq():
    def block(name, items):
        return f'<div class="faq-group"><h2 class="display sm">{name}</h2>' + "".join(f'<details class="qa"><summary>{esc(q)}</summary>{paras(a)}</details>' for q, a in items) + "</div>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(a)}} for q, a in FAQ_VENUE + FAQ_PLAN]}
    g = photos_for("faq", skip={I(46)})[:6]
    return page_hero(I(46), "Celebrate in style", "Your personal handbook <em>to a celebration for the books</em>", pos="top") + f"""
<section class="section"><div class="wrap faq-wrap">{block("The Venue", FAQ_VENUE)}{block("Plan Your Event", FAQ_PLAN)}</div></section>
<section class="section"><div class="wrap">{gallery(g, "row")}</div></section>
<script type="application/ld+json">{json.dumps(ld)}</script>
"""

def corporate():
    g = photos_for("corporate-events", skip={I(43)})
    return page_hero(I(45), "Corporate &amp; private events", "Seamlessly curated <em>from beginning to end</em>") + f"""
<section class="section">
  <div class="wrap split">
    <div class="split-copy">
      <p class="eyebrow">More than wedding receptions</p>
      <h2 class="display">Your next gathering, <em>elevated</em></h2>
      <p class="lede">Here at The Brickyard, we do more than wedding receptions. Whether you’re looking for a new venue for your holiday party, corporate training, company meeting, celebration of life, or fundraiser – we’re more than equipped to accommodate!</p>
      <p>Utilize our full bar or any one of the amenities we offer to help simplify and streamline the set-up and planning process.</p>
      <div class="btns"><a class="btn btn-solid" href="{u('contact-us/#inquire')}">Plan your event</a><a class="btn btn-ghost" href="{u('venues/')}">Compare spaces</a></div>
    </div>
    <div class="split-media">{pic(I(43), sizes="(max-width:900px) 100vw, 45vw", ratio="4/5")}</div>
  </div>
</section>
<section class="section"><div class="wrap">{gallery(g, "row")}</div></section>
"""

def shotgun():
    return page_hero(I(76), "Get hitched without a hitch", "The Shotgun <em>Ceremony</em>", pos="top") + f"""
<section class="section">
  <div class="wrap narrow center">
    <div class="chips"><span>One hour</span><span>20 guests</span><span>Officiant</span><span>Ceremony</span><span>Witness</span></div>
    <p class="display md">Skip the courthouse and tie the knot in style with up to 20 of your favorite people.</p>
    <p class="lede">For just $475, get an officiant, choice of indoor or outdoor vows at Urban501 for up to one hour, and we’ll even throw in a witness if you need one.</p>
    <p>Shoot us a message or give us a call to grab your spot Monday to Thursday – it’s the easy, laid-back way to make it official. Perfect for vow-renewals, elopements, or simply a budget friendly way to tie the knot!</p>
    <p class="eyebrow">Available Monday – Thursdays only</p>
    <div class="btns center"><a class="btn btn-solid" href="{u('contact-us/#inquire')}">Book now</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a></div>
  </div>
</section>
"""

def photos():
    g = photos_for("photos", skip={I(56)})
    seen = set(g)
    for p in ("home", "weddings", "venues"):
        for s in photos_for(p):
            if s not in seen and s not in {I(3), I(33), I(8)}: g.append(s); seen.add(s)
    return page_hero(I(56), "Gallery", "Feast your <em>eyes</em>") + f"""
<section class="section"><div class="wrap">{gallery(g)}<p class="center pad-sm"><a class="link" href="{u('shots/')}">Great photo spots near The Brickyard →</a></p></div></section>
"""

def contact():
    return page_hero(I(42), "Let’s do this", "Contact our <em>dream team</em>", "Reach out to learn more about our packages, pricing, date availability, and tour availability.") + honeybook_block(heading=False) + f"""
<section class="section stone"><div class="wrap split">
  <div class="split-copy"><p class="eyebrow">Find us</p><h2 class="display">Downtown Marion, Ohio</h2>
  <p class="lede">{ADDRESS[0]}<br>{ADDRESS[1]}</p>
  <p>Downtown’s main parking lot is diagonal right behind The Brickyard. In all, there are 229 public parking spaces within two blocks.</p>
  <div class="btns"><a class="btn btn-solid" href="{MAPS}" rel="noopener" target="_blank">Open in Google Maps</a><a class="btn btn-ghost" href="{u('faq/')}">Read the FAQ</a></div></div>
  <div class="split-media">{pic(I(2), sizes="(max-width:900px) 100vw, 45vw", ratio="4/3")}</div>
</div></section>
"""

def real_wedding(slug):
    d = REAL[slug]
    g = photos_for(slug)
    hero = g[0] if slug != "the-cullens" else I(10)
    rest = [s for s in g if s != hero]
    return page_hero(hero, "Brickyard lookbook · " + d["tag"], d["title"], d["couple"], pos="top") + f"""
<section class="section"><div class="wrap narrow">{paras(d['vibe'], 'lede')}</div></section>
<section class="section stone"><div class="wrap story">
  <div><p class="eyebrow">Meet the couple</p><h2 class="display">{d['couple']}</h2></div>
  <div><h3>The Love Story</h3><p>{esc(d['love'])}</p><h3>The Engagement Story</h3><p>{esc(d['engage'])}</p></div>
</div></section>
<section class="section"><div class="wrap"><p class="eyebrow center">Feast your eyes</p><h2 class="display center">Get ideas. <em>Get inspired.</em></h2>{gallery(rest)}</div></section>
{more_stories(slug)}
"""

def more_stories(cur):
    cards = [("the-warricks", "The Warricks", I(21)), ("the-magnos", "The Magnos", I(9)), ("the-cullens", "The Cullens", I(10)), ("ceremony-inspiration", "Ceremony Inspiration", I(187)), ("real-weddings-andrea-trent", "Andrea & Trent", I(193))]
    c = "".join(f'<a class="mini" href="{u(p + "/")}">{pic(s, sizes="(max-width:700px) 50vw, 20vw", ratio="4/5")}<span>{n}</span></a>' for p, n, s in cards if p != cur)
    return f'<section class="section stone"><div class="wrap"><p class="eyebrow center">More real weddings</p><div class="minis">{c}</div></div></section>'

def ceremony():
    d = CEREMONY; w = REAL["the-warricks"]
    g = photos_for("ceremony-inspiration", skip={I(187)})
    return page_hero(I(187), d["kicker"], d["title"]) + f"""
<section class="section"><div class="wrap narrow">{paras(d['paras'][:3], 'lede')}</div></section>
<section class="section"><div class="wrap">{gallery(g[:4], "row")}</div></section>
<section class="section"><div class="wrap narrow center"><p class="lede">{esc(d['paras'][3])}</p><p class="display md">{d['close'][0]}</p><p class="eyebrow">{d['close'][1]}</p></div></section>
<section class="section stone"><div class="wrap story">
  <div><p class="eyebrow">The Warricks · Meet the couple</p><h2 class="display">{w['couple']}</h2><a class="link" href="{u('the-warricks/')}">See the full lookbook →</a></div>
  <div><h3>The Love Story</h3><p>{esc(w['love'])}</p><h3>The Engagement Story</h3><p>{esc(w['engage'])}</p></div>
</div></section>
<section class="section"><div class="wrap"><p class="eyebrow center">Feast your eyes</p>{gallery(g[4:])}</div></section>
{more_stories('ceremony-inspiration')}
"""

def andrea():
    d = ANDREA
    g = photos_for("real-weddings-andrea-trent")
    hero = I(207) if I(207) in g else g[0]
    return page_hero(hero, d["kicker"], d["title"], d["sub"], pos="top") + f"""
<section class="section"><div class="wrap narrow center">{paras(d['paras'], 'lede')}
<p class="small muted">{d['credit']}</p>
<div class="btns center"><a class="btn btn-solid" href="{u('contact-us/#inquire')}">Book The Brickyard for your wedding</a><a class="btn btn-ghost" href="{u('weddings/')}">Learn more about weddings here</a></div></div></section>
<section class="section"><div class="wrap">{gallery([s for s in g if s != hero])}</div></section>
{more_stories('real-weddings-andrea-trent')}
"""

def shots():
    by_num = {}
    for s in MAN:
        m = re.match(r"202206-(\d+)-the-brickyard-on-main-wedding-venue-in-marion-oh$", s)
        if m: by_num[m.group(1)] = s
    cards = "".join(f'<a class="shot" href="{link}" rel="noopener" target="_blank">{pic(by_num[n], sizes="(max-width:700px) 100vw, 33vw", ratio="4/3", alt="Wedding photo spot near The Brickyard on Main")}<span>{esc(cap)} <em>Open map ↗</em></span></a>' for n, cap, link in SHOTS if n in by_num)
    return page_hero(by_num["38"], "Photo ops", "Great wedding photo spots <em>close to The Brickyard</em>", "Click on an image to pull up the location on Google Maps!") + f'<section class="section"><div class="wrap"><div class="shots">{cards}</div></div></section>'

def privacy():
    body = open(os.path.join(ROOT, "content", "privacy.html"), encoding="utf-8").read()
    body = clean_article(body)
    return f'<section class="section top-pad"><div class="wrap narrow prose"><p class="eyebrow">Legal</p><h1 class="display">Privacy Policy</h1>{body}</div></section>'

# ---------------------------------------------------------------- blog
SPECIAL_BLOG = {"the-warricks": ("The Warricks", "A chic urban romance at The Brickyard.", I(21)),
                "the-magnos": ("The Magnos", "Modern elegance mixed with joyful exuberance.", I(9)),
                "the-cullens": ("The Cullens", "The epitome of a chic, urban celebration.", I(10)),
                "ceremony-inspiration": ("Ceremony Inspiration", "Your cool & cozy ceremony spot at The Brickyard on Main.", I(187)),
                "real-weddings-andrea-trent": ("Real Weddings: Andrea & Trent", "A real wedding at The Brickyard on Main.", I(193))}
POST_BY = {p["slug"]: p for p in POSTS}
FALLBACK_THUMBS = [I(n) for n in (45, 14, 15, 12, 51, 13, 41, 55, 30, 61, 54, 186, 50, 16, 24, 47)]
def post_thumb(p, i):
    return p["imgs"][0] if p["imgs"] else FALLBACK_THUMBS[i % len(FALLBACK_THUMBS)]

KNOWN_INTERNAL = set()
def map_internal(path):
    p = path.split("#")[0].split("?")[0].strip("/")
    if p == "": return u("")
    if p in KNOWN_INTERNAL: return u(p + "/")
    if p in REDIRECTS: return u(p + "/")
    return u("")

def clean_article(html):
    s = BeautifulSoup(html, "html.parser")
    for a in s.find_all("a"):
        if a.get("data-int") is not None:
            a["href"] = map_internal(a["data-int"]); del a["data-int"]
        elif (a.get("href") or "").startswith("#"):
            a.unwrap()
        elif a.get("href"):
            a["rel"] = "noopener"; a["target"] = "_blank"
    for img in s.find_all("img"):
        sl = img.get("data-slug")
        if sl in MAN: img.replace_with(BeautifulSoup(pic(sl, img.get("alt", ""), sizes="(max-width:800px) 100vw, 760px"), "html.parser"))
        else: img.decompose()
    # drop dead TOC blocks
    for p in s.find_all("p"):
        if p.get_text(strip=True).lower().startswith("table of contents"):
            nxt = p.find_next_sibling()
            if nxt is not None and nxt.name in ("ul", "ol"): nxt.decompose()
            p.decompose()
    changed = True
    while changed:
        changed = False
        for t in s.find_all(["p", "h2", "h3", "h4", "li", "ul", "ol", "strong", "em", "div", "figure", "blockquote"]):
            if not t.get_text(strip=True) and not t.find(["img", "picture"]):
                t.decompose(); changed = True
    for d in s.find_all("div"): d.unwrap()
    out = str(s)
    out = out.replace("for the guys to hang out", "for your crew to hang out").replace("hundreds of brides", "hundreds of couples")
    out = re.sub(r"\bhandicap accessible\b", "accessible", out)
    return out

def post_page(p):
    body = clean_article(p["html"])
    hero = p["imgs"][0] if p["imgs"] else None
    return f"""<section class="section top-pad"><div class="wrap narrow">
<p class="eyebrow"><a href="{u('blog/')}">Blog</a></p><h1 class="display">{esc(p['h1'])}</h1></div></section>
<section class="section"><div class="wrap narrow prose">{body}</div></section>
<section class="section stone"><div class="wrap narrow center"><p class="eyebrow">Looking for a wedding venue for your big day?</p><h2 class="display">If you like what you see, book The Brickyard.</h2><div class="btns center"><a class="btn btn-solid" href="{u('contact-us/#inquire')}">Get in touch</a><a class="btn btn-ghost" href="{u('weddings/')}">Wedding details</a></div></div></section>"""

def blog_index():
    cards = []
    order = BLOG_ORDER + [p["slug"] for p in POSTS if p["slug"] not in BLOG_ORDER]
    for i, sl in enumerate(order):
        if sl in SPECIAL_BLOG:
            t, d, img = SPECIAL_BLOG[sl]
        elif sl in POST_BY:
            p = POST_BY[sl]; t, d, img = p["h1"], p["desc"], post_thumb(p, i)
        else: continue
        cards.append(f'<a class="post-card" href="{u(sl + "/")}">{pic(img, sizes="(max-width:700px) 100vw, 33vw", ratio="3/2")}<span class="pc-t">{esc(t)}</span><span class="pc-d">{esc(d[:150])}{"…" if len(d) > 150 else ""}</span><span class="link">Read more →</span></a>')
    return page_hero(I(41), "The Brickyard blog", "Real weddings, ideas &amp; <em>inspiration</em>") + f'<section class="section"><div class="wrap"><div class="post-grid">{"".join(cards)}</div></div></section>'

def not_found():
    return f'<section class="section top-pad"><div class="wrap narrow center"><p class="eyebrow">404</p><h1 class="display">This page took the night off.</h1><p class="lede">Let’s get you back to the party.</p><div class="btns center"><a class="btn btn-solid" href="{SITE_URL}/">Home</a><a class="btn btn-ghost" href="{SITE_URL}/contact-us/">Inquire</a></div></div></section>'

# ---------------------------------------------------------------- redirects (every old URL keeps working)
REDIRECTS = {
    "the-union": "the-union-marions-hidden-gem-for-intimate-gatherings/",
    "12-best-wedding-venues-near-mansfield-ohio": "2-best-wedding-venues-near-mansfield-ohio/",
    "contact": "contact-us/", "schedule-a-tour": "contact-us/#inquire", "tour": "contact-us/#inquire", "inquire": "contact-us/#inquire",
    "gallery": "photos/", "events": "corporate-events/", "meet-casey": "about/", "home": "",
    "rates": "weddings/#rates", "pricing": "weddings/#rates", "what-do-i-get": "inclusions/", "faqs": "faq/",
    "author/jesseadmin": "blog/", "author/elizabethadmin": "blog/", "author/brickyardadmin": "blog/",
    "urban501": "https://urban501.com/", "the-dock": "venues/#dock",
    "wedding-venues-near-columbus-ohio/page/2": "wedding-venues-near-columbus-ohio/",
    "attractions-near-the-brickyard-on-main/page/2": "attractions-near-the-brickyard-on-main/",
    "new-wedding-venues-near-me/page/2": "new-wedding-venues-near-me/",
    "attractions-near-marion-ohio/page/2": "attractions-near-marion-ohio/",
    "delaware-ohio-wedding-venues/page/2": "delaware-ohio-wedding-venues/",
    "affordable-wedding-reception-venues-in-columbus-ohio/page/2": "affordable-wedding-reception-venues-in-columbus-ohio/",
    "wedding-venue-near-marion-ohio-and-hotels/page/2": "wedding-venue-near-marion-ohio-and-hotels/",
    "blog/page/2": "blog/", "feed": "blog/", "sitemap_index.xml": "", "wp-admin": "", "wp-login.php": "",
}
def redirect_html(target):
    global REL
    href = target if target.startswith("http") else (REL + target or "./")
    abs_t = target if target.startswith("http") else SITE_URL + "/" + target
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{abs_t}">
<meta http-equiv="refresh" content="0; url={href}"><script>location.replace({json.dumps(href)}+location.hash)</script></head>
<body><p>This page has moved to <a href="{href}">{abs_t}</a>.</p></body></html>"""

# ---------------------------------------------------------------- build
CSS_VER = "1"
def build():
    global REL, CSS_VER
    css = open(os.path.join(ROOT, "assets", "site.css"), encoding="utf-8").read()
    js = open(os.path.join(ROOT, "assets", "site.js"), encoding="utf-8").read()
    import hashlib
    CSS_VER = hashlib.md5((css + js).encode()).hexdigest()[:8]
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    KNOWN_INTERNAL.update(["about", "weddings", "venues", "inclusions", "faq", "corporate-events", "shotgun-ceremony", "photos", "contact-us",
                           "shots", "blog", "privacy-policy", "ceremony-inspiration", "real-weddings-andrea-trent"] + list(REAL) + [p["slug"] for p in POSTS])
    D = "The Brickyard on Main — a historic, industrial-chic wedding & event venue in downtown Marion, Ohio. Up to 225 guests, courtyard ceremonies, bring your own caterer."
    emit("", "The Brickyard on Main | Love Looks Good On You — Wedding Venue in Marion, Ohio", D, home, None, I(2))
    emit("about/", "About — The Brickyard on Main", "Meet Casey Hoffman, Chief Amazement Officer, and the team behind The Brickyard on Main in Marion, Ohio.", about, "about/", I(33))
    emit("weddings/", "Weddings & Rates — The Brickyard on Main", "Chic downtown weddings in Marion, Ohio — insanely fun urban vibes without the big city price tag. Seasonal wedding rates, courtyard ceremonies and bar services.", weddings, "weddings/", I(59))
    emit("venues/", "Venues — The Brickyard on Main, URBAN501 & The Dock", "Choose your vibe: The Brickyard on Main (up to 225 guests), URBAN501 and The Dock in downtown Marion, Ohio.", venues, "venues/", I(54))
    emit("inclusions/", "What’s Included — The Brickyard on Main", "Everything included with your wedding or event at The Brickyard on Main.", inclusions, "inclusions/", I(53))
    emit("faq/", "FAQ — The Brickyard on Main", "Capacity, catering, bar, parking, bridal lounge, rain plan and more — your personal handbook to The Brickyard on Main.", faq, "faq/", I(46))
    emit("corporate-events/", "Corporate & Private Events — The Brickyard on Main", "Holiday parties, corporate training, company meetings, celebrations of life and fundraisers at The Brickyard on Main.", corporate, "corporate-events/", I(43))
    emit("shotgun-ceremony/", "Shotgun Ceremony — The Brickyard on Main", "Skip the courthouse: officiant, witness and up to one hour of vows with up to 20 guests for $475, Monday–Thursday.", shotgun, None, I(76))
    emit("photos/", "Gallery — The Brickyard on Main", "Real weddings and events at The Brickyard on Main in Marion, Ohio.", photos, "photos/", I(56))
    emit("contact-us/", "Contact & Book a Tour — The Brickyard on Main", "Inquire about packages, pricing, date availability and tours at The Brickyard on Main — 135 South Main Street, Marion, OH.", contact, None, I(42))
    for sl in REAL:
        emit(sl + "/", f"{REAL[sl]['title']} — Real Wedding at The Brickyard on Main", REAL[sl]["vibe"][0][:155], lambda sl=sl: real_wedding(sl), None, photos_for(sl)[0])
    emit("ceremony-inspiration/", "Ceremony Inspiration — The Brickyard on Main", CEREMONY["paras"][0][:155], ceremony, None, I(187))
    emit("real-weddings-andrea-trent/", "Real Weddings: Andrea & Trent — The Brickyard on Main", ANDREA["paras"][0][:155], andrea, None, I(193))
    emit("shots/", "Photo Ops Near The Brickyard on Main", "Great wedding photo spots within a few minutes of The Brickyard on Main.", shots, None)
    emit("blog/", "Blog — The Brickyard on Main", "Real weddings, venue guides and inspiration from The Brickyard on Main.", blog_index, "blog/")
    for p in POSTS:
        emit(p["slug"] + "/", p["title"] + " — The Brickyard on Main", p["desc"] or p["title"], lambda p=p: post_page(p), "blog/", p["imgs"][0] if p["imgs"] else None)
    emit("privacy-policy/", "Privacy Policy — The Brickyard on Main", "Privacy policy for brickyardonmain.com.", privacy)
    emit("404/", "Page not found — The Brickyard on Main", "Page not found.", not_found)
    for path, html in PAGES.items():
        if path == "404/":
            with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f: f.write(html.replace('href="../', f'href="{SITE_URL}/').replace('src="../', f'src="{SITE_URL}/'))
            continue
        d = os.path.join(OUT, path); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f: f.write(html)
    for old, new in REDIRECTS.items():
        d = os.path.join(OUT, old)
        if old.endswith((".xml", ".php")):
            REL = "../" * old.count("/")
            continue  # can't serve html at a file path cleanly; handled by 404 page
        if os.path.exists(os.path.join(d, "index.html")): continue
        REL = "../" * (old.count("/") + 1)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f: f.write(redirect_html(new))
    # assets
    os.makedirs(os.path.join(OUT, "assets")); os.makedirs(os.path.join(OUT, "img"))
    open(os.path.join(OUT, "assets", "site.css"), "w").write(css); open(os.path.join(OUT, "assets", "site.js"), "w").write(js)
    shutil.copytree(os.path.join(ROOT, "assets", "brand"), os.path.join(OUT, "brand"))
    for s in USED:
        for fn in MAN[s]["files"].values(): shutil.copy(os.path.join(ROOT, "assets", "img", fn), os.path.join(OUT, "img", fn))
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    if LIVE_MODE:
        open(os.path.join(OUT, "CNAME"), "w").write(LIVE_DOMAIN + "\n")
        open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
        urls = "".join(f"<url><loc>{SITE_URL}/{p}</loc></url>" for p in PAGES if p != "404/")
        open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    else:
        open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nDisallow: /\n")
    n_red = sum(1 for o in REDIRECTS if not o.endswith((".xml", ".php")))
    print(f"LIVE_MODE={LIVE_MODE} pages={len(PAGES)} redirects={n_red} images={len(USED)} -> {OUT}")

if __name__ == "__main__":
    build()
