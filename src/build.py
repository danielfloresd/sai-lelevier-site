#!/usr/bin/env python3
"""Build the redesigned Sai Lelevier site from the original pages in orig/ into out/."""
import html, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
ORIG, OUT, BUILD = (os.path.join(ROOT, p) for p in ('original', 'build-out', 'src'))
V = '3'  # asset cache-buster
SITE = 'https://www.sailelevier.com'

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for f in ('lelevier.css', 'lelevier.js'):
    shutil.copy(os.path.join(BUILD, f), OUT)
shutil.copy(os.path.join(BUILD, 'idioma-lelevier.js'), OUT)

def read(name):
    return open(os.path.join(ORIG, name), encoding='utf-8').read()

# Pixel sizes of the artwork images (served from the Wix CDN), used for width/height attributes.
DIMS = {
    '/media/cuaderno-1.webp': (1061, 1600), '/media/cuaderno-3.webp': (1157, 1536), '/media/cuaderno-6.webp': (1277, 1600),
    '/media/cuaderno-9.webp': (1294, 1600), '/media/cuaderno-4.webp': (908, 1600), '/media/cuaderno-5.webp': (1368, 1600),
    '/media/cuaderno-10.webp': (1080, 585), '/media/cuaderno-7.webp': (1283, 1600), '/ali.webp': (1057, 1568),
    '/media/cuaderno-8.webp': (675, 848), '/astronauta_oso.webp': (1080, 1405),
}
def dims(path):
    return DIMS[path]

def wix(url, w=1100):
    """Resize a static.wixstatic.com media URL through Wix's image CDN (WebP)."""
    m = re.match(r'https://static\.wixstatic\.com/media/([^/"\']+?~mv2\.(?:png|jpe?g))$', url)
    if not m:
        return url
    name = m.group(1).split('~')[0]
    return f'{url}/v1/fit/w_{w},h_{w},q_82,enc_auto/{name}.webp'

MEDIA = {
    '/media/cuaderno-1.webp': 'd6ab05_fa2c3001d49543049f12f08ea8b2b0ff~mv2.jpeg', '/media/cuaderno-2.webp': 'd6ab05_1869d833f2a8487b8f62fb59304688de~mv2.jpeg',
    '/media/cuaderno-3.webp': 'd6ab05_932157d07b164787948d55234fd424b7~mv2.jpeg', '/media/cuaderno-4.webp': 'd6ab05_260a56a0c5cd414289aa3c5a5a204601~mv2.jpeg',
    '/media/cuaderno-5.webp': 'd6ab05_fd970cbc03bc45dbae5d5839b2eab2ef~mv2.jpeg', '/media/cuaderno-6.webp': 'd6ab05_57730f704e894ee890f8c548dcd5cfc2~mv2.jpeg',
    '/media/cuaderno-7.webp': 'd6ab05_ae8fbbfdb928407b9191e622a077f848~mv2.jpeg', '/media/cuaderno-8.webp': 'd6ab05_3fc7b13834f248b49c9c5c71135f1119~mv2.jpeg',
    '/media/cuaderno-9.webp': 'd6ab05_30e8cf34edba45c6af4d10537be503ae~mv2.jpeg', '/media/cuaderno-10.webp': 'd6ab05_1dc3d67e910c451f8499829963afb7a7~mv2.png',
    '/ali.webp': 'd6ab05_cda700049d2649b09e24417703b397be~mv2.jpg', '/astronauta_oso.webp': 'd6ab05_92ef13470bf24718aec4fb463c768a74~mv2.jpg',
    '/obra_bicicleta.webp': 'd6ab05_1d9b7426dea3408da007a7dacce91a52~mv2.jpg', '/cebra_ricardo.webp': 'd6ab05_082fb27675064aa792ffc386e5b605a4~mv2.jpg',
    '/omar_2024_01.webp': 'd6ab05_4fc2d7322e7a4a87ad01b4ab837c7281~mv2.jpg', '/omar_2024_02.webp': 'd6ab05_448a16fca66e470886607baef7bedac9~mv2.jpg',
    '/omar_2024_03.webp': 'd6ab05_92dd96cec4374d5f8e3cb9074666366f~mv2.jpg', '/omar_2024_second_01.webp': 'd6ab05_297f51a44f9c45c189f2edd2a2775102~mv2.jpg',
    '/omar_2024_second_02.webp': 'd6ab05_0dbdd56136b9424a830e914309ead0af~mv2.jpg', '/omar_2024_second_03.webp': 'd6ab05_21fe74869f6d4c09b47f6acdfe94e76c~mv2.jpg',
}
def W(local, w=1100):
    """Local optimized path -> the same image served from the Wix image CDN at width w."""
    return wix('https://static.wixstatic.com/media/' + MEDIA[local], w)

def esc(s):
    return html.escape(s, quote=True)

# ---------------------------------------------------------------- shared chrome
T = {
    'es': dict(home='/', work='/#obra', academy='/academia.html', gallery='/galeria.html', contact='/#contacto',
               n_work='Obras', n_academy='Talleres', n_gallery='Galería', n_contact='Contacto',
               nav='Navegación principal', menu='Abrir menú', skip='Saltar al contenido', lang='Idioma',
               f_tag='Artista plástica · Hermosillo, Sonora, México', f_explore='Explorar', f_follow='Seguir',
               f_rights='© 2026 Sai Lelevier · Derechos reservados', top='Volver arriba ↑',
               academy_name='Academia Lelevier', gallery_name='Galería Lelevier'),
    'en': dict(home='/en.html', work='/en.html#obra', academy='/workshops.html', gallery='/gallery.html', contact='/en.html#contacto',
               n_work='Artwork', n_academy='Workshops', n_gallery='Gallery', n_contact='Contact',
               nav='Main navigation', menu='Open menu', skip='Skip to content', lang='Language',
               f_tag='Visual artist · Hermosillo, Sonora, Mexico', f_explore='Explore', f_follow='Follow',
               f_rights='© 2026 Sai Lelevier · All rights reserved', top='Back to top ↑',
               academy_name='Lelevier Art Academy', gallery_name='Lelevier Gallery'),
}
ALT = {  # page -> (es, en)
    'index.html': ('/', '/en.html'), 'en.html': ('/', '/en.html'),
    'academia.html': ('/academia.html', '/workshops.html'), 'workshops.html': ('/academia.html', '/workshops.html'),
    'galeria.html': ('/galeria.html', '/gallery.html'), 'gallery.html': ('/galeria.html', '/gallery.html'),
}
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,300;1,400'
         '&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&family=Italiana&display=swap">')

def head_common(og_image=None, preload=None):
    out = ['<meta name="theme-color" content="#0e0d0b">', FONTS,
           f'<link rel="stylesheet" href="/lelevier.css?v={V}">',
           '<script>document.documentElement.classList.add("js")</script>',
           f'<script defer src="/lelevier.js?v={V}"></script>']
    if preload:
        out.insert(0, f'<link rel="preload" as="image" href="{preload}" fetchpriority="high">')
    if og_image:
        out.append(f'<meta property="og:image" content="{og_image}"><meta name="twitter:card" content="summary_large_image">')
    return ''.join(out)

def header(lang, page, current):
    t = T[lang]; es_url, en_url = ALT[page]
    cur = lambda k: ' aria-current="page"' if k == current else ''
    return (f'<a class="skip" href="#main">{t["skip"]}</a>'
            f'<header class="site-header"><a class="brand" href="{t["home"]}">SAI LELEVIER</a>'
            f'<button class="menu-btn" type="button" aria-label="{t["menu"]}" aria-expanded="false" aria-controls="site-nav"><span></span><span></span></button>'
            f'<nav class="site-nav" id="site-nav" aria-label="{t["nav"]}">'
            f'<a href="{t["work"]}"{cur("work")}>{t["n_work"]}</a><a href="{t["academy"]}"{cur("academy")}>{t["n_academy"]}</a>'
            f'<a href="{t["gallery"]}"{cur("gallery")}>{t["n_gallery"]}</a><a href="{t["contact"]}">{t["n_contact"]}</a>'
            f'<div role="group" class="lang language-flags" aria-label="{t["lang"]}">'
            f'<a lang="es" href="{es_url}" title="Español"{" aria-current=\"page\"" if lang == "es" else ""}>ES</a>'
            f'<a lang="en" href="{en_url}" title="English"{" aria-current=\"page\"" if lang == "en" else ""}>EN</a></div>'
            f'</nav></header>')

def footer(lang):
    t = T[lang]
    return (f'<footer class="site-footer"><div class="wrap"><div class="footer-grid">'
            f'<div><a class="brand" href="{t["home"]}">SAI LELEVIER</a><p>{t["f_tag"]}</p></div>'
            f'<div><h4>{t["f_explore"]}</h4><ul><li><a href="{t["work"]}">{t["n_work"]}</a></li>'
            f'<li><a href="{t["academy"]}">{t["academy_name"]}</a></li><li><a href="{t["gallery"]}">{t["gallery_name"]}</a></li></ul></div>'
            f'<div><h4>{t["f_follow"]}</h4><ul>'
            f'<li><a href="https://www.instagram.com/sailelevier/" target="_blank" rel="noopener noreferrer">@sailelevier ↗</a></li>'
            f'<li><a href="https://www.instagram.com/academiadeartelelevier/" target="_blank" rel="noopener noreferrer">@academiadeartelelevier ↗</a></li>'
            f'<li><a href="https://www.instagram.com/galeria_lelevier/" target="_blank" rel="noopener noreferrer">@galeria_lelevier ↗</a></li>'
            f'<li><a href="https://www.artsy.net/artist/sahira-lelevier" target="_blank" rel="noopener noreferrer">Artsy ↗</a></li></ul></div>'
            f'</div><div class="footer-bottom"><span>{t["f_rights"]}</span><a class="to-top" href="#main">{t["top"]}</a></div></div></footer>')

def strip_head(src):
    """Keep the original SEO head (title, meta, canonical, hreflang, JSON-LD, language script); drop styles and fonts."""
    head = src[src.index('<head>') + 6: src.index('</head>')]
    head = re.sub(r'<style[^>]*>.*?</style>', '', head, flags=re.S)
    head = re.sub(r'<link[^>]+(fonts\.g(oogleapis|static)\.com|menu-lelevier\.css)[^>]*>', '', head)
    return head.strip()

def page(src_name, lang, body, og_image=None, preload=None):
    src = read(src_name)
    head = strip_head(src)
    return (f'<!DOCTYPE html>\n<html lang="{"es-MX" if lang == "es" else "en"}"><head>{head}'
            f'{head_common(og_image, preload)}</head><body>{body}</body></html>\n')

# ---------------------------------------------------------------- home (index / en)
WORKS = [  # image, title, es meta, en meta
    ('/media/cuaderno-1.webp', 'La Perla', 'Obra principal', 'Featured painting'),
    ('/media/cuaderno-3.webp', 'La joven de la máscara', 'Retrato · reinterpretación', 'Portrait · reinterpretation'),
    ('/media/cuaderno-6.webp', 'Mirada enmascarada', 'Retrato · símbolo', 'Portrait · symbolism'),
    ('/media/cuaderno-9.webp', 'Ícono reinterpretado', 'Retrato · apropiación', 'Portrait · appropriation'),
    ('/media/cuaderno-4.webp', 'Espíritu del desierto', 'Figura · territorio', 'Figure · landscape'),
    ('/media/cuaderno-5.webp', 'El misterio de las máscaras', 'Símbolos · composición', 'Symbols · composition'),
    ('/media/cuaderno-10.webp', 'Territorio Liminal', 'Óleo · 1.80 × 1.00 m', 'Oil · 1.80 × 1.00 m'),
    ('/media/cuaderno-7.webp', 'Fuerza interior', 'Animalia · color', 'Animalia · color'),
    ('/ali.webp', 'El triunfo', 'Figura · memoria', 'Figure · memory'),
    ('/media/cuaderno-8.webp', 'Danza suspendida', 'Obra en espacio', 'Artwork in context'),
    ('/astronauta_oso.webp', 'Sin título (astronauta y oso)', 'Pintura · monocromía', 'Monochrome painting'),
]
ACADEMY_IMG = 'https://static.wixstatic.com/media/d6ab05_2ac8a61ec6ff4145b4054001651a8fd0~mv2.png'

HOME = {
    'es': dict(
        src='index.html',
        hero_eyebrow='Artista plástica · Hermosillo, Sonora',
        hero_p='Retrato, figura femenina y simbolismo: una pintura donde la identidad, la imaginación y la emoción se encuentran.',
        hero_cta='Ver obra', hero_cta2='Contacto', hero_cap='En portada: «La Perla»', scroll='Desliza',
        worlds_eyebrow='Tres mundos', worlds_title='Pintura, enseñanza<br>y encuentro',
        worlds=[('#obra', '/media/cuaderno-6.webp', 'Obra de Sai Lelevier', 'Obras', 'Retratos y universos simbólicos de la artista.', 'Ver obras', 'https://www.instagram.com/sailelevier/', '@sailelevier'),
                ('/academia.html', wix(ACADEMY_IMG, 900), 'Alumnas de un taller de pintura en Academia Lelevier', 'Talleres', 'Clases y workshops con artistas invitados en Academia Lelevier.', 'Ver talleres', 'https://www.instagram.com/academiadeartelelevier/', '@academiadeartelelevier'),
                ('/galeria.html', '/obra_bicicleta.webp', 'Obra con bicicleta y libélulas, presentada en Galería Lelevier', 'Galería', 'Arte contemporáneo de artistas invitados en Plaza Rioja.', 'Visitar galería', 'https://www.instagram.com/galeria_lelevier/', '@galeria_lelevier')],
        work_eyebrow='Selección de obra', work_title='Obra seleccionada',
        work_p='Una selección de pinturas que exploran el retrato, la identidad y el encuentro entre lo real y lo imaginario.',
        artsy='Ver obras en Artsy ↗',
        series_eyebrow='Líneas de investigación', series_title='Series y exploraciones',
        series_p='La obra de Sai Lelevier se articula alrededor de la figura humana, la identidad y los elementos simbólicos que transforman lo cotidiano en narrativas visuales.',
        series=[('Retrato e identidad', 'La mirada, el gesto y la presencia como territorios de exploración.'),
                ('Universos simbólicos', 'Máscaras, metáforas visuales y relaciones entre realidad e imaginación.'),
                ('Obra en contexto', 'La pintura y su diálogo con el espacio que la rodea.')],
        about_alt='Sai Lelevier presentando una obra de arte', about_eyebrow='Acerca de la artista', about_title='El arte como forma de vida',
        about=['Sai Lelevier es una artista plástica y promotora cultural originaria de Tijuana, formada durante su infancia en Mexicali y radicada en Hermosillo, Sonora, desde 2010. Su vínculo con la pintura comenzó desde muy pequeña, cuando encontró en el dibujo y el color un espacio personal de expresión.',
               'Su práctica abarca técnicas como el óleo, acrílico, acuarela, dibujo y medios mixtos. Además de su producción artística, ha dedicado parte importante de su trayectoria a la enseñanza y difusión del arte, como fundadora y directora de Mirasol Studio.',
               'En su obra reciente destacan el retrato, la figura femenina, las máscaras y el diálogo entre la representación realista y los elementos simbólicos.'],
        about_link='Leer entrevista biográfica en Proyecto Puente ↗',
        quote='La pintura abre un espacio donde la identidad, la imaginación y la emoción se encuentran',
        contact_eyebrow='Conversemos', contact_title='Contacto profesional',
        contact_p='Consultas de galerías, curadores y coleccionistas · Exposiciones, representación y obra disponible.',
        artsy_profile='Artsy · Perfil de artista ↗'),
    'en': dict(
        src='en.html',
        hero_eyebrow='Visual artist · Hermosillo, Sonora',
        hero_p='Portraiture, the female figure and symbolism: painting where identity, imagination and emotion meet.',
        hero_cta='View artwork', hero_cta2='Contact', hero_cap='Featured: “La Perla”', scroll='Scroll',
        worlds_eyebrow='Three worlds', worlds_title='Painting, teaching<br>and community',
        worlds=[('#obra', '/media/cuaderno-6.webp', 'Artwork by Sai Lelevier', 'Artwork', 'Portraits and symbolic worlds by the artist.', 'View artwork', 'https://www.instagram.com/sailelevier/', '@sailelevier'),
                ('/workshops.html', wix(ACADEMY_IMG, 900), 'Students at a Lelevier Art Academy painting workshop', 'Workshops', 'Classes and guest-artist workshops at Lelevier Art Academy.', 'Explore workshops', 'https://www.instagram.com/academiadeartelelevier/', '@academiadeartelelevier'),
                ('/gallery.html', '/obra_bicicleta.webp', 'Artwork featuring a bicycle and dragonflies at Lelevier Gallery', 'Gallery', 'Contemporary art by guest artists at Plaza Rioja.', 'Visit the gallery', 'https://www.instagram.com/galeria_lelevier/', '@galeria_lelevier')],
        work_eyebrow='Portfolio', work_title='Selected paintings',
        work_p='Portraits and paintings exploring identity and the meeting of reality and imagination.',
        artsy='View artworks on Artsy ↗',
        series_eyebrow='Artistic practice', series_title='Series and explorations',
        series_p='Sai Lelevier explores the human figure and identity, using symbols to turn everyday encounters into visual narratives.',
        series=[('Portraiture and identity', 'Gaze, gesture and presence are starting points for these portraits.'),
                ('Symbolic worlds', 'Masks and visual metaphors connect reality with imagination.'),
                ('Art in context', 'How a painting interacts with the space around it.')],
        about_alt='Sai Lelevier presenting a painting', about_eyebrow='About the artist', about_title='Art as a way of life',
        about=['Sai Lelevier is a Mexican visual artist and cultural promoter. Born in Tijuana, she grew up in Mexicali and has lived in Hermosillo, Sonora, since 2010. As a child, she found a way to express herself through drawing and color.',
               'She works in oil, acrylic, watercolor, drawing and mixed media. Alongside her studio practice, she teaches and promotes the arts as the founder and director of Mirasol Studio.',
               'Her recent paintings explore portraiture, the female figure and masks, bringing realistic representation into dialogue with symbolism.'],
        about_link='Read her interview in Proyecto Puente (Spanish) ↗',
        quote='Painting opens a space where identity, imagination and emotion meet',
        contact_eyebrow='Get in touch', contact_title='Professional inquiries',
        contact_p='For galleries, curators and collectors interested in exhibitions, representation and available works.',
        artsy_profile='Artsy · Artist profile ↗'),
}

def build_home(lang):
    c = HOME[lang]; name = 'index.html' if lang == 'es' else 'en.html'
    w, h = dims('/media/cuaderno-1.webp')
    worlds = ''.join(
        f'<div data-reveal style="--d:{i*0.12}s"><a class="world" href="{href}"><img src="{img}" alt="{esc(alt)}" loading="lazy" decoding="async">'
        f'<div class="world-body"><div class="world-num">0{i+1}</div><h3>{title}</h3><p>{p}</p><span class="go">{go}</span></div></a>'
        f'<a class="world-ig" href="{ig}" target="_blank" rel="noopener noreferrer">Instagram · {ig_h} ↗</a></div>'
        for i, (href, img, alt, title, p, go, ig, ig_h) in enumerate(c['worlds']))
    arts = []
    for i, (src, title, m_es, m_en) in enumerate(WORKS):
        meta = m_es if lang == 'es' else m_en
        aw, ah = dims(src)
        arts.append(f'<figure class="art" data-reveal style="--d:{(i % 3)*0.1}s" data-zoom data-title="{esc(title)}" data-meta="{esc(meta)}" data-full="{W(src, 2000)}">'
                    f'<div class="art-frame"><img src="{W(src, 900)}" alt="{esc(title)} — Sai Lelevier" width="{aw}" height="{ah}" loading="{"eager" if i < 2 else "lazy"}" decoding="async"></div>'
                    f'<figcaption><span class="t"><span class="n">{i+1:02d}</span>{esc(title)}</span><span class="m">{esc(meta)}</span></figcaption></figure>')
    series = ''.join(f'<div data-reveal style="--d:{i*0.12}s"><span>0{i+1}</span><h3>{t}</h3><p>{p}</p></div>' for i, (t, p) in enumerate(c['series']))
    about = ''.join(f'<p>{p}</p>' for p in c['about'])
    t = T[lang]
    body = (header(lang, name, 'home') + '<main id="main">'
        f'<section class="hero"><div class="hero-media"><img src="{W('/media/cuaderno-1.webp', 1920)}" alt="La Perla — Sai Lelevier" width="{w}" height="{h}" fetchpriority="high" decoding="async"></div>'
        f'<div class="hero-inner"><div><div class="eyebrow" data-reveal>{c["hero_eyebrow"]}</div>'
        f'<h1 data-split>Sai<br>Lelevier</h1><p data-reveal style="--d:.5s">{c["hero_p"]}</p>'
        f'<div class="hero-actions" data-reveal style="--d:.65s"><a class="btn gold" href="#obra">{c["hero_cta"]} ↓</a><a class="btn" href="#contacto">{c["hero_cta2"]}</a></div></div>'
        f'<div class="hero-meta" data-reveal style="--d:.8s"><span class="hero-title-caption">{c["hero_cap"]}</span><span>Hermosillo · Sonora · México</span>'
        f'<div class="scroll-cue"><span>{c["scroll"]}</span><i></i></div></div></div></section>'
        f'<section class="section" id="areas"><div class="wrap"><div class="section-head"><div><div class="eyebrow" data-reveal>{c["worlds_eyebrow"]}</div>'
        f'<h2 class="h2" data-split>{c["worlds_title"]}</h2></div></div><div class="worlds">{worlds}</div></div></section>'
        f'<section class="section" id="obra" style="padding-top:0"><div class="wrap"><div class="section-head"><div><div class="eyebrow" data-reveal>{c["work_eyebrow"]}</div>'
        f'<h2 class="h2" data-split>{c["work_title"]}</h2></div><p class="lead" data-reveal>{c["work_p"]}</p></div>'
        f'<div class="art-grid">{"".join(arts)}</div>'
        f'<div class="artsy" data-reveal><a class="btn gold" href="https://www.artsy.net/artist/sahira-lelevier" target="_blank" rel="noopener noreferrer">{c["artsy"]}</a></div></div></section>'
        f'<section class="section" id="series" style="background:var(--bg-2)"><div class="wrap"><div class="eyebrow" data-reveal>{c["series_eyebrow"]}</div>'
        f'<h2 class="h2" data-split>{c["series_title"]}</h2><p class="lead" data-reveal>{c["series_p"]}</p><div class="series">{series}</div></div></section>'
        f'<section class="section" id="artista"><div class="wrap about"><div class="about-media" data-reveal><div class="frame" data-reveal="mask">'
        f'<img src="/media/cuaderno-2.webp" alt="{c["about_alt"]}" loading="lazy" decoding="async"></div></div>'
        f'<div class="copy"><div class="eyebrow" data-reveal>{c["about_eyebrow"]}</div><h2 class="h2" data-split>{c["about_title"]}</h2>'
        f'<div data-reveal>{about}<a class="link-line source" href="https://proyectopuente.com.mx/2024/03/31/sahira-lelevier-convirtio-sus-pasatiempos-de-nina-en-clases-y-promueve-el-arte-en-la-escuela-mirasol-studio-de-hermosillo/" target="_blank" rel="noopener">{c["about_link"]}</a></div></div></div></section>'
        f'<section class="quote"><blockquote data-split>{"«" if lang == "es" else "“"}{c["quote"]}{"»" if lang == "es" else "”"}</blockquote><cite data-reveal>Sai Lelevier</cite></section>'
        f'<section class="section contact" id="contacto"><div class="wrap"><div class="eyebrow center" data-reveal>{c["contact_eyebrow"]}</div>'
        f'<h2 class="h2" data-split>{c["contact_title"]}</h2><p class="lead" data-reveal>{c["contact_p"]}</p>'
        f'<div class="contact-links" data-reveal><a class="btn gold" href="https://wa.me/526621960702" target="_blank" rel="noopener noreferrer">WhatsApp · +52 662 196 0702 ↗</a>'
        f'<a class="btn" href="https://www.instagram.com/sailelevier/" target="_blank" rel="noopener noreferrer">Instagram · @sailelevier ↗</a>'
        f'<a class="btn" href="https://www.artsy.net/artist/sahira-lelevier" target="_blank" rel="noopener noreferrer">{c["artsy_profile"]}</a></div></div></section>'
        '</main>' + footer(lang))
    return page(c['src'], lang, body, og_image=W('/media/cuaderno-1.webp', 1200), preload=W('/media/cuaderno-1.webp', 1920))

# ---------------------------------------------------------------- partner gallery (galeria / gallery)
PAPAYON = 'https://static.wixstatic.com/media/d6ab05_8909ebd58c654727a6dec3caa675df25~mv2.jpg'
GAL_HERO = wix(PAPAYON, 1920)
def build_gallery(lang):
    name = 'galeria.html' if lang == 'es' else 'gallery.html'
    src = read(name)
    intro = re.search(r'<p class="intro">(.*?)</p>', src, re.S).group(1)
    title = re.search(r'<h1>(.*?)</h1>', src).group(1)
    cards, artists = [], []
    for i, a in enumerate(re.findall(r'<article class="card">(.*?)</article>', src, re.S)):
        artist = re.search(r'<div class="artist">(.*?)</div>', a).group(1)
        base = re.sub(r'\s*\(.*\)$', '', artist)
        if base not in artists:
            artists.append(base)
        meta = re.search(r'<div class="meta">(.*?)</div>', a)
        link = re.search(r'<a class="source" href="([^"]+)"[^>]*>(.*?)</a>', a)
        img = re.search(r'<img[^>]*?alt="([^"]*)"[^>]*?src="([^"]+)"|<img[^>]*?src="([^"]+)"[^>]*?alt="([^"]*)"', a)
        frame = re.search(r'<iframe[^>]*src="([^"]+)"[^>]*title="([^"]*)"', a)
        if img:
            alt, url = (img.group(1), img.group(2)) if img.group(2) else (img.group(4), img.group(3))
            url = url.replace('/cebra_ricardo.jpg', '/cebra_ricardo.webp')
            full = wix(url, 1800)
            media = (f'<div class="img" data-zoom data-title="{esc(artist)}" data-meta="{esc(meta.group(1) if meta else T[lang]["gallery_name"])}" data-full="{full}">'
                     f'<img src="{wix(url, 800)}" alt="{alt}" loading="lazy" decoding="async"></div>')
        else:
            media = f'<iframe class="embed" src="{frame.group(1)}" title="{frame.group(2)}" loading="lazy" allowfullscreen></iframe>'
        meta_html = f'<div class="meta">{meta.group(1)}</div>' if meta else ''
        link_html = f'<a class="source" href="{link.group(1)}" target="_blank" rel="noopener">{link.group(2)}</a>' if link else ''
        body = f'<div class="body">{meta_html}<div class="artist">{artist}</div>{link_html}</div>'
        cards.append(f'<article class="card" data-reveal style="--d:{(i % 3)*0.1}s">{media}{body}</article>')
    es = lang == 'es'
    chips = ''.join(f'<span>{a}</span>' for a in artists)
    body = (header(lang, name, 'gallery') + '<main id="main">'
        f'<section class="page-hero"><div class="bg"><img src="{GAL_HERO}" alt="" fetchpriority="high" decoding="async" style="object-position:center 35%"></div>'
        f'<div class="wrap"><div class="eyebrow" data-reveal>Hermosillo · Sonora · Plaza Rioja</div><h1 class="display" data-split>{title}</h1>'
        f'<p class="lead" data-reveal style="--d:.4s">{intro}</p><div class="artist-chips" data-reveal style="--d:.55s">{chips}</div></div></section>'
        f'<section class="section" style="padding-top:clamp(50px,6vw,90px)"><div class="wrap"><div class="section-head"><div><div class="eyebrow" data-reveal>{"Selección" if es else "Selection"}</div>'
        f'<h2 class="h2" data-split>{"Obras en la galería" if es else "Works at the gallery"}</h2></div>'
        f'<a class="btn gold" data-reveal href="https://wa.me/526621960702" target="_blank" rel="noopener noreferrer">{"Información sobre las obras" if es else "Artwork inquiries"} · 662 196 0702 ↗</a></div>'
        f'<div class="gal-grid">{"".join(cards)}</div></div></section>'
        f'<section class="section" style="background:var(--bg-2)"><div class="wrap visit"><div><div class="eyebrow" data-reveal>{"Visítanos" if es else "Visit us"}</div>'
        f'<h2 class="h2" data-split>{"La galería" if es else "The gallery"}</h2></div><dl data-reveal>'
        f'<div><dt>{"Dirección" if es else "Address"}</dt><dd>Blvd. Colosio {"y" if es else "and"} Quintero Arce, Plaza Rioja, Hermosillo</dd></div>'
        f'<div><dt>{"Teléfono" if es else "Phone"}</dt><dd><a href="tel:+526621960702">662 196 0702</a></dd></div>'
        f'<div><dt>Instagram</dt><dd><a href="https://www.instagram.com/galeria_lelevier/" target="_blank" rel="noopener noreferrer">@galeria_lelevier ↗</a></dd></div></dl></div></section>'
        '</main>' + footer(lang))
    return page(name, lang, body, og_image=wix(PAPAYON, 1200), preload=GAL_HERO)

# ---------------------------------------------------------------- academy (academia / workshops): restyle in place
def build_academy(lang):
    name = 'academia.html' if lang == 'es' else 'workshops.html'
    src = read(name)
    body = src[src.index('<body>') + 6: src.index('</body>')]
    # header
    body = re.sub(r'<header class="site-header">.*?</header>', header(lang, name, 'academy'), body, count=1, flags=re.S)
    # hero
    hero = re.search(r'<section class="hero">(.*?)</section>', body, re.S)
    eyebrow = re.search(r'<div class="eyebrow">(.*?)</div>', hero.group(1)).group(1)
    h1 = re.search(r'<h1>(.*?)</h1>', hero.group(1)).group(1)
    p = re.search(r'<p>(.*?)</p>', hero.group(1)).group(1)
    cta = re.search(r'<a class="cta" href="([^"]+)">(.*?)</a>', hero.group(1))
    hero_img = wix('https://static.wixstatic.com/media/d6ab05_ffb1db17aab84a2eb314312685818c57~mv2.png', 1920)
    new_hero = (f'<section class="page-hero"><div class="bg"><img src="{hero_img}" alt="" fetchpriority="high" decoding="async"></div>'
                f'<div class="wrap"><div class="eyebrow" data-reveal>{eyebrow}</div><h1 class="display" data-split>{h1}</h1>'
                f'<p class="lead" data-reveal style="--d:.45s">{p}</p><a class="btn gold" data-reveal style="--d:.6s" href="{cta.group(1)}">{cta.group(2)}</a></div></section>')
    body = body.replace(hero.group(0), new_hero)
    # intro
    body = body.replace('<section class="intro">', '<section class="section"><div class="wrap intro" data-reveal>', 1)
    body = body.replace('</section><section class="catalog" id="catalogo">',
                        '</div></section><section class="section" id="catalogo" style="padding-top:0"><div class="wrap">', 1)
    body = body.replace('<div class="section-title">', '<div class="section-title" data-reveal>', 1)
    body = re.sub(r'(<div class="section-title" data-reveal>.*?)<h2>', r'\1<h2 class="h2">', body, count=1, flags=re.S)
    body = re.sub(r'(<div class="wrap intro" data-reveal>.*?)<h2>', r'\1<h2 class="h2">', body, count=1, flags=re.S)
    body = re.sub(r'(<div class="section-title" data-reveal>.*?)<p>', r'\1<p class="lead">', body, count=1, flags=re.S)
    # filters + search -> sticky toolbar
    body = re.sub(r'(<div class="filters">.*?</div>)(<input[^>]*id="search"[^>]*/?>)', r'<div class="catalog-tools">\1\2</div>', body, count=1, flags=re.S)
    body = re.sub(r'<button class="filter( active)?"', lambda m: f'<button type="button" aria-pressed="{"true" if m.group(1) else "false"}" class="filter{m.group(1) or ""}"', body)
    # group counts
    body = re.sub(r'\s*<span style="font:12px DM Sans,sans-serif;color:#958e85">(\(\d+\))</span>', r' <span class="count">\1</span>', body)
    # contact band + footer
    empty = 'Sin resultados. Prueba otra búsqueda.' if lang == 'es' else 'No results. Try another search.'
    body = body.replace('</section><section class="contact" id="contacto">',
                        f'<p class="empty">{empty}</p></div></section><section class="section cta-band" id="contacto" style="background:var(--bg-2)"><div class="wrap">', 1)
    body = re.sub(r'(<section class="section cta-band"[^>]*><div class="wrap">)<div class="eyebrow">', r'\1<div class="eyebrow center" data-reveal>', body)
    body = re.sub(r'(<section class="section cta-band".*?)<h2>(.*?)</h2><p>(.*?)</p>',
                  r'\1<h2 class="h2" data-split>\2</h2><p class="lead" data-reveal>\3</p><div class="contact-links" data-reveal>', body, count=1, flags=re.S)
    body = re.sub(r'<a class="cta" href="(https://www\.instagram[^"]+)"', r'<a class="btn" href="\1"', body)
    body = re.sub(r'<a class="cta" href="(https://wa\.me[^"]+)"', r'<a class="btn gold" href="\1"', body)
    body = body.replace('</section></main>', '</div></div></section></main>', 1)
    body = re.sub(r'<footer>.*?</footer>', footer(lang), body, count=1, flags=re.S)
    # drop inline catalog script (lelevier.js handles filtering) and inline onclick handlers
    body = re.sub(r'<script>.*?</script>', '', body, flags=re.S)
    body = re.sub(r"""\sonclick=(["']).*?\1""", '', body)
    # media optimisation
    body = re.sub(r'src="(omar_2024[^"]+)\.jpg"', r'src="/\1.webp" decoding="async"', body)
    body = re.sub(r'(src|poster)="(https://static\.wixstatic\.com/media/[^"]+)"', lambda m: f'{m.group(1)}="{wix(m.group(2), 1000)}"', body)
    body = body.replace('preload="metadata"', 'preload="none"')
    body = body.replace('<main>', '<main id="main">', 1)
    # copy fix: internal editing note had leaked into the public Spanish text
    body = body.replace('Predomina 7–9 nov en anuncios; un post dice 6–8. No ocultar discrepancia',
                        'La mayoría de los anuncios indican 7–9 nov; una publicación menciona 6–8 nov.')
    og = wix('https://static.wixstatic.com/media/d6ab05_ffb1db17aab84a2eb314312685818c57~mv2.png', 1200)
    return page(name, lang, body, og_image=og, preload=hero_img)

pages = {'index.html': build_home('es'), 'en.html': build_home('en'),
         'galeria.html': build_gallery('es'), 'gallery.html': build_gallery('en'),
         'academia.html': build_academy('es'), 'workshops.html': build_academy('en')}
for n in pages:
    pages[n] = re.sub(r'"(/[\w/-]+\.webp)"', lambda m: f'"{W(m.group(1))}"', pages[n])
for n, s in pages.items():
    open(os.path.join(OUT, n), 'w', encoding='utf-8').write(s)
    print(f'{n:16} {len(read(n).encode()):>7} -> {len(s.encode()):>7} bytes')
