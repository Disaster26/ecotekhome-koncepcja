# generator stron EcoTek Home (pelna wersja z podstronami); uruchomienie: python _zrodla/build.py
import os, re, json, html
from PIL import Image
Z = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(Z)
IMG = os.path.join(D, 'img')
import sys; sys.path.insert(0, Z)
from tresci import REALIZACJE, PROJEKTY

DOM = 'https://ecotekhome.pl/'
CSS = open(os.path.join(Z, 'style.css'), encoding='utf-8').read()
CSS = CSS.replace('{BADGE_STYLE}', open(os.path.join(Z, 'badge_style.part'), encoding='utf-8').read().replace('<style>', '').replace('</style>', '').strip())
CSS = re.sub(r'/\*[^*]*\*/', '', CSS)
CSS = re.sub(r'\n\s*', '\n', CSS).strip()
JS = open(os.path.join(Z, 'app.js'), encoding='utf-8').read()
JS = '\n'.join(l.strip() for l in JS.splitlines() if l.strip() and not l.strip().startswith('//'))
BADGE = open(os.path.join(Z, 'badge_link.part'), encoding='utf-8').read().strip().replace('utm_source=amdinwestycje.pl', 'utm_source=ecotekhome.pl')

_wym = {}
def wym(n):
    if n not in _wym:
        with Image.open(os.path.join(IMG, n)) as im: _wym[n] = im.size
    return _wym[n]

_pliki = None
def warianty(k):
    global _pliki
    if _pliki is None: _pliki = os.listdir(IMG)
    return sorted(int(m.group(1)) for f in _pliki for m in [re.fullmatch(re.escape(k) + r'-(\d+)\.webp', f)] if m)

def obraz(P, k, alt, sizes, lazy=True, cls='', ws=None, fetch=False, max_w=None):
    v = warianty(k) if ws is None else ws
    v = [w for w in v if w <= 1920]
    if max_w: v = [w for w in v if w <= max_w] or v[:1]
    assert v, k
    ss = ', '.join(f'{P}img/{k}-{w}.webp {w}w' for w in v)
    sm = v[0] if len(v) == 1 else (v[1] if len(v) > 2 else v[0])
    w0, h0 = wym(f'{k}-{sm}.webp')
    a = f'<img src="{P}img/{k}-{sm}.webp" srcset="{ss}" sizes="{sizes}" width="{w0}" height="{h0}" alt="{alt}"'
    a += ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    if fetch: a += ' fetchpriority="high"'
    if cls: a += f' class="{cls}"'
    return a + '>'

def duze(k):
    v = warianty(k)
    return f'img/{k}-{v[-1]}.webp'

SVG = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<symbol id="pas" viewBox="0 0 1000 16" preserveAspectRatio="none"><polygon fill="#1AA757" points="0,0 260,5 260,16 0,11"/><polygon fill="#008080" points="260,5 1000,0 1000,11 260,16"/></symbol>
<symbol id="warstwa" viewBox="0 0 46 22"><polygon fill="#1AA757" points="0,0 15,4 15,13 0,9"/><polygon fill="#008080" points="15,4 46,0 46,9 15,13"/><polygon fill="#1AA757" points="0,12 15,16 15,22 0,18" opacity=".55"/><polygon fill="#008080" points="15,16 46,12 46,18 15,22" opacity=".55"/></symbol>
<symbol id="sl" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2"/></symbol>
<symbol id="sp" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2"/></symbol>
<symbol id="sx" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2"/></symbol>
<symbol id="stel" viewBox="0 0 24 24"><path d="M6.6 3.5l3 3.2-1.8 2.4a12 12 0 0 0 7.1 7.1l2.4-1.8 3.2 3-1.6 3.1C11.4 20.3 3.7 12.6 3.5 5.1z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></symbol>
</svg>'''
W = '<svg aria-hidden="true"><use href="#warstwa"/></svg>'
PASY = '<svg class="pasy" aria-hidden="true"><use href="#pas"/></svg>'

OFERTA = [('projektowanie/', 'Projektowanie', 'projektowanie'), ('budowa-domow/', 'Budowa domów', 'budowa'),
          ('wykonczenie-wnetrz-meble-na-wymiar/', 'Wnętrza i meble na wymiar', 'wnetrza'),
          ('domy-szkieletowe-gremagor/', 'Domy szkieletowe GreMagor', 'gremagor')]
MENU = [('o-firmie/', 'O firmie', 'firma'), ('oferta/', 'Oferta', 'oferta'), ('realizacje/', 'Realizacje', 'realizacje'),
        ('projekty-domow/', 'Projekty domów', 'projekty'), ('kontakt/', 'Kontakt', 'kontakt')]

def naglowek(P, akt):
    li = []
    for href, t, key in MENU:
        a = ' class="akt" aria-current="page"' if key == akt else (' class="akt"' if key == 'oferta' and akt in [o[2] for o in OFERTA] else '')
        if key == 'oferta':
            sub = ''.join(f'<a href="{P}{h}"' + (' class="akt" aria-current="page"' if k == akt else '') + f'>{tt}</a>' for h, tt, k in OFERTA)
            cls = 'rozw akt' if a else 'rozw'
            cur = ' aria-current="page"' if key == akt else ''
            li.append(f'<li><a class="{cls}" href="{P}{href}"{cur}>{t}</a><div class="podm">{sub}</div></li>')
        else:
            li.append(f'<li><a href="{P}{href}"{a}>{t}</a></li>')
    dom = P or './'
    return f'''<header class="top">
<div class="wrap">
<a class="logo" href="{dom}" aria-label="EcoTek Home - strona główna"><img src="{P}img/logo.svg" width="212" height="50" alt="EcoTek Home - domy ekologiczne"></a>
<ul class="menu" id="menu">{''.join(li)}</ul>
<div class="tel"><svg aria-hidden="true"><use href="#stel"/></svg><span class="nr"><a href="tel:+48513057543" aria-label="Biuro projektowe: 513 057 543">513 057 543</a><a href="tel:+48601728276" aria-label="Biuro wykonawcze: 601 728 276">601 728 276</a></span></div>
<a class="btn" href="{P}kontakt/">Zapytaj o dom</a>
<button class="burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button>
</div>
</header>'''

def stopka(P):
    of = ''.join(f'<li><a href="{P}{h}">{t}</a></li>' for h, t, k in OFERTA)
    return f'''<section class="cta">
<div class="wrap">
<div><h2>Porozmawiajmy o Państwa domu</h2><p>Działka, metraż, technologia, termin: od tego zaczynamy. Zadzwoń albo napisz, a doradzimy, od czego zacząć.</p>
<div class="tels"><a href="tel:+48513057543"><span>Biuro projektowe</span>+48 513 057 543</a><a href="tel:+48601728276"><span>Biuro wykonawcze</span>+48 601 728 276</a></div></div>
<a class="btn btn-jasny" href="{P}kontakt/">Napisz do nas</a>
</div>
</section>
<footer class="stopka">
{PASY}
<div class="wrap">
<div><img src="{P}img/logo-jasne.svg" width="220" height="52" alt="EcoTek Home" loading="lazy"><p style="margin-top:16px;font-size:15px;max-width:30em">Projekty budowlane, budowa domów energooszczędnych i szkieletowych, wykończenie wnętrz i meble na wymiar. Gorzów Wielkopolski.</p></div>
<div><b>Oferta</b><ul>{of}</ul></div>
<div><b>Firma</b><ul><li><a href="{P}o-firmie/">O firmie</a></li><li><a href="{P}realizacje/">Realizacje</a></li><li><a href="{P}projekty-domow/">Projekty domów</a></li><li><a href="{P}kontakt/">Kontakt</a></li></ul></div>
<div><b>Kontakt</b><ul><li><a href="tel:+48513057543">+48 513 057 543</a></li><li><a href="tel:+48601728276">+48 601 728 276</a></li><li><a href="mailto:biuro@ecotekhome.eu">biuro@ecotekhome.eu</a></li><li>ul. Mała 5, 66-400 Gorzów Wielkopolski</li><li>pn-pt 8-16</li></ul></div>
<div class="dol"><span>© <span id="rok">2026</span> EcoTek Home Sp. z o.o. · <a href="{P}polityka-prywatnosci/">Polityka prywatności</a></span>{BADGE}</div>
</div>
</footer>
<div class="mob" id="mob"><a class="zadzwon" href="tel:+48513057543"><svg width="18" height="18" aria-hidden="true"><use href="#stel"/></svg>Zadzwoń</a><a class="btn" href="{P}kontakt/">Zapytaj o dom</a></div>
<div class="cook" id="cook" hidden role="region" aria-label="Zgoda na pliki cookies"><p>Używamy plików cookies niezbędnych do działania strony, a statystyk odwiedzin (Google Analytics) tylko za Państwa zgodą. Więcej w <a href="{P}polityka-prywatnosci/">polityce prywatności</a>.</p><div class="prz"><button class="tak" data-z="tak">Akceptuję</button><button data-z="nie">Tylko niezbędne</button></div></div>
<script>try{{if(!localStorage.getItem('ecotek_zgoda'))document.getElementById('cook').hidden=false}}catch(e){{document.getElementById('cook').hidden=false}}</script>'''

LB = '''<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Powiększone zdjęcie">
<img alt="">
<p></p>
<button class="x" aria-label="Zamknij"><svg><use href="#sx"/></svg></button>
<button class="l" aria-label="Poprzednie zdjęcie"><svg><use href="#sl"/></svg></button>
<button class="r" aria-label="Następne zdjęcie"><svg><use href="#sp"/></svg></button>
</div>'''

FIRMA_LD = {"@context": "https://schema.org", "@type": "GeneralContractor", "@id": DOM + "#firma",
            "name": "EcoTek Home Sp. z o.o.", "url": DOM, "logo": DOM + "img/logo.svg", "image": DOM + "img/hero-1920.webp",
            "description": "Projekty budowlane, budowa domów energooszczędnych, pasywnych i szkieletowych GreMagor, wykończenie wnętrz i meble na wymiar.",
            "telephone": "+48513057543", "email": "biuro@ecotekhome.eu", "vatID": "PL5993239966",
            "address": {"@type": "PostalAddress", "streetAddress": "ul. Mała 5", "postalCode": "66-400", "addressLocality": "Gorzów Wielkopolski", "addressCountry": "PL"},
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:00", "closes": "16:00"}],
            "areaServed": "Polska"}

def nbsp(s):
    a = s.find('<body>'); b = s.find('<script>', a)
    def fix(m): return re.sub(r'(?<=[\s>(])([aiouwzAIOUWZ]|we|ze|na|do|od|po) (?=\S)', lambda k: k.group(1) + '&nbsp;', m.group(0))
    return s[:a] + re.sub(r'>[^<]+<', fix, s[a:b]) + s[b:]

STRONY = []

def strona(sciezka, title, desc, akt, tresc, okruchy=None, head='', ld=None, lb=False):
    gl = sciezka.count('/')
    P = '../' * gl
    css = CSS.replace('{P}', P)
    lds = [ld] if isinstance(ld, dict) else list(ld or [])
    if okruchy:
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate([('Strona główna', '')] + okruchy)]})
    ldh = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    s = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow" data-podglad>
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOM}{sciezka}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pl_PL">
<meta property="og:url" content="{DOM}{sciezka}">
<meta property="og:image" content="{DOM}img/hero-1440.webp">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="preload" as="font" type="font/woff2" href="{P}fonts/jost-rdzen.woff2" crossorigin>
{head}<style>{css}</style>
{ldh}
</head>
<body>
{SVG}
{naglowek(P, akt)}
<main>
{tresc.replace('{P}', P)}
</main>
{stopka(P)}
{LB if lb else ''}
<script>{JS}</script>
</body>
</html>
'''
    assert '—' not in s and '{P}' not in s, sciezka
    s = nbsp(s)
    out = os.path.join(D, sciezka.replace('/', os.sep), 'index.html') if sciezka else os.path.join(D, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write(s)
    STRONY.append(sciezka)

def okr_html(P, okr):
    el = [f'<a href="{P or "./"}">Strona główna</a>']
    for i, (n, u) in enumerate(okr):
        el.append(f'<span>{n}</span>' if i == len(okr) - 1 else f'<a href="{P}{u}">{n}</a>')
    return '<nav class="okr" aria-label="Jesteś tutaj">' + ''.join(el) + '</nav>'

def ph(sciezka, okr, h1, lead, foto, alt, przycisk=('Zapytaj o wycenę', 'kontakt/')):
    P = '../' * sciezka.count('/')
    k = 'ph-' + foto
    v = warianty(k)
    w0, h0 = wym(f'{k}-{v[0]}.webp'); asp = w0 / h0
    sz = f'(max-width:760px) {max(100, round(50 * asp))}vw, max(50vw, {round(520 * asp)}px)'
    pre = f'<link rel="preload" as="image" imagesrcset="{", ".join(f"{P}img/{k}-{w}.webp {w}w" for w in v)}" imagesizes="{sz}" fetchpriority="high">\n'
    btn = f'<a class="btn" href="{P}{przycisk[1]}">{przycisk[0]}</a>' if przycisk else ''
    html_ = f'''<section class="ph">
<div class="ph-txt">{okr_html(P, okr)}<h1>{h1}</h1><p class="lead">{lead}</p>{btn}</div>
<figure class="ph-foto">{obraz(P, k, alt, sz, lazy=False, fetch=True)}</figure>
{PASY}
</section>'''
    return pre, html_

def bok(P, akt=None):
    nav = ''.join(f'<li><a href="{P}{h}"' + (' class="akt"' if k == akt else '') + f'>{t}</a></li>' for h, t, k in OFERTA)
    return f'''<aside class="bok"><h2>Zapytaj o swój dom</h2><p>Opisz krótko działkę, metraż i to, czego potrzebujesz. Odpowiadamy na każde zapytanie.</p>
<div class="tels"><div>Biuro projektowe<br><a href="tel:+48513057543">+48 513 057 543</a></div><div>Biuro wykonawcze<br><a href="tel:+48601728276">+48 601 728 276</a></div></div>
<a class="btn" href="{P}kontakt/">Napisz do nas</a>
<h2 style="margin-top:32px">Oferta</h2><ul class="nav">{nav}</ul></aside>'''

def karta(P, x, typ):
    if typ == 'r':
        u = f'realizacje/{x["slug"]}/'
        return (f'<article class="karta"><div class="fot">{obraz(P, x["k"] + "-1", x["tytul"], "(max-width:760px) 88vw, (max-width:1280px) 44vw, 31vw", max_w=800)}</div>'
                f'<h3><a href="{P}{u}">{x["krotki"]}</a></h3><p class="gdzie">{x["gdzie"]}</p><p class="fakt">{x["fakt"]}</p><span class="tag">{x["tag"]}</span></article>')
    u = f'projekty-domow/{x["slug"]}/'
    return (f'<article class="karta"><div class="fot">{obraz(P, x["k"] + "-1", "Wizualizacja: " + x["tytul"], "(max-width:760px) 88vw, (max-width:1280px) 44vw, 31vw", max_w=800)}</div>'
            f'<h3><a href="{P}{u}">{x["tytul"]}</a></h3><p class="fakt">{x["fakt"]}</p></article>')

# ---------------- strona glowna ----------------
def glowna():
    P = ''
    pre = ('<link rel="preload" as="image" href="img/hero-tel-1080.webp" media="(max-width:760px)" imagesrcset="img/hero-tel-720.webp 720w, img/hero-tel-1080.webp 1080w, img/hero-tel-1440.webp 1440w" imagesizes="100vw" fetchpriority="high">\n'
           '<link rel="preload" as="image" href="img/hero-1920.webp" media="(min-width:761px)" imagesrcset="img/hero-960.webp 960w, img/hero-1440.webp 1440w, img/hero-1920.webp 1920w, img/hero-2560.webp 2560w, img/hero-3000.webp 3000w" imagesizes="(max-aspect-ratio:16/9) 178svh, 100vw" fetchpriority="high">\n')
    kr = '\n'.join(karta(P, x, 'r') for x in REALIZACJE)
    kp = '\n'.join(karta(P, x, 'p') for x in PROJEKTY)
    t = f'''<section class="hero">
<figure class="hero-foto"><picture>
<source media="(max-width:760px)" srcset="img/hero-tel-720.webp 720w, img/hero-tel-1080.webp 1080w, img/hero-tel-1440.webp 1440w" sizes="100vw">
<img src="img/hero-1920.webp" srcset="img/hero-960.webp 960w, img/hero-1440.webp 1440w, img/hero-1920.webp 1920w, img/hero-2560.webp 2560w, img/hero-3000.webp 3000w" sizes="(max-aspect-ratio:16/9) 178svh, 100vw" width="1920" height="1080" alt="Projekt budynków wielorodzinnych EcoTek Home o zmierzchu" fetchpriority="high">
</picture></figure>
<div class="hero-in">
<h1>Domy energooszczędne i szkieletowe w Gorzowie Wlkp. - od projektu po meble</h1>
<p class="lead">Projektujemy i budujemy domy energooszczędne, pasywne i zeroenergetyczne. Całą inwestycję prowadzimy w jednych rękach: od pozwolenia na budowę, przez stan deweloperski lub pod klucz, po meble na wymiar.</p>
<a class="btn" href="kontakt/">Zapytaj o swój dom</a>
<p class="adr">Gorzów Wielkopolski, ul. Mała 5</p>
</div>
{PASY}
</section>

<section class="sek">
<div class="wrap dwie">
<h2>Biuro projektowe i wykonawca w jednej firmie</h2>
<div class="txt">
<p><strong>EcoTek Home Sp. z o.o.</strong> powstała z połączenia dwóch firm z długim stażem: biura projektowego BPBO W. Lamprecht, które od 1986 roku wykonuje pełnobranżowe projekty budowlane i obsługuje inwestycje, oraz PPUH MAG-MART Romuald Buczkowski, która od 1995 roku montuje konstrukcje drewniane, projektuje i wykonuje meble.</p>
<p>Dzięki temu dom powstaje u nas warstwa po warstwie, w jednych rękach: projekt, konstrukcja i wnętrze.</p>
<div class="korzenie"><div><b>od 1986</b><span>projekty budowlane, doradztwo prawne i techniczne, obsługa inwestycji</span></div><div><b>od 1995</b><span>konstrukcje drewniane oraz meble na wymiar</span></div></div>
<a class="dalej" href="o-firmie/">Więcej o firmie</a>
</div>
</div>
</section>

<section class="sek szare">
<div class="wrap">
<div class="glowa"><h2>Trzy warstwy jednego domu</h2><p>Nie trzeba szukać osobno architekta, wykonawcy i stolarza. Każdą część możemy przygotować osobno albo poprowadzić całość.</p></div>
<article class="wars">
<a class="wars-foto" href="projektowanie/">{obraz(P, "projekt", "Wizualizacja energooszczędnego domu z poddaszem użytkowym", "(max-width:760px) 100vw, (max-width:1280px) 54vw, 700px")}</a>
<div><h3>{W}<a href="projektowanie/">Projekt</a></h3><div class="opis"><p>Projekty budowlane, techniczne i wykonawcze domów jednorodzinnych, budynków wielorodzinnych, obiektów użyteczności publicznej, handlowych i przemysłowych, we wszystkich branżach.</p>
<ul class="lista"><li>prowadzenie sprawy do pozwolenia na budowę lub zgłoszenia</li><li>inwentaryzacje i skanowanie 3D, renowacje zabytków</li><li>przetargi, nadzór autorski i inwestorski</li></ul></div><a class="dalej" href="projektowanie/">Projektowanie</a></div>
</article>
<article class="wars">
<a class="wars-foto" href="budowa-domow/">{obraz(P, "budowa", "Drewniana konstrukcja szkieletowa domu w trakcie montażu", "(max-width:760px) 100vw, (max-width:1280px) 54vw, 700px")}</a>
<div><h3>{W}<a href="budowa-domow/">Budowa</a></h3><div class="opis"><p>Budujemy domy jednorodzinne w stanie deweloperskim lub pod klucz, w technologii murowanej i drewnianej. Specjalizujemy się w domach energooszczędnych w modułowej technologii drewnianej, szkieletowej GreMagor i CLT.</p>
<p>Kosztorys przygotowujemy indywidualnie, a inwestora prowadzimy do uzyskania zgody na użytkowanie.</p></div><a class="dalej" href="budowa-domow/">Budowa domów</a></div>
</article>
<article class="wars">
<a class="wars-foto" href="wykonczenie-wnetrz-meble-na-wymiar/">{obraz(P, "wnetrza", "Kuchnia z meblami na wymiar", "(max-width:760px) 100vw, (max-width:1280px) 54vw, 700px")}</a>
<div><h3>{W}<a href="wykonczenie-wnetrz-meble-na-wymiar/">Wnętrza i meble</a></h3><div class="opis"><p>Projektujemy i montujemy meble na wymiar: kuchnie, szafy i meble hotelowe, a także schody, drzwi drewniane i inne elementy wykończenia. Dom może zostać oddany od razu z umeblowaniem.</p></div><a class="dalej" href="wykonczenie-wnetrz-meble-na-wymiar/">Wykończenie wnętrz</a></div>
</article>
</div>
</section>

<section class="sek tech">
<div class="wrap">
<figure class="przekroj">{obraz(P, "przekroj", "Przekrój ściany domu szkieletowego w technologii GreMagor", "(max-width:540px) 88vw, 440px")}<figcaption>Przekrój ściany szkieletowej: konstrukcja drewniana, izolacja, poszycie i elewacja.</figcaption></figure>
<div>
<h2>Domy szkieletowe w technologii GreMagor</h2>
<p class="lead">Dom powstaje z prefabrykowanych elementów, dlatego konstrukcję montujemy w krótkim czasie, a moduły można dopasować do własnego układu.</p>
<ul class="lista"><li><b>Drewno konstrukcyjne C24</b>: certyfikowane, o równomiernej gęstości</li><li><b>System modułowy</b>: krótsza budowa i łatwe zmiany w projekcie</li><li><b>Izolacja</b>: wełna mineralna, folie paroizolacyjne, izolacja akustyczna</li><li><b>Bezpieczeństwo</b>: impregnaty i powłoki ogniochronne</li></ul>
<a class="dalej" href="domy-szkieletowe-gremagor/">Jak budujemy w technologii GreMagor</a>
</div>
</div>
</section>

<section class="sek">
<div class="pas-glowa"><div><h2>Realizacje</h2><p>Domy szkieletowe w Polsce i w Niemczech oraz budynki publiczne według naszych projektów.</p></div>
<div class="strz" data-pas="pas-r"><button class="w" aria-label="Poprzednie"><svg><use href="#sl"/></svg></button><button class="n" aria-label="Następne"><svg><use href="#sp"/></svg></button></div></div>
<div class="pas" id="pas-r">{kr}</div>
<div class="pas-dol"><a class="dalej" href="realizacje/">Wszystkie realizacje</a></div>
</section>

<section class="sek szare">
<div class="pas-glowa"><div><h2>Projekty domów</h2><p>Nasze koncepcje do dopasowania: od domu rekreacyjnego o powierzchni 24,5 m² po dom na wodzie na stalowym pontonie.</p></div>
<div class="strz" data-pas="pas-p"><button class="w" aria-label="Poprzednie"><svg><use href="#sl"/></svg></button><button class="n" aria-label="Następne"><svg><use href="#sp"/></svg></button></div></div>
<div class="pas" id="pas-p">{kp}</div>
<div class="pas-dol"><a class="dalej" href="projekty-domow/">Wszystkie projekty domów</a></div>
</section>'''
    strona('', 'Domy energooszczędne i szkieletowe Gorzów Wielkopolski - projekt, budowa, wnętrza | EcoTek Home',
           'EcoTek Home z Gorzowa Wielkopolskiego: projekty budowlane, budowa domów energooszczędnych, pasywnych i szkieletowych GreMagor w stanie deweloperskim lub pod klucz, meble na wymiar.',
           'start', t, head=pre, ld=FIRMA_LD)

# ---------------- o firmie ----------------
def o_firmie():
    s = 'o-firmie/'; P = '../'
    pre, h = ph(s, [('O firmie', s)], 'Firma, w której dom powstaje warstwa po warstwie',
                'EcoTek Home łączy doświadczonych projektantów, konstruktorów i stolarzy. Od 1986 roku projektujemy, od 1995 roku budujemy z drewna i robimy meble.',
                'ofirmie', 'Żłobek i przedszkole w Drezdenku według projektu EcoTek Home')
    t = h + f'''
<section class="sek">
<div class="wrap uklad">
<div class="tresc">
<h2>Kim jesteśmy</h2>
<p><strong>EcoTek Home Sp. z o.o.</strong> to firma złożona z doświadczonych specjalistów od budownictwa, projektowania i meblarstwa. Powstała z połączenia dwóch firm: <strong>PPUH MAG-MART Romuald Buczkowski</strong>, która od 1995 roku montuje konstrukcje drewniane oraz projektuje, wykonuje i montuje meble, oraz <strong>BPBO W. Lamprecht</strong>, które od 1986 roku wykonuje pełnobranżowe projekty budowlane, doradza w sprawach prawnych i technicznych i obsługuje inwestycje budowlane.</p>
<p>Specjalizujemy się w projektowaniu i budowie, w stanie deweloperskim lub pod klucz, budynków energooszczędnych, pasywnych i zeroenergetycznych (nazywanych też plusenergetycznymi). Zużywają one minimalnie dużo energii, a część produkują same ze źródeł odnawialnych, dzięki czemu koszty utrzymania są jak najniższe.</p>
<p>Zajmujemy się też projektowaniem i wykończeniem wnętrz: meblami na wymiar, meblami hotelowymi, drzwiami drewnianymi, schodami i wieloma innymi elementami wykończenia.</p>
<div class="korzenie"><div><b>od 1986</b><span>BPBO W. Lamprecht: projekty budowlane, doradztwo prawne i techniczne, obsługa inwestycji</span></div><div><b>od 1995</b><span>PPUH MAG-MART: konstrukcje drewniane, projekt, wykonanie i montaż mebli</span></div></div>
<h2>Nasza misja</h2>
<p>Wdrażamy nowe technologie w budownictwie. Szczególnie bliskie są nam energooszczędność, zeroemisyjność i ekologia. Oferujemy pełen zakres usług, od projektu, przez budowę, po montaż mebli, i zawsze szukamy materiałów oraz rozwiązań, które dają dom wygodny, ładny i tani w utrzymaniu.</p>
</div>
{bok(P)}
</div>
</section>
<section class="sek szare">
<div class="wrap">
<div class="glowa"><h2>Jakie domy budujemy</h2><p>Trzy standardy energetyczne, w których projektujemy i budujemy. Pomożemy wybrać ten, który najlepiej pasuje do działki i budżetu.</p></div>
<div class="cechy">
<div><b>{W}Budynki energooszczędne</b><p>Zużywają mniej energii niż standardowe budynki. Dzięki dobrym materiałom izolacyjnym, wentylacji i oszczędnemu oświetleniu LED ogrzewanie i prąd kosztują mniej.</p></div>
<div><b>{W}Budynki pasywne</b><p>Najbardziej energooszczędne, o wyjątkowo małym zapotrzebowaniu na energię. Projektujemy je tak, by korzystały z naturalnego ciepła słońca i ograniczały straty dzięki izolacji i wentylacji.</p></div>
<div><b>{W}Budynki zeroenergetyczne</b><p>Same produkują tyle energii, ile zużywają: fotowoltaika, pompa ciepła i kolektory słoneczne pozwalają uniezależnić się od dostawców energii i ograniczyć emisję CO₂.</p></div>
<div><b>{W}W jednych rękach</b><p>Projekt, formalności, budowa i meble prowadzone przez jedną firmę. Mniej koordynacji po stronie inwestora i jedna osoba odpowiedzialna za całość.</p></div>
</div>
</div>
</section>'''
    strona(s, 'O firmie: biuro projektowe i wykonawca domów w Gorzowie Wlkp. | EcoTek Home',
           'EcoTek Home Sp. z o.o. z Gorzowa Wielkopolskiego: połączenie biura projektowego BPBO W. Lamprecht (od 1986) i wykonawcy konstrukcji drewnianych i mebli MAG-MART (od 1995).',
           'firma', t, okruchy=[('O firmie', s)], head=pre)

# ---------------- oferta ----------------
def oferta():
    s = 'oferta/'; P = '../'
    pre, h = ph(s, [('Oferta', s)], 'Oferta: projekt, budowa i wnętrza domu',
                'Każdą część możemy przygotować osobno albo poprowadzić całą inwestycję: od koncepcji, przez pozwolenie na budowę i budowę, po umeblowane wnętrze.',
                'oferta', 'Wizualizacja domu z poddaszem użytkowym (projekt D-4)')
    karty = [('projektowanie/', 'Projektowanie', 'projekt', 'Wizualizacja domu z poddaszem użytkowym', 'Projekty budowlane, techniczne i wykonawcze we wszystkich branżach, formalności do pozwolenia na budowę, inwentaryzacje, skanowanie 3D, nadzory.'),
             ('budowa-domow/', 'Budowa domów', 'ph-budowa', 'Wizualizacja energooszczędnego domu parterowego', 'Domy jednorodzinne w stanie deweloperskim lub pod klucz, murowane i drewniane, z indywidualnym kosztorysem i formalnościami do zgody na użytkowanie.'),
             ('wykonczenie-wnetrz-meble-na-wymiar/', 'Wnętrza i meble na wymiar', 'ph-wnetrza', 'Kuchnia na wymiar', 'Kuchnie, szafy, meble hotelowe, schody i drzwi drewniane. Projekt i montaż, także jako ostatni etap budowy domu.'),
             ('domy-szkieletowe-gremagor/', 'Domy szkieletowe GreMagor', 'ph-gremagor', 'Montaż szkieletu drewnianego', 'Szkielet z drewna C24, prefabrykowane moduły, ciepła i cicha przegroda. Krótki montaż i swoboda w układzie domu.')]
    k = ''.join(f'<article class="karta"><div class="fot">{obraz(P, f, alt, "(max-width:760px) 150vw, 75vw", max_w=1440)}</div><h3>{W}<a href="{P}{u}">{n}</a></h3><p>{o}</p></article>' for u, n, f, alt, o in karty)
    t = h + f'''
<section class="sek szare">
<div class="wrap">
<div class="glowa"><h2>Co możemy dla Państwa zrobić</h2><p>Biuro projektowe działa od 1986 roku, ekipa konstrukcji drewnianych i stolarnia od 1995 roku. Dlatego projekt od razu uwzględnia technologię budowy, a wnętrza pasują do konstrukcji.</p></div>
<div class="of">{k}</div>
</div>
</section>
<section class="sek">
<div class="wrap">
<div class="glowa"><h2>Inwestycja krok po kroku</h2><p>Tak wygląda współpraca, gdy prowadzimy całość. Każdy etap można też zamówić osobno.</p></div>
<ol class="kroki">
<li><b>Koncepcja i projekt</b><span>Ustalamy potrzeby, zakres dokumentacji i technologię, przygotowujemy projekt budowlany i wykonawczy.</span></li>
<li><b>Formalności</b><span>Prowadzimy sprawę do pozwolenia na budowę lub zgłoszenia i przygotowujemy dokumenty w Państwa imieniu.</span></li>
<li><b>Budowa</b><span>Stan deweloperski lub pod klucz, w technologii murowanej albo drewnianej, z kosztorysem przygotowanym indywidualnie.</span></li>
<li><b>Wnętrza i odbiór</b><span>Meble na wymiar, schody i drzwi, a na końcu uzyskanie zgody na użytkowanie.</span></li>
</ol>
</div>
</section>'''
    strona(s, 'Oferta: projekty budowlane, budowa domów, meble na wymiar | EcoTek Home',
           'Oferta EcoTek Home: projektowanie we wszystkich branżach, budowa domów energooszczędnych i szkieletowych GreMagor, wykończenie wnętrz i meble na wymiar. Gorzów Wielkopolski.',
           'oferta', t, okruchy=[('Oferta', s)], head=pre)

def podstrona_oferty(s, key, okr_n, title, desc, h1, lead, foto, alt, tresc_html, po=''):
    P = '../'
    pre, h = ph(s, [('Oferta', 'oferta/'), (okr_n, s)], h1, lead, foto, alt)
    t = h + f'''
<section class="sek">
<div class="wrap uklad">
<div class="tresc">{tresc_html}</div>
{bok(P, key)}
</div>
</section>{po}'''
    strona(s, title, desc, key, t, okruchy=[('Oferta', 'oferta/'), (okr_n, s)], head=pre)

def projektowanie():
    tr = f'''<h2>Projektujemy budynki każdego rodzaju</h2>
<ul class="lista"><li>domy jednorodzinne</li><li>budynki wielorodzinne</li><li>obiekty użyteczności publicznej</li><li>budynki handlowe i przemysłowe</li><li>konstrukcje stalowe, żelbetowe i drewniane</li></ul>
<p>Opracowujemy projekty techniczne i wykonawcze, projekty renowacji obiektów zabytkowych i programy funkcjonalno-użytkowe. Wykonujemy też inwentaryzacje budowlane i skanowanie 3D.</p>
<h2>Projekt budowlany we wszystkich branżach</h2>
<ul class="lista"><li>architektura</li><li>konstrukcja</li><li>instalacje sanitarne</li><li>instalacje elektryczne</li><li>branża drogowa</li><li>technologia</li></ul>
<p>Zakres dokumentacji uzgadniamy z inwestorem: od koncepcji, przez projekt budowlany, po projekt wykonawczy.</p>
<h2>Od koncepcji do pozwolenia na budowę</h2>
<p>Każdą inwestycję prowadzimy indywidualnie, od koncepcji do pozwolenia na budowę lub zgłoszenia, i przygotowujemy wszystkie dokumenty formalne w imieniu zamawiającego. Prowadzimy też postępowania przetargowe oraz pełnimy nadzór autorski i inwestorski.</p>
<p>Jeśli chcą Państwo, poprowadzimy inwestycję dalej: aż do <a href="{{P}}budowa-domow/">budowy</a> w stanie deweloperskim lub pod klucz, z wyposażeniem i <a href="{{P}}wykonczenie-wnetrz-meble-na-wymiar/">meblami na wymiar</a>.</p>'''
    podstrona_oferty('projektowanie/', 'projektowanie', 'Projektowanie',
                     'Projekty budowlane Gorzów Wlkp. - wszystkie branże, pozwolenie na budowę | EcoTek Home',
                     'Projekty budowlane, techniczne i wykonawcze domów, budynków wielorodzinnych i obiektów publicznych we wszystkich branżach. Formalności do pozwolenia na budowę, nadzory. Gorzów Wlkp.',
                     'Projekty budowlane we wszystkich branżach',
                     'Od koncepcji, przez projekt budowlany i wykonawczy, po pozwolenie na budowę. Biuro projektowe z doświadczeniem od 1986 roku.',
                     'projektowanie', 'Wizualizacja energooszczędnego domu z poddaszem użytkowym (projekt D-3)', tr, po=przyklad_projektu('../'))

def przyklad_projektu(P):
    u = 'projekty-domow/osiedle-domow-jednorodzinnych-kolczyn/'
    return f'''
<section class="sek szare">
<div class="wrap wars" style="margin-top:0">
<a class="wars-foto" href="{P}{u}">{obraz(P, "p-kolczyn-2", "Wizualizacja domu z osiedla w Kołczynie od strony tarasu", "(max-width:760px) 100vw, (max-width:1280px) 50vw, 700px", max_w=1600)}</a>
<div><p class="przyk">Przykładowy projekt</p><h2>Osiedle 15 domów jednorodzinnych w Kołczynie</h2>
<p>Koncepcja osiedla od podziału działki i warunków zabudowy po rzuty, przekrój, elewacje i wizualizacje. Dom z poddaszem dla rodziny 4-6 osób, 138,77 m² powierzchni użytkowej, ogrzewanie pompą ciepła.</p>
<a class="dalej" href="{P}{u}">Zobacz projekt i rysunki</a></div>
</div>
</section>'''

def budowa():
    tr = f'''<h2>Budowa domu w stanie deweloperskim lub pod klucz</h2>
<p>Budujemy domy jednorodzinne w stanie deweloperskim albo pod klucz, z <a href="{{P}}wykonczenie-wnetrz-meble-na-wymiar/">umeblowaniem</a>. Prowadzimy inwestora od <a href="{{P}}projektowanie/">projektu</a>, przez wybór technologii, aż do uzyskania zgody na użytkowanie, i przygotowujemy wszystkie dokumenty formalne w jego imieniu.</p>
<h2>Technologia murowana i drewniana</h2>
<p>Budujemy w tradycyjnej technologii murowanej i w technologii drewnianej. Specjalizujemy się w domach energooszczędnych w modułowej technologii drewnianej, w tym w <a href="{{P}}domy-szkieletowe-gremagor/">technologii szkieletowej GreMagor</a> i CLT.</p>
<ul class="lista"><li>domy energooszczędne, pasywne i zeroenergetyczne</li><li>domy szkieletowe i modułowe z drewna</li><li>domy murowane</li><li>budynki gospodarcze, wiaty i konstrukcje drewniane</li></ul>
<h2>Kosztorys przygotowany indywidualnie</h2>
<p>Kalkulację kosztów przygotowujemy indywidualnie, biorąc pod uwagę warunki na działce i wybraną technologię. Dzięki temu wiedzą Państwo, z czego wynika cena i co obejmuje.</p>'''
    po = f'''
<section class="sek szare">
<div class="wrap">
<div class="glowa"><h2>Budowa krok po kroku</h2></div>
<ol class="kroki">
<li><b>Projekt i technologia</b><span>Wybieramy technologię i dopasowujemy projekt do działki.</span></li>
<li><b>Kosztorys</b><span>Indywidualna kalkulacja z uwzględnieniem warunków terenowych.</span></li>
<li><b>Budowa</b><span>Stan deweloperski albo pod klucz, z wyposażeniem wnętrz.</span></li>
<li><b>Odbiór</b><span>Dokumenty formalne i zgoda na użytkowanie po naszej stronie.</span></li>
</ol>
</div>
</section>'''
    podstrona_oferty('budowa-domow/', 'budowa', 'Budowa domów',
                     'Budowa domów pod klucz Gorzów Wlkp. - murowane i drewniane | EcoTek Home',
                     'Budowa domów jednorodzinnych w stanie deweloperskim lub pod klucz: technologia murowana, drewniana, szkieletowa GreMagor i CLT. Indywidualny kosztorys, formalności. Gorzów Wlkp.',
                     'Budowa domów w stanie deweloperskim lub pod klucz',
                     'Domy murowane i drewniane, ze specjalizacją w energooszczędnych domach modułowych. Od projektu do zgody na użytkowanie.',
                     'budowa', 'Wizualizacja energooszczędnego domu parterowego', tr, po)

def wnetrza():
    tr = f'''<h2>Meble na wymiar i elementy wykończenia</h2>
<p>EcoTek Home zajmuje się także wykończeniem wnętrz. Projektujemy i montujemy meble na wymiar, które łączą funkcjonalność, nowoczesność i estetykę.</p>
<ul class="lista"><li>meble kuchenne</li><li>szafy i garderoby</li><li>meble hotelowe</li><li>schody</li><li>drzwi drewniane</li><li>inne elementy wykończenia wnętrz</li></ul>
<h2>Dom oddany od razu z umeblowaniem</h2>
<p>Ponieważ stolarnia i konstrukcje drewniane to część naszej firmy od 1995 roku, wnętrza możemy zaplanować już na etapie <a href="{{P}}projektowanie/">projektu</a>, a meble zamontować zaraz po zakończeniu <a href="{{P}}budowa-domow/">budowy</a>. Meble na wymiar wykonujemy też do istniejących domów, mieszkań i obiektów.</p>'''
    po = f'''
<section class="sek szare">
<div class="wrap dwie">
<figure class="wars-foto" style="margin:0">{obraz("../", "ph-wnetrza", "Kuchnia na wymiar z wyspą", "(max-width:1100px) 100vw, 46vw", max_w=1440, cls="nat")}</figure>
<div><h2>Wnętrze dopasowane do domu</h2><p class="txt" style="margin-top:16px">Kuchnia, szafy, schody i drzwi z jednej ręki, w jednym stylu. Zapytaj o projekt mebli do swojego wnętrza.</p><a class="btn" style="margin-top:26px" href="../kontakt/">Zapytaj o meble na wymiar</a></div>
</div>
</section>'''
    podstrona_oferty('wykonczenie-wnetrz-meble-na-wymiar/', 'wnetrza', 'Wnętrza i meble na wymiar',
                     'Meble na wymiar i wykończenie wnętrz Gorzów Wlkp. | EcoTek Home',
                     'Wykończenie wnętrz i meble na wymiar: kuchnie, szafy, meble hotelowe, schody i drzwi drewniane. Projekt i montaż, także jako ostatni etap budowy domu. Gorzów Wielkopolski.',
                     'Wykończenie wnętrz i meble na wymiar',
                     'Kuchnie, szafy, meble hotelowe, schody i drzwi drewniane. Projektujemy, wykonujemy i montujemy.',
                     'wnetrza', 'Kuchnia z meblami na wymiar', tr, po)

def gremagor():
    s = 'domy-szkieletowe-gremagor/'; P = '../'
    pre, h = ph(s, [('Oferta', 'oferta/'), ('Domy szkieletowe GreMagor', s)], 'Domy szkieletowe w technologii GreMagor',
                'Energooszczędne domy z drewna konstrukcyjnego C24, z prefabrykowanych modułów. Prowadzimy całość: od projektu architektonicznego po oddanie gotowego budynku.',
                'gremagor', 'Montaż szkieletu drewnianego domu w technologii GreMagor')
    t = h + f'''
<section class="sek">
<div class="wrap uklad">
<div class="tresc">
<h2>Czym jest GreMagor</h2>
<p>GreMagor to nowoczesna technologia budowy domów szkieletowych, oparta na zaawansowanych technikach inżynieryjnych i materiałach wysokiej jakości. Podstawą jest drewno konstrukcyjne klasy C24, które zapewnia stabilność konstrukcji, trwałość i odporność na warunki atmosferyczne.</p>
<p>Budujemy w tej technologii energooszczędne domy drewniane, wygodne i przyjazne środowisku. Nasza oferta obejmuje pełen zakres prac: od <a href="{P}projektowanie/">projektu architektonicznego</a>, przez budowę, po oddanie gotowego budynku.</p>
<h2>Dla kogo</h2>
<ul class="lista"><li><b>Dom jednorodzinny</b>: dla rodzin, które chcą przestrzeni i komfortu</li><li><b>Domy wielorodzinne</b>: rozwiązanie dla inwestorów</li><li><b>Budynki użyteczności publicznej</b>: trwałe i efektywne energetycznie</li></ul>
<p>Projekty domów szkieletowych dopasowujemy do potrzeb każdego klienta. Zobacz <a href="{P}projekty-domow/">nasze projekty domów</a> i <a href="{P}realizacje/">zrealizowane budowy</a>.</p>
<h2>Instalacje</h2>
<p>Nowoczesne instalacje, takie jak ogrzewanie płaszczyznowe na podczerwień, pompy ciepła powietrze-woda i wentylacja mechaniczna z odzyskiem ciepła, sprawiają, że domy są ciepłe i tanie w utrzymaniu.</p>
</div>
{bok(P, 'gremagor')}
</div>
</section>
<section class="sek tech">
<div class="wrap">
<figure class="przekroj">{obraz(P, "przekroj", "Przekrój ściany domu szkieletowego w technologii GreMagor", "(max-width:540px) 88vw, 440px")}<figcaption>Przekrój ściany szkieletowej: konstrukcja drewniana, izolacja, poszycie i elewacja.</figcaption></figure>
<div>
<h2>Główne cechy technologii</h2>
<div class="cechy">
<div><b>{W}Drewno C24</b><p>Certyfikowane drewno konstrukcyjne o równomiernej gęstości i przewidywalnych właściwościach mechanicznych.</p></div>
<div><b>{W}Blachy dachowe z mikrofalą</b><p>Mikrofala zwiększa odporność dachu na wgniecenia i falowanie oraz poprawia jego wygląd na lata.</p></div>
<div><b>{W}System modułowy</b><p>Prefabrykowane elementy skracają budowę, a moduły łatwo dopasować do własnego układu domu.</p></div>
<div><b>{W}Izolacja cieplna i akustyczna</b><p>Wełna mineralna i folie paroizolacyjne trzymają ciepło, a izolacja akustyczna wycisza hałas z zewnątrz.</p></div>
<div><b>{W}Ekologia</b><p>Materiały odnawialne i biodegradowalne, mały wpływ na środowisko i wysoka efektywność energetyczna.</p></div>
<div><b>{W}Bezpieczeństwo i trwałość</b><p>Impregnaty i powłoki ogniochronne, konstrukcja projektowana na długie lata, także w trudnym klimacie.</p></div>
</div>
</div>
</div>
</section>
<section class="sek">
<div class="wrap">
<div class="glowa"><h2>Korzyści dla inwestora</h2></div>
<ol class="kroki">
<li><b>Szybkość</b><span>Prefabrykowane elementy pozwalają zmontować konstrukcję w krótkim czasie.</span></li>
<li><b>Elastyczny projekt</b><span>Każdy projekt dopasowujemy do potrzeb i upodobań inwestora.</span></li>
<li><b>Koszty</b><span>Mniej odpadów i lepiej wykorzystany materiał to niższy koszt budowy.</span></li>
<li><b>Komfort</b><span>Wysoka izolacyjność cieplna i akustyczna na co dzień.</span></li>
</ol>
</div>
</section>'''
    strona(s, 'Domy szkieletowe GreMagor - drewno C24, budowa pod klucz | EcoTek Home',
           'Domy szkieletowe w technologii GreMagor: drewno konstrukcyjne C24, prefabrykowane moduły, izolacja cieplna i akustyczna, ochrona ogniowa. Projekt i budowa EcoTek Home, Gorzów Wlkp.',
           'gremagor', t, okruchy=[('Oferta', 'oferta/'), ('Domy szkieletowe GreMagor', s)], head=pre)

# ---------------- realizacje ----------------
def realizacje():
    s = 'realizacje/'; P = '../'
    pre, h = ph(s, [('Realizacje', s)], 'Realizacje: domy szkieletowe i budynki publiczne',
                'Domy w technologii GreMagor w Polsce i w Niemczech oraz żłobki, przedszkole, muzeum i centrum opiekuńcze według naszych projektów.',
                'realizacje', 'Muzeum Fortyfikacji i Nietoperzy w Pniewie według projektu EcoTek Home', przycisk=None)
    k = ''.join(karta(P, x, 'r') for x in REALIZACJE)
    t = h + f'''
<section class="sek">
<div class="wrap"><div class="siatka">{k}</div></div>
</section>'''
    strona(s, 'Realizacje: domy szkieletowe GreMagor i budynki publiczne | EcoTek Home',
           'Realizacje EcoTek Home: domy szkieletowe GreMagor w Polsce i w Niemczech, żłobki w Kaliszu Pomorskim i Drezdenku, muzeum w Pniewie, centrum opiekuńcze w Racławiu.',
           'realizacje', t, okruchy=[('Realizacje', s)], head=pre)
    for i, x in enumerate(REALIZACJE):
        szczegol(x, i, REALIZACJE, 'realizacje', 'Realizacje', 'realizacji')

def projekty():
    s = 'projekty-domow/'; P = '../'
    pre, h = ph(s, [('Projekty domów', s)], 'Projekty domów energooszczędnych',
                'Osiedle domów jednorodzinnych, domy parterowe i z poddaszem, domek całoroczny, budynki wielorodzinne i dom na wodzie. Każdy projekt dopasujemy do działki i potrzeb.',
                'projekty', 'Wizualizacja domu parterowego D-5', przycisk=('Zapytaj o projekt', 'kontakt/'))
    k = ''.join(karta(P, x, 'p') for x in PROJEKTY)
    t = h + f'''
<section class="sek">
<div class="wrap"><div class="siatka">{k}</div></div>
</section>'''
    strona(s, 'Projekty domów energooszczędnych i szkieletowych | EcoTek Home',
           'Projekty domów EcoTek Home: osiedle 15 domów jednorodzinnych w Kołczynie, domy parterowe T-1, D-2, D-5, domy z poddaszem D-3 i D-4, domek całoroczny 40 m², budynek rekreacyjny D-1, domy wielorodzinne i dom na wodzie.',
           'projekty', t, okruchy=[('Projekty domów', s)], head=pre)
    for i, x in enumerate(PROJEKTY):
        szczegol(x, i, PROJEKTY, 'projekty-domow', 'Projekty domów', 'projektu')

def szczegol(x, i, lista, baza, nazwa, dop):
    s = f'{baza}/{x["slug"]}/'; P = '../../'
    n = x.get('n', 1)
    akt = 'realizacje' if baza == 'realizacje' else 'projekty'
    tyt = x['tytul']
    k1 = x['k'] + '-1'
    v = warianty(k1)
    v = [w for w in v if w <= 1200] or v[:1]
    pre = f'<link rel="preload" as="image" imagesrcset="{", ".join(f"{P}img/{k1}-{w}.webp {w}w" for w in v)}" imagesizes="(max-width:1100px) 100vw, 650px" fetchpriority="high">\n'
    fak = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in x['fakty'])
    gdzie = ''
    gal = ''
    if n > 1:
        gal = '<h2>Galeria</h2><div class="galeria">' + ''.join(
            f'<button type="button" data-duze="{P}{duze(x["k"] + "-" + str(j))}" data-opis="{tyt}, zdjęcie {j}" aria-label="Powiększ zdjęcie {j}">{obraz(P, x["k"] + "-" + str(j), tyt + ", zdjęcie " + str(j), "(max-width:760px) 46vw, (max-width:1100px) 30vw, 300px", max_w=800)}</button>'
            for j in range(1, n + 1)) + '</div>'
        if x.get('zrodlo'): gal += f'<p class="zrodlo">{x["zrodlo"]}</p>'
        foto_attr = ''
        foto_click = ' onclick="document.querySelector(\'.galeria button\').click()"'
    else:
        foto_click = ''
        foto_attr = f' data-duze="{P}{duze(k1)}" data-opis="{tyt}"'
    tab = ''
    if x.get('tabela'):
        tab = '<h2>Zestawienie pomieszczeń</h2><table class="tabela"><tbody>' + ''.join(f'<tr{" class=\"pod\"" if a.endswith("razem") else ""}><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in x['tabela']) + f'<tr class="suma"><th scope="row">Razem</th><td>{x["suma"]}</td></tr></tbody></table>'
    tekst = ''.join(f'<p>{p}</p>' for p in x['tekst'])
    if x.get('rysunki'):
        gal += '<h2>Rysunki koncepcji</h2><div class="galeria rys">' + ''.join(
            f'<figure><button type="button" data-duze="{P}{duze(rk)}" data-opis="{tyt}: {ro}" aria-label="Powiększ rysunek: {ro}">{obraz(P, rk, tyt + ": " + ro.lower(), "(max-width:760px) 46vw, (max-width:1100px) 30vw, 300px", max_w=900)}</button><figcaption>{ro}</figcaption></figure>'
            for rk, ro in x['rysunki']) + '</div>'
    pv = lista[i - 1] if i > 0 else None
    nx = lista[i + 1] if i + 1 < len(lista) else None
    nast = '<nav class="nast" aria-label="Inne">'
    if pv: nast += f'<a href="{P}{baza}/{pv["slug"]}/"><span>Poprzedni</span><b>{pv["tytul"]}</b></a>'
    if nx: nast += f'<a class="nx" href="{P}{baza}/{nx["slug"]}/"><span>Następny</span><b>{nx["tytul"]}</b></a>'
    nast += '</nav>'
    alt = tyt if baza == 'realizacje' else 'Wizualizacja: ' + tyt
    t = f'''<section class="ph-plain">
<div class="wrap det">
<div>{okr_html(P, [(nazwa, baza + "/"), (tyt, s)])}<h1>{tyt}</h1>{gdzie}<dl class="fakty">{fak}</dl></div>
<figure class="det-foto"{foto_attr}{foto_click}>{obraz(P, k1, alt, "(max-width:1100px) 100vw, 650px", lazy=False, fetch=True, max_w=1200)}</figure>
</div>
</section>
<section class="sek">
<div class="wrap uklad">
<div class="tresc"><h2>Opis {dop}</h2>{tekst}{tab}{gal}</div>
{bok(P)}
</div>
<div class="wrap" style="margin-top:clamp(48px,6vw,80px)">{nast}<a class="dalej" href="{P}{baza}/">Wszystkie {nazwa.lower()}</a></div>
</section>'''
    strona(s, x['title'], x['desc'], akt, t, okruchy=[(nazwa, baza + '/'), (tyt, s)], head=pre, lb=True)

# ---------------- kontakt ----------------
def kontakt():
    s = 'kontakt/'; P = '../'
    t = f'''<section class="ph-plain">
<div class="wrap">{okr_html(P, [("Kontakt", s)])}<h1>Kontakt: projekt, budowa, meble</h1><p class="lead">Zadzwoń do biura projektowego lub wykonawczego albo napisz. Przy zapytaniu o dom przydadzą się: lokalizacja działki, metraż i termin.</p></div>
</section>
<section class="sek">
<div class="wrap kontakt-uk">
<div>
<h2>EcoTek Home Sp. z o.o.</h2>
<div class="dane">
<div><b>Biuro projektowe</b><a href="tel:+48513057543">+48 513 057 543</a></div>
<div><b>Biuro wykonawcze</b><a href="tel:+48601728276">+48 601 728 276</a></div>
<div><b>E-mail</b><a href="mailto:biuro@ecotekhome.eu">biuro@ecotekhome.eu</a></div>
<div><b>Biuro</b>ul. Mała 5, 66-400 Gorzów Wielkopolski<br><span class="szary">poniedziałek - piątek 8:00 - 16:00</span></div>
<div class="szary">EcoTek Home Sp. z o.o.<br>NIP 5993239966, REGON 382793792, KRS 0000776212</div>
</div>
</div>
<form id="form" novalidate>
<h2>Formularz kontaktowy</h2>
<div class="dwa"><label>Imię i nazwisko *<input name="imie" autocomplete="name" required></label><label>Telefon<input name="tel" type="tel" autocomplete="tel"></label></div>
<label>E-mail *<input name="email" type="email" autocomplete="email" required></label>
<label>Czego dotyczy zapytanie<select name="temat"><option>Projekt domu lub budynku</option><option>Budowa domu</option><option>Dom szkieletowy GreMagor</option><option>Meble na wymiar</option><option>Inne</option></select></label>
<label>Wiadomość<textarea name="wiad" placeholder="Np. lokalizacja działki, metraż, termin"></textarea></label>
<label class="zgoda"><input type="checkbox" required> Wyrażam zgodę na przetwarzanie moich danych w celu odpowiedzi na zapytanie, zgodnie z&nbsp;<a href="{P}polityka-prywatnosci/">polityką prywatności</a>. *</label>
<button class="btn" type="submit">Wyślij zapytanie</button>
<p class="info" id="info" aria-live="polite"></p>
</form>
</div>
<div class="mapa" id="mapa">
<img class="mapa-tlo" src="{P}img/mapa-2600.webp" srcset="{P}img/mapa-2600.webp 1x, {P}img/mapa-5200.webp 2x" width="2600" height="440" alt="Mapa dojazdu: biuro EcoTek Home przy ul. Małej 5 w Gorzowie Wielkopolskim, przy Alejach 11 Listopada" loading="lazy" decoding="async">
<span class="mapa-pin" aria-hidden="true"><svg viewBox="0 0 32 44" width="36" height="50"><path d="M16 0C7.2 0 0 7 0 15.8 0 27.6 16 44 16 44s16-16.4 16-28.2C32 7 24.8 0 16 0z" fill="#1AA757"/><circle cx="16" cy="15.5" r="6.5" fill="#fff"/></svg></span>
<div class="mapa-karta"><b>EcoTek Home Sp. z o.o.</b><span>ul. Mała 5, 66-400 Gorzów Wielkopolski</span>
<div class="mapa-akcje"><a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination=EcoTek+Home+Sp.+z+o.o.%2C+Ma%C5%82a+5%2C+66-400+Gorz%C3%B3w+Wielkopolski&amp;destination_place_id=ChIJO8T5CFgfB0cRn7xfUrzC7Pw" target="_blank" rel="noopener">Wyznacz trasę</a><button type="button" id="mapa-btn">Mapa Google</button></div></div>
<small class="mapa-osm">&copy; autorzy OpenStreetMap</small>
</div>
</section>'''
    strona(s, 'Kontakt - EcoTek Home, Gorzów Wielkopolski, ul. Mała 5',
           'Kontakt z EcoTek Home: biuro projektowe +48 513 057 543, biuro wykonawcze +48 601 728 276, biuro@ecotekhome.eu, ul. Mała 5, Gorzów Wielkopolski.',
           'kontakt', t, okruchy=[('Kontakt', s)], ld=FIRMA_LD)

def polityka():
    s = 'polityka-prywatnosci/'; P = '../'
    t = f'''<section class="ph-plain">
<div class="wrap">{okr_html(P, [("Polityka prywatności", s)])}<h1>Polityka prywatności</h1><p class="lead">Jak przetwarzamy dane osobowe i jakich plików cookies używamy na stronie ecotekhome.pl.</p></div>
</section>
<section class="sek">
<div class="wrap"><div class="tresc">
<h2>Administrator danych</h2>
<p>Administratorem danych osobowych jest EcoTek Home Sp. z o.o. z siedzibą przy ul. Małej 5, 66-400 Gorzów Wielkopolski, wpisana do rejestru przedsiębiorców KRS pod numerem 0000776212, NIP 5993239966, REGON 382793792. Kontakt w sprawie danych: <a href="mailto:biuro@ecotekhome.eu">biuro@ecotekhome.eu</a>, tel. +48 513 057 543.</p>
<h2>Formularz kontaktowy i korespondencja</h2>
<p>Dane podane w formularzu, e-mailu lub przez telefon (imię i nazwisko, e-mail, telefon, treść wiadomości) przetwarzamy, aby odpowiedzieć na zapytanie i przygotować ofertę (art. 6 ust. 1 lit. b RODO), a także w celu ewentualnego dochodzenia roszczeń (art. 6 ust. 1 lit. f RODO). Podanie danych jest dobrowolne, ale bez nich nie możemy odpowiedzieć.</p>
<p>Dane przechowujemy przez czas potrzebny do obsługi zapytania, a jeśli dojdzie do współpracy, przez okres wynikający z przepisów podatkowych i przedawnienia roszczeń.</p>
<h2>Odbiorcy danych</h2>
<p>Dane mogą być przekazywane podmiotom, które obsługują dla nas stronę i pocztę (hosting), księgowość oraz narzędzia statystyczne, wyłącznie w zakresie niezbędnym do świadczenia tych usług. Nie sprzedajemy danych.</p>
<h2>Prawa osób, których dane dotyczą</h2>
<p>Przysługuje Państwu prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia oraz sprzeciwu, a także prawo wniesienia skargi do Prezesa Urzędu Ochrony Danych Osobowych.</p>
<h2>Pliki cookies</h2>
<p>Strona używa plików cookies niezbędnych do działania (np. zapamiętania wyboru dotyczącego zgody). Statystyki odwiedzin Google Analytics 4 uruchamiamy wyłącznie po wyrażeniu zgody w banerze. Mapa Google na stronie kontaktowej ładuje się po kliknięciu lub po wyrażeniu zgody i może zapisywać pliki cookies Google.</p>
<p>Zgodę można zmienić w każdej chwili, usuwając pliki cookies w ustawieniach przeglądarki; baner pojawi się wtedy ponownie.</p>
</div></div>
</section>'''
    strona(s, 'Polityka prywatności | EcoTek Home', 'Polityka prywatności i plików cookies strony ecotekhome.pl: administrator danych, cele przetwarzania, prawa użytkowników.',
           'polityka', t, okruchy=[('Polityka prywatności', s)])

def sitemap():
    u = ''.join(f'<url><loc>{DOM}{s}</loc></url>' for s in STRONY)
    open(os.path.join(D, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{u}</urlset>\n')
    open(os.path.join(D, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(f'User-agent: *\nAllow: /\n\nSitemap: {DOM}sitemap.xml\n')

if __name__ == '__main__':
    glowna(); o_firmie(); oferta(); projektowanie(); budowa(); wnetrza(); gremagor(); realizacje(); projekty(); kontakt(); polityka(); sitemap()
    print('ok', len(STRONY), 'stron')
