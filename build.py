#!/usr/bin/env python3
"""Nomes do Brasil — significado dos nomes: origem, variantes e nomes
parecidos. Base estática gerada (padrão da frota WebMint).
Cor: verde-Brasil duro #009739 sobre branco puro.
Revisão profunda em 11 de dezembro de 2026 (REVIEW_11DEC.md).

REGRAS DE QUALIDADE (para vencer o concorrente):
- Só nomes canônicos têm página. Grafias alternativas (“grafia de…”,
  “variante de…”) NÃO viram páginas: aparecem como variantes na página
  do nome canônico — busca encontra todas, sem páginas duplicadas.
- Significado = etimologia consagrada (Behind the Name / Dicionário de
  Nomes Próprios). Nada inventado; quando a origem é debatida, dizemos.
- Famosos só quando verificáveis (personagens bíblicos, figuras
  históricas e nomes públicos inconfundíveis).
"""
import json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_names import NAMES as RAW_NAMES

BASE = "https://nomes-brasil.pages.dev"
BRAND = "Nomes do Brasil"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "11 de dezembro de 2026"
ACCENT = "#009739"


def slugify(s):
    s = unicodedata.normalize("NFD", s.strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


KEEP_GRAFIA = {"matheus", "isaac", "thiago"}  # grafias tão consagradas que merecem página


def _is_grafia(meaning, slug):
    # Só o INÍCIO do significado marca grafia/variante. (Antes, qualquer
    # menção a "grafia" no texto derrubava nomes canônicos: Beatriz,
    # Ísis, Stella e Maria Luiza ficaram sem página — corrigido 11 dez.)
    if slug in KEEP_GRAFIA:
        return False
    m = meaning.lower()
    return m.startswith(("grafia", "variante", "registro duplicado",
                         "registro consagrado", "registro brasileiro",
                         "registro de", "registro final"))


def load_names():
    by = {}
    dropped = []  # grafias sem página: viram variantes buscáveis do canônico
    for raw in RAW_NAMES:
        e = (tuple(raw) + ("",) * 7)[:7]
        name, gender, origin, meaning, variants, famous, tags = (x.strip() for x in e)
        if not name or gender not in ("M", "F") or not meaning:
            continue
        # Reparo de campos trocados na base (11 dez): 20 famosos estavam
        # no campo de tags (nunca exibidos) e Lísias tinha "biblico" no
        # campo de famosos (exibido como se fosse uma pessoa).
        if famous == "biblico" and not tags:
            famous, tags = "", "biblico"
        elif tags and tags != "biblico" and not famous:
            famous, tags = tags, ""
        slug = slugify(name)
        if _is_grafia(meaning, slug):
            dropped.append((name, meaning))
            continue
        entry = {"name": name, "slug": slug, "gender": gender, "origin": origin,
                 "meaning": meaning, "variants": [v.strip() for v in variants.split(",") if v.strip()],
                 "famous": famous, "tags": tags}
        if slug in by:
            old = by[slug]
            # prefere a grafia acentuada como nome de exibição
            if any(ord(c) > 127 for c in name) and not any(ord(c) > 127 for c in old["name"]):
                entry["variants"] = sorted(set(old["variants"] + entry["variants"] + [old["name"]]))
                by[slug] = entry
            else:
                old["variants"] = sorted(set(old["variants"] + entry["variants"] + [name]))
            continue
        by[slug] = entry
    # Liga cada grafia derrubada ao nome canônico citado no significado
    # ("grafia brasileira de Alexandra…"), seguindo cadeias
    # (Allicia → Alícia → Alice). Sem isto, 105 grafias da base não
    # eram encontradas pela busca de jeito nenhum.
    dropped_target = {}
    for dname, dmeaning in dropped:
        m = re.search(r"\bde ([A-ZÀ-Þ][\wÀ-ÿ']+(?: [A-ZÀ-Þ][\wÀ-ÿ']+)?)(?:/([A-ZÀ-Þ][\wÀ-ÿ']+))?", dmeaning)
        if m:
            cands = [slugify(m.group(1))] + ([slugify(m.group(2))] if m.group(2) else [])
            tgt = next((c for c in cands if c != slugify(dname)), cands[0])
            # duplicatas da base não podem trocar um alvo bom por si mesmas
            if tgt != slugify(dname) or slugify(dname) not in dropped_target:
                dropped_target[slugify(dname)] = tgt
    # dono de cada variante já registrada (Michael → Miguel, Alana → Allana)
    owner = {}
    for e in by.values():
        for v in e["variants"]:
            owner.setdefault(slugify(v), e["slug"])

    def resolve(slug, seen=None):
        seen = seen or set()
        while slug and slug not in by and slug not in seen:
            seen.add(slug)
            slug = dropped_target.get(slug) or owner.get(slug)
        return slug if slug in by else None

    for dname, _ in dropped:
        target = resolve(dropped_target.get(slugify(dname)))
        if target and slugify(dname) != target:
            by[target]["variants"] = sorted(set(by[target]["variants"] + [dname]))
    # Variantes que são o próprio nome (452 casos) não são variantes:
    # a busca já ignora acentos. Fora dos chips e do índice.
    for e in by.values():
        e["variants"] = [v for v in e["variants"] if slugify(v) != e["slug"]]
    names = sorted(by.values(), key=lambda e: norm(e["name"]))
    # liga variantes que têm página própria
    for e in names:
        e["variant_links"] = [by[slugify(v)] for v in e["variants"] if slugify(v) in by and slugify(v) != e["slug"]]
    return names


NAMES = load_names()
BY_SLUG = {e["slug"]: e for e in NAMES}
ORIGINS = sorted({e["origin"] for e in NAMES}, key=norm)
LETTERS = sorted({e["slug"][0].upper() for e in NAMES})

# Ranking Arpen-Brasil 2025 (Portal da Transparência do Registro Civil),
# verificado em 7 dez 2026 na imprensa nacional (dados dos cartórios).
RANK_GERAL = [("Helena", 28271), ("Ravi", 21982), ("Miguel", 21654), ("Maitê", 20677),
              ("Cecília", 20378), ("Heitor", 17751), ("Arthur", 17514),
              ("Maria Cecília", 16889), ("Theo", 16766), ("Aurora", 16506)]
RANK_F = [("Helena", 28271), ("Maitê", 20677), ("Cecília", 20378), ("Maria Cecília", 16889),
          ("Aurora", 16506), ("Alice", 14777), ("Laura", 14487), ("Antonella", 10436),
          ("Ísis", 10378), ("Heloísa", 9703)]
RANK_M = [("Ravi", 21982), ("Miguel", 21654), ("Heitor", 17751), ("Arthur", 17514),
          ("Theo", 16766), ("Gael", 16201), ("Bernardo", 15395), ("Davi", 14425),
          ("Noah", 14182), ("Samuel", 14021)]

NAV = [("Buscar nomes", "/nomes/"), ("Nomes bíblicos", "/listas/nomes-biblicos/"),
       ("Em alta 2026", "/listas/nomes-em-alta/"), ("Origens", "/origens/"),
       ("Meus favoritos", "/favoritos/"), ("Sobre", "/sobre/")]

# Contagens de registros 2025 exatamente como citadas nos rankings acima
# (Arpen-Brasil / Portal da Transparência) — usadas na comparação de
# favoritos. Nomes fora dos rankings NÃO têm contagem: nunca extrapolar.
RANK_COUNTS = {}
for _n, _c in RANK_GERAL + RANK_F + RANK_M:
    RANK_COUNTS[slugify(_n)] = _c


# Adjetivo feminino da origem ("origem grega", nunca "origem grego").
ORIGEM_F = {"Albanês": "albanesa", "Alemão": "alemã", "Árabe": "árabe",
            "Aramaico": "aramaica", "Basco": "basca", "Celta": "celta",
            "Egípcio": "egípcia", "Escandinavo": "escandinava",
            "Eslavo": "eslava", "Espanhol": "espanhola",
            "Fenício": "fenícia", "Francês": "francesa", "Galês": "galesa",
            "Germânico": "germânica", "Grego": "grega",
            "Hebraico": "hebraica", "Inglês": "inglesa",
            "Irlandês": "irlandesa", "Italiano": "italiana",
            "Latim": "latina", "Persa": "persa", "Português": "portuguesa",
            "Russo": "russa", "Sânscrito": "sânscrita", "Tupi": "tupi",
            "Turco": "turca"}


def origem_f(origin):
    return ORIGEM_F.get(origin, origin.lower())


def fit_desc(text, pads=()):
    """Meta description entre 140 e 160 caracteres: completa com frases
    reais (pads) ou corta numa fronteira de palavra — nunca no meio."""
    text = " ".join(text.split())
    for pad in pads:
        if len(text) >= 140:
            break
        text = text.rstrip(".") + ". " + pad
    if len(text) > 160:
        cut = text[:157].rsplit(" ", 1)[0].rstrip(" ,;:")
        text = cut + "…"
    return text


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(title, desc, path, ld_extra="", noindex=False):
    assert len(title) <= 60, (len(title), title)
    desc = fit_desc(desc, (
        "Veja significado, origem, variantes e nomes que combinam",
        "Grátis, sem cadastro, direto no celular",
        "Etimologia dos dicionários de nomes, sem significados inventados"))
    url = BASE + path
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite",
                     "name": BRAND, "url": BASE + "/",
                     "potentialAction": {"@type": "SearchAction",
                                         "target": BASE + "/nomes/?q={busca}",
                                         "query-input": "required name=busca"}})
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ''
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}{canon}
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<meta name="msvalidate.01" content="1E87C6B7FD19545AFC1FB12AB9DDC39A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/favicon-16.png" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Nunito:wght@700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=rounded18">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><img class="mark" src="/assets/logo.svg" alt="" width="38" height="38"><span>Nomes <em>do Brasil</em></span></a>
    <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main>
"""


SISTERS = [
    ("Whirlpop", "W", "#FF2E7E", "https://whirlpop.pages.dev", "Roleta de nomes — ideal para desempatar a escolha do nome do bebê"),
    ("Datemint", "D", "#6d34e0", "https://datemint.pages.dev", "Calculadoras de datas e idade — descubra o dia da semana em que o bebê nasce"),
    ("WebMint", "W", "#25FB8E", "https://webmintpk.pages.dev", "Todos os nossos sites gratuitos em um só lugar"),
]


def sisters():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}">'
        f'<span class="sister-mark">{m}</span><span class="sister-body"><strong>{n}</strong>'
        f'<span>{d}</span></span><span class="sister-go">Abrir →</span></a>'
        for n, m, c, u, d in SISTERS)
    return f"""<section class="sisters">
  <h2>Sites relacionados</h2>
  <div class="sister-grid">{cards}</div>
</section>
"""


# ------------------------------------------------------------ fleet directory
DIRECTORY = [('Study & Scholarships',
  [('ScholarPath', 'https://web.scholarpath.workers.dev', 'Scholarships for Pakistani students'),
   ('Scholarship Deadline Wire', 'https://scholarship-deadline-wire.pages.dev', 'Verified scholarship deadlines, dated'),
   ('Meritwala', 'https://meritwala.pages.dev', 'MDCAT merit calculator'),
   ('GradeHisab', 'https://gradehisab.pages.dev', 'GPA & CGPA calculator'),
   ('Typing Test Hub', 'https://typingtesthub.pages.dev', 'Typing speed test & courses'),
   ('FundsProof', 'https://fundsproof.pages.dev', 'Proof-of-funds calculator for visas')]),
 ('Travel & Visas',
  [('ETA Atlas', 'https://eta-atlas.pages.dev', 'ETA, ESTA & ETIAS checker'),
   ('Arrival Atlas', 'https://arrival-atlas.pages.dev', 'Digital arrival forms guide'),
   ('Travel Rules Wire', 'https://travel-rules-wire.pages.dev', 'Travel rules, dated changes'),
   ('Descent Atlas', 'https://citizenship-atlas.pages.dev', 'Citizenship by descent checker'),
   ('Work-Abroad Finder', 'https://work-abroad-finder.pages.dev', 'Work abroad by passport & age'),
   ('UAE Fines Hub', 'https://uae-fines-hub.pages.dev', 'UAE fines & overstay costs'),
   ('Gulf Settlement Wire', 'https://gulf-settlement-wire.pages.dev', 'Gulf gratuity & settlement rights'),
   ('PaperChain', 'https://paperchain.pages.dev', 'Apostille & attestation chain builder'),
   ('Family Rights Atlas', 'https://family-rights-atlas.pages.dev', 'Spouse & dependant rights abroad'),
   ('CertRoute', 'https://certroute.pages.dev', 'Vaccine certificate checker'),
   ('CanIPackIt', 'https://canipackit.pages.dev', 'Can I pack this food? Border checker')]),
 ('Creator Tools',
  [('CreatorFlow', 'https://creatorsflow-ai.pages.dev', 'Free tools for YouTubers'),
   ('SubtitleFlow', 'https://subtitleflow-ai.pages.dev', 'Subtitle tools & converters'),
   ('Creator Money Wire', 'https://creator-money-wire.pages.dev', 'YouTube pay & policy news'),
   ('YT Earnings', 'https://yt-earnings.pages.dev', 'YouTube money calculator'),
   ('PriceMyDeal', 'https://pricemydeal.pages.dev', 'Brand-deal price calculator'),
   ('CutMint', 'https://cutmint.pages.dev', 'Auto video editor in your browser'),
   ('SoundMint', 'https://soundmint-b7t.pages.dev', 'Beat maker & voice studio'),
   ('ToonMint', 'https://toonmint.pages.dev', 'Cartoon & animation maker'),
   ('PhotoMint', 'https://photomint.pages.dev', 'Photo editor & ID photos'),
   ('GuestMint', 'https://guestmint.pages.dev', 'Record podcast guests remotely'),
   ('ClipMint', 'https://clipmint-580.pages.dev', 'Shorts clipping & captions service')]),
 ('Money & Pakistan Tools',
  [('PakCalc', 'https://pakcalc.pages.dev', 'Pakistan income tax calculator'),
   ('BijliHisab', 'https://bijlihisab.pages.dev', 'Electricity bill calculator'),
   ('PhoneHisab', 'https://phonehisab.pages.dev', 'Mobile PTA tax calculator')]),
 ('Everyday Tools',
  [('Data File Workbench', 'https://datafileworkbench.pages.dev', 'Convert & clean data files'),
   ('PDF Tools Hub', 'https://pdftoolshub.pages.dev', 'PDF tools in your browser'),
   ('Image Tools Hub', 'https://imagetoolshub-38j.pages.dev', 'Image tools in your browser'),
   ('Text Tools Hub', 'https://texttoolshub.pages.dev', 'Word counter & text tools'),
   ('DraftMint', 'https://draftmint.pages.dev', 'Writing tools & word finder'),
   ('Datemint', 'https://datemint.pages.dev', 'Age & date calculators'),
   ('Qraftly', 'https://qraftly.pages.dev', 'QR code maker'),
   ('PehchanPhoto', 'https://pehchanphoto.pages.dev', 'ID photo maker')]),
 ('Fun & Entertainment',
  [('Playpocket', 'https://playpocket.pages.dev', '200 free browser games'),
   ('Dreamland', 'https://dreamlandhd.pages.dev', 'Free legal movies & anime'),
   ('Dreamland Audio', 'https://dreamland-audio.pages.dev', 'Free audiobooks read aloud'),
   ('AniMint', 'https://animint.pages.dev', 'Anime charts, seasons & manga'),
   ('Anime Watch-Order Wire', 'https://anime-watch-order-wire.pages.dev', 'Anime watch orders & filler skips'),
   ('Whirlpop', 'https://whirlpop.pages.dev', 'Spin wheel & name picker'),
   ('PartyMint', 'https://partymint.pages.dev', 'Multiplayer party games on phones')]),
 ('Hub', [('WebMint', 'https://webmintpk.pages.dev', 'All our sites in one hub')])]


def directory():
    groups = ""
    for gname, entries in DIRECTORY:
        links = "".join(
            f'<li><a href="{u}"><strong>{esc(n)}</strong> — {esc(l)}</a></li>'
            for n, u, l in entries)
        groups += f'<div class="fleet-group"><h3>{esc(gname)}</h3><ul>{links}</ul></div>'
    return ('<section class="fleet-dir" id="all-our-websites">\n'
            '  <h2>All our websites</h2>\n'
            '  <p class="small">Every free tool and guide in the WebMint fleet — one family, no sign-ups.</p>\n'
            f'  <div class="fleet-grid">{groups}</div>\n'
            '</section>\n')


DISCLAIMER = ("Os significados publicados seguem a etimologia consagrada nos dicionários de nomes "
              "(como o Behind the Name e o Dicionário de Nomes Próprios). Quando a origem de um nome "
              "é debatida entre os estudiosos, a página diz isso — nenhum significado é inventado.")


def foot(with_directory=False):
    return f"""<div class="ad-slot" data-slot="page-bottom"></div>
</main>
{sisters()}
{ directory() if with_directory else ''}
<footer class="site-foot">
  <div class="foot-in">
  <p><strong>{BRAND}</strong> — o significado, a origem e as variantes de {len(NAMES)} nomes. Verificado em {CHECKED}.</p>
  <p class="small">{DISCLAIMER}</p>
  <p class="small"><a href="/sobre/">Sobre</a> · <a href="/privacidade/">Privacidade</a> · <a href="/#all-our-websites">Todos os nossos sites</a></p>
  </div>
</footer>
<script src="/assets/js/ads.js" defer></script>
</body>
</html>
"""


def breadcrumb_ld(items):
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p}
                                for i, (n, p) in enumerate(items)]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


# 16 Dec 2026 ads audit: the 728x90 leader sits BELOW the hero, never
# above it (fleet pattern). head() no longer emits it; page() inserts
# it after the hero section, or at the top of the body on hero-less
# pages. The loader viewport-gates it on phones.
LEADER_SLOT = '<div class="ad-slot leader-slot" data-slot="page-top"></div>\n'


def _leader_below_hero(body):
    i = body.find('class="hero')
    if i == -1:
        i = body.find("hero-band")
    if i == -1:
        return LEADER_SLOT + body
    start = body.rfind("<section", 0, i)
    if start == -1:
        return LEADER_SLOT + body
    depth = 0
    for m in re.finditer(r"</?section\b[^>]*>", body[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            end = start + m.end()
            return body[:end] + "\n" + LEADER_SLOT + body[end:]
    return LEADER_SLOT + body


def page(title, desc, path, body, ld_extra="", scripts=""):
    body = _leader_below_hero(body)
    html = head(title, desc, path, ld_extra) + body + foot(with_directory=(path == "/"))
    if scripts:
        html = html.replace("</body>", scripts + "\n</body>")
    return html


def name_card(e):
    g = "Masculino" if e["gender"] == "M" else "Feminino"
    return (f'<a class="card" href="/nomes/{e["slug"]}/">'
            f'<span><span class="tag">{esc(e["origin"])}</span><span class="tag plain">{g}</span></span>'
            f'<span class="card-title">{esc(e["name"])}</span>'
            f'<span class="card-ex">{esc(e["meaning"][:130])}…</span>'
            f'<span class="card-go">Ver significado →</span></a>')


def similar_names(e, limit=8):
    same_origin = [x for x in NAMES if x["slug"] != e["slug"] and x["origin"] == e["origin"] and x["gender"] == e["gender"]]
    same_letter = [x for x in NAMES if x["slug"] != e["slug"] and x["slug"][0] == e["slug"][0]
                   and x["gender"] == e["gender"] and x not in same_origin]
    var_slugs = {v["slug"] for v in e["variant_links"]}
    pool = [x for x in same_origin if x["slug"] not in var_slugs][:4] + \
           [x for x in same_letter if x["slug"] not in var_slugs][:4]
    return pool[:limit]


# ------------------------------------------------------------ combina com…
# Grafo de variantes nos DOIS sentidos, montado SOMENTE a partir do campo
# de variantes da base (variant_links): se A lista B ou B lista A, são
# variantes entre si. Isso é dado registrado — nunca inferência por som,
# grafia parecida ou "combinação" inventada.
_VAR_EDGES = {}
for _e in NAMES:
    _VAR_EDGES.setdefault(_e["slug"], set())
    for _v in _e["variant_links"]:
        _VAR_EDGES[_e["slug"]].add(_v["slug"])
        _VAR_EDGES.setdefault(_v["slug"], set()).add(_e["slug"])


def combina_com(e, max_var=8, max_estilo=6):
    """(variantes, mesmo-estilo) de um nome — só dados da base.
    variantes: ligadas pelo campo de variantes, nos dois sentidos.
    estilo: mesma origem E mesmo gênero (sugestão de estilo, rotulada
    como estilo na página — nunca apresentada como variante)."""
    ligados = _VAR_EDGES.get(e["slug"], set())
    var = sorted((BY_SLUG[s] for s in ligados), key=lambda x: norm(x["name"]))
    estilo = [x for x in NAMES if x["slug"] != e["slug"]
              and x["origin"] == e["origin"] and x["gender"] == e["gender"]
              and x["slug"] not in ligados]
    return var[:max_var], estilo[:max_estilo]

PAGES = {}


def search_box(placeholder="Ex.: Helena, Ravi, Maria Clara…"):
    return f"""<form class="searchbox" action="/nomes/" method="get" role="search">
  <label for="q">Busque um nome</label>
  <div class="searchrow">
    <input id="q" name="q" type="search" autocomplete="off" placeholder="{placeholder}">
    <button type="submit">Buscar</button>
  </div>
  <div id="search-results" class="search-results" aria-live="polite"></div>
</form>"""


def rank_rows(rank):
    rows = ""
    for i, (n, c) in enumerate(rank, 1):
        e = BY_SLUG.get(slugify(n))
        link = f'<a href="/nomes/{e["slug"]}/">{esc(n)}</a>' if e else esc(n)
        sig = f' — {esc(e["meaning"][:80])}…' if e else ""
        rows += f'<li><strong>{i}º {link}</strong> <span class="small">({c:,} registros em 2025)</span>{sig}</li>'.replace(",", ".")
    return f'<ol class="rank">{rows}</ol>'


# ------------------------------------------------------------------ home
top_f = [BY_SLUG[slugify(n)] for n, _ in RANK_F[:8] if slugify(n) in BY_SLUG]
top_m = [BY_SLUG[slugify(n)] for n, _ in RANK_M[:8] if slugify(n) in BY_SLUG]
biblicos = [e for e in NAMES if "biblico" in e["tags"]]
curtos = [e for e in NAMES if len(e["name"].replace(" ", "")) <= 5]
compostos = [e for e in NAMES if " " in e["name"]]

FAQ_ITEMS = [
    ("Qual é o nome mais registrado no Brasil?",
     "Helena. Segundo o levantamento da Arpen-Brasil com dados do Portal da Transparência do Registro Civil, 28.271 meninas foram registradas como Helena em 2025 — o nome lidera pelo segundo ano seguido. Entre os meninos, o mais registrado de 2025 foi Ravi (21.982), que ultrapassou Miguel."),
    ("De onde vêm os significados deste site?",
     "Da etimologia consagrada nos dicionários de nomes (Behind the Name, Dicionário de Nomes Próprios e referências clássicas de onomástica). Quando os estudiosos divergem sobre a origem de um nome, a página apresenta as leituras — nunca inventamos um significado."),
    ("Por que alguns nomes têm várias grafias (Luísa/Luiza, Mateus/Matheus)?",
     "Porque o português brasileiro registra as duas formas nos cartórios. Aqui, cada nome tem uma página canônica e as outras grafias aparecem como variantes dentro dela — assim você encontra o nome de qualquer jeito, sem páginas duplicadas."),
    ("O site tem nomes de quais origens?",
     f"A base reúne {len(NAMES)} nomes de {len(ORIGINS)} origens: hebraica/bíblica, grega, latina, germânica, portuguesa, tupi, árabe, italiana, espanhola, francesa, celta e outras — as raízes que formam os nomes dos brasileiros."),
]
FAQ_LD = ('<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_ITEMS]}, ensure_ascii=False) + '</script>')
FAQ_HTML = "<section class=\"band\">\n  <span class=\"eyebrow\">Tire sua dúvida</span>\n  <h2>Perguntas frequentes</h2>\n" + "".join(
    f"  <h3>{esc(q)}</h3>\n  <p>{esc(a)}</p>\n" for q, a in FAQ_ITEMS) + "</section>"

PAGES["index.html"] = page(
    "Significado dos Nomes — origem e variantes | Nomes do Brasil",
    f"Descubra o significado de {len(NAMES)} nomes: origem (hebraica, grega, latina, tupi…), variantes, nomes parecidos e os nomes mais registrados do Brasil em 2025, com dados dos cartórios (Arpen-Brasil).",
    "/", f"""
<section class="hero hero-deep">
  <span class="kicker">{len(NAMES)} nomes · {len(ORIGINS)} origens · dados de 2025</span>
  <h1>O significado de cada <span class="hl">nome</span>.</h1>
  <p class="lede">Digite um nome e descubra, em segundos, o que ele significa, de onde vem, suas variantes e nomes parecidos — com a etimologia de verdade, sem significados inventados.</p>
  <div class="proof">
    <span class="stat"><span class="num">{len(NAMES)}</span><span class="lab">nomes na base, com etimologia dos dicionários</span></span>
    <span class="stat"><span class="num">{len(ORIGINS)}</span><span class="lab">origens — hebraica, grega, latina, tupi, árabe e mais</span></span>
    <span class="stat"><span class="num">28.271</span><span class="lab">registros de Helena em 2025 — Arpen-Brasil / Portal da Transparência</span></span>
  </div>
  <div class="hero-panel">
  {search_box()}
  <p class="small">Busca rápida: <a href="/nomes/helena/">Helena</a> · <a href="/nomes/ravi/">Ravi</a> · <a href="/nomes/miguel/">Miguel</a> · <a href="/nomes/maite/">Maitê</a> · <a href="/nomes/maria-clara/">Maria Clara</a></p>
  </div>
</section>
<section id="nome-do-dia" class="dia-box after-hero">
  <span class="kicker">Nome do dia</span>
  <p class="lede">Um nome da base em destaque a cada dia — o mesmo para todos os visitantes, calculado pela data. Ative o JavaScript para ver o nome de hoje com a história completa.</p>
</section>
<section class="band">
  <span class="eyebrow">Ranking · Arpen-Brasil 2025</span>
  <h2>Nomes em alta em 2026</h2>
  <p>Os nomes mais registrados nos cartórios brasileiros em 2025 — a tendência que continua em 2026. Fonte: levantamento da Arpen-Brasil (Portal da Transparência do Registro Civil).</p>
  {rank_rows(RANK_GERAL)}
  <p><a href="/listas/nomes-em-alta/">Ranking completo: femininos e masculinos →</a></p>
</section>
<div class="ad-slot" data-slot="home-after-trending"></div>
<section class="plain">
  <span class="eyebrow">Grátis · sem cadastro</span>
  <h2>Monte a sua lista de nomes favoritos</h2>
  <p>Salve os nomes de que você gostou em <strong>Meus favoritos</strong>, compare significado, origem e popularidade lado a lado e monte uma lista curta com filtros de gênero, letra e origem — pronta para imprimir e levar para a conversa em família. Tudo grátis, sem cadastro.</p>
  <p><a class="btn" href="/favoritos/">Abrir Meus favoritos e o montador de lista</a></p>
  <p class="small">Limitação honesta: a popularidade exibida é somente a do ranking de registros de 2025 da Arpen-Brasil. Nomes fora desse ranking não têm contagem de registros neste site — preferimos mostrar “sem contagem” a inventar um número.</p>
</section>
<section class="band">
  <span class="eyebrow">Femininos</span>
  <h2>Femininos mais registrados em 2025</h2>
  <div class="cards">
    {''.join(name_card(e) for e in top_f)}
  </div>
</section>
<section class="plain">
  <span class="eyebrow">Masculinos</span>
  <h2>Masculinos mais registrados em 2025</h2>
  <div class="cards">
    {''.join(name_card(e) for e in top_m)}
  </div>
</section>
<section class="band">
  <span class="eyebrow">Listas</span>
  <h2>Listas para escolher o nome</h2>
  <div class="cards">
    <a class="card" href="/listas/nomes-biblicos/"><span class="card-title">Nomes bíblicos</span><span class="card-ex">{len(biblicos)} nomes da Bíblia, de Aarão a Zaqueu, com o significado e a história de cada um.</span><span class="card-go">Ver a lista →</span></a>
    <a class="card" href="/listas/nomes-curtos/"><span class="card-title">Nomes curtos</span><span class="card-ex">{len(curtos)} nomes de até 5 letras — curtos, fortes e fáceis de escrever: Liz, Theo, Ravi, Eva…</span><span class="card-go">Ver a lista →</span></a>
    <a class="card" href="/listas/nomes-compostos/"><span class="card-title">Nomes compostos</span><span class="card-ex">{len(compostos)} combinações clássicas brasileiras: Maria Clara, João Pedro, Ana Júlia, Pedro Henrique…</span><span class="card-go">Ver a lista →</span></a>
    <a class="card" href="/origens/"><span class="card-title">Nomes por origem</span><span class="card-ex">Hebraicos, gregos, latinos, germânicos, tupis, árabes e mais — navegue pelas raízes dos nomes.</span><span class="card-go">Ver as origens →</span></a>
  </div>
</section>
<section class="plain">
  <span class="eyebrow">De A a Z</span>
  <h2>Navegue de A a Z</h2>
  <p class="az">{' · '.join(f'<a href="/letra/{l.lower()}/">{l}</a>' for l in LETTERS)}</p>
</section>
{FAQ_HTML}
<section class="closing">
  <span class="eyebrow">Nomes do Brasil</span>
  <h2>O significado de cada nome.</h2>
  <p class="lede">Busque um nome e veja significado, origem, variantes e nomes que combinam — grátis, sem cadastro, direto no celular.</p>
  <p><a class="btn light" href="/nomes/">Buscar entre os {len(NAMES)} nomes</a></p>
  <p class="small">Os significados seguem a etimologia consagrada nos dicionários de nomes; quando a origem é debatida, a página diz isso — nenhum significado é inventado.</p>
</section>
""", FAQ_LD, scripts='<script src="/assets/js/search-index.js" defer></script><script src="/assets/js/app.js" defer></script><script src="/assets/js/recursos.js" defer></script>')

# ------------------------------------------------------------------ página do nome
for e in NAMES:
    g_word = "masculino" if e["gender"] == "M" else "feminino"
    g_art = "um nome masculino" if e["gender"] == "M" else "um nome feminino"
    letter = e["slug"][0].upper()
    variants_html = ""
    if e["variants"]:
        chips = []
        for v in e["variants"]:
            vs = slugify(v)
            if vs in BY_SLUG and vs != e["slug"]:
                chips.append(f'<a class="tag" href="/nomes/{vs}/">{esc(v)}</a>')
            else:
                chips.append(f'<span class="tag plain">{esc(v)}</span>')
        variants_html = f'<h2>Variantes e grafias</h2><p>{" ".join(chips)}</p>'
    famous_html = f'<h2>Quem tem esse nome</h2><p>{esc(e["famous"])}</p>' if e["famous"] else ""
    comb_var, comb_estilo = combina_com(e)
    comb_parts = ""
    if comb_var:
        comb_parts += ('<h3>Variantes da mesma família</h3>'
                       '<p class="small">Nomes que a nossa base registra como variantes uns dos outros — grafias e formas do mesmo nome, ligadas pelo campo de variantes dos dados (não é palpite).</p>'
                       '<div class="cards">' + "".join(name_card(x) for x in comb_var) + "</div>")
    if comb_estilo:
        comb_parts += (f'<h3>Mesmo estilo — origem {esc(origem_f(e["origin"]))}</h3>'
                       f'<p class="small">Estes não são variantes de {esc(e["name"])}: são outros nomes da mesma origem e do mesmo gênero — sugestões de estilo, para quem gostou da raiz de {esc(e["name"])}.</p>'
                       '<div class="cards">' + "".join(name_card(x) for x in comb_estilo) + "</div>")
    sims_html = ""
    if comb_parts:
        sims_html = f'<section>\n  <h2>Combina com {esc(e["name"])}</h2>\n  {comb_parts}</section>'
    biblico_note = '<p><span class="tag">Nome bíblico</span></p>' if "biblico" in e["tags"] else ""
    faq = [
        (f"Qual é o significado do nome {e['name']}?",
         f"{e['name']} significa {e['meaning']}. É {g_art} de origem {origem_f(e['origin'])}."),
        (f"Qual é a origem do nome {e['name']}?",
         f"{e['name']} tem origem {origem_f(e['origin'])}. " + (e["meaning"][0].upper() + e["meaning"][1:] if e["meaning"] else "")),
        (f"{e['name']} é nome de menino ou de menina?",
         f"{e['name']} é {g_art} no Brasil."),
    ]
    faq_ld = ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}, ensure_ascii=False) + '</script>')
    article_ld = ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": f"Significado do nome {e['name']}",
        "description": e["meaning"],
        "mainEntityOfPage": BASE + f"/nomes/{e['slug']}/"}, ensure_ascii=False) + '</script>')
    crumb = breadcrumb_ld([(BRAND, "/"), ("Nomes", "/nomes/"),
                           (f"Nomes com {letter}", f"/letra/{letter.lower()}/"),
                           (e["name"], f"/nomes/{e['slug']}/")])
    body = f"""
<nav class="crumbs"><a href="/">Início</a> › <a href="/nomes/">Nomes</a> › <a href="/letra/{letter.lower()}/">Nomes com {letter}</a> › <strong>{esc(e['name'])}</strong></nav>
<section class="hero">
  <span class="kicker">Significado do nome</span>
  <h1>{esc(e['name'])}</h1>
  {biblico_note}
  <p class="lede">{esc(e['meaning'])}</p>
  <p style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"><button class="fav-btn" type="button" data-fav="{e['slug']}">Salvar em Meus favoritos</button> <a class="small" href="/favoritos/">Ver Meus favoritos e comparar →</a></p>
</section>
<div class="fact-grid">
  <div class="fact"><div class="f-label">Significado</div><div class="f-value">{esc(e['meaning'].split('—')[0].split(';')[0][:90])}</div></div>
  <div class="fact"><div class="f-label">Origem</div><div class="f-value"><a href="/origem/{slugify(e['origin'])}/">{esc(e['origin'])}</a></div></div>
  <div class="fact"><div class="f-label">Gênero</div><div class="f-value">{g_word.capitalize()}</div></div>
  <div class="fact"><div class="f-label">Letras</div><div class="f-value">{len(e['name'].replace(' ', ''))} letras · começa com {letter}</div></div>
</div>
<section>
  <h2>O significado de {esc(e['name'])}</h2>
  <p>{esc(e['name'])} é {g_art} de origem {esc(origem_f(e['origin']))} que significa {esc(e['meaning'])}. É um dos {len(NAMES)} nomes da nossa base, com a etimologia dos dicionários de nomes — sem significados inventados.</p>
  {variants_html}
  {famous_html}
</section>
<div class="ad-slot" data-slot="name-mid"></div>
<section>
  <h2>Perguntas sobre {esc(e['name'])}</h2>
  {''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq)}
</section>
{sims_html}
"""
    PAGES[f"nomes/{e['slug']}/index.html"] = page(
        f"Significado do nome {e['name']} | Nomes do Brasil",
        f"{e['name']}: {e['meaning']}. Origem {origem_f(e['origin'])}, nome {g_word}. Veja variantes, grafias e nomes que combinam com {e['name']}.",
        f"/nomes/{e['slug']}/", body, faq_ld + article_ld + crumb,
        scripts='<script src="/assets/js/favoritos.js" defer></script>')

# ------------------------------------------------------------------ buscar / navegar
PAGES["nomes/index.html"] = page(
    "Buscar nomes de A a Z | Nomes do Brasil",
    f"Busque entre {len(NAMES)} nomes por nome, gênero, origem ou letra inicial. Resultados instantâneos, com significado e origem de cada nome.",
    "/nomes/", f"""
<section class="hero">
  <span class="kicker">Base completa · {len(NAMES)} nomes</span>
  <h1>Buscar <span class="hl">nomes</span></h1>
  <p class="lede">Pesquise pelo nome ou filtre por gênero, origem e letra inicial. A busca ignora acentos: “Joao” encontra “João”.</p>
  {search_box()}
  <div class="filters">
    <label>Gênero
      <select id="f-genero"><option value="">Todos</option><option value="F">Feminino</option><option value="M">Masculino</option></select></label>
    <label>Origem
      <select id="f-origem"><option value="">Todas</option>{''.join(f'<option value="{esc(o)}">{esc(o)}</option>' for o in ORIGINS)}</select></label>
    <label>Letra
      <select id="f-letra"><option value="">Todas</option>{''.join(f'<option value="{l}">{l}</option>' for l in LETTERS)}</select></label>
  </div>
  <p id="filter-count" class="small"></p>
  <div id="filter-results" class="cards"></div>
</section>
<section>
  <h2>Todos os nomes de A a Z</h2>
  <p class="az">{' · '.join(f'<a href="/letra/{l.lower()}/">{l}</a>' for l in LETTERS)}</p>
</section>
""", breadcrumb_ld([(BRAND, "/"), ("Buscar nomes", "/nomes/")]),
    scripts='<script src="/assets/js/search-index.js" defer></script><script src="/assets/js/app.js" defer></script>')

# ------------------------------------------------------------------ letras
for L in LETTERS:
    group = [e for e in NAMES if e["slug"][0].upper() == L]
    PAGES[f"letra/{L.lower()}/index.html"] = page(
        f"Nomes com a letra {L} | Nomes do Brasil",
        f"{len(group)} nomes que começam com a letra {L}, com significado, origem e variantes de cada um.",
        f"/letra/{L.lower()}/", f"""
<section class="hero">
  <span class="kicker">Letra {L} · {len(group)} nomes</span>
  <h1>Nomes com <span class="hl">{L}</span></h1>
  <p class="lede">Todos os nomes da base que começam com a letra {L} — toque em um nome para ver o significado completo.</p>
</section>
<div class="cards">{''.join(name_card(e) for e in group)}</div>
<section><h2>Outras letras</h2>
<p class="az">{' · '.join(f'<a href="/letra/{l.lower()}/">{l}</a>' for l in LETTERS)}</p></section>
""", breadcrumb_ld([(BRAND, "/"), (f"Nomes com {L}", f"/letra/{L.lower()}/")]))

# ------------------------------------------------------------------ origens
origem_groups = {o: [e for e in NAMES if e["origin"] == o] for o in ORIGINS}
PAGES["origens/index.html"] = page(
    "Nomes por origem | Nomes do Brasil",
    "Navegue pelos nomes conforme a origem: hebraica, grega, latina, germânica, portuguesa, tupi, árabe, italiana, espanhola, francesa e outras.",
    "/origens/", f"""
<section class="hero">
  <span class="kicker">{len(ORIGINS)} origens</span>
  <h1>Nomes por <span class="hl">origem</span></h1>
  <p class="lede">Os nomes dos brasileiros nascem de muitas línguas. Escolha uma origem e explore os nomes que vêm dela.</p>
</section>
<div class="cards">
{''.join(f'<a class="card" href="/origem/{slugify(o)}/"><span class="card-title">Nomes de origem {esc(origem_f(o))}</span><span class="card-ex">{len(g)} {'nome' if len(g)==1 else 'nomes'} na base — ex.: {", ".join(esc(x["name"]) for x in g[:4])}.</span><span class="card-go">Explorar →</span></a>' for o, g in sorted(origem_groups.items(), key=lambda kv: -len(kv[1])))}
</div>
""", breadcrumb_ld([(BRAND, "/"), ("Origens", "/origens/")]))
for o, g in origem_groups.items():
    PAGES[f"origem/{slugify(o)}/index.html"] = page(
        f"Nomes de origem {origem_f(o)} | Nomes do Brasil",
        f"{len(g)} {'nome' if len(g) == 1 else 'nomes'} de origem {origem_f(o)} com significado, gênero e variantes: {', '.join(x['name'] for x in g[:5])} e mais.",
        f"/origem/{slugify(o)}/", f"""
<section class="hero">
  <span class="kicker">Origem {esc(o)} · {len(g)} {'nome' if len(g)==1 else 'nomes'}</span>
  <h1>Nomes de origem <span class="hl">{esc(origem_f(o))}</span></h1>
  <p class="lede">Todos os nomes da base com origem {esc(origem_f(o))} — toque em um nome para ver o significado completo, as variantes e os nomes parecidos.</p>
</section>
<div class="cards">{''.join(name_card(e) for e in g)}</div>
""", breadcrumb_ld([(BRAND, "/"), ("Origens", "/origens/"), (f"Origem {o}", f"/origem/{slugify(o)}/")]))

# ------------------------------------------------------------------ listas
def list_page(slug, title, desc, kicker, lede, group, extra=""):
    items_ld = ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "ItemList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1,
                             "url": BASE + f"/nomes/{e['slug']}/", "name": e["name"]}
                            for i, e in enumerate(group)]}, ensure_ascii=False) + '</script>')
    if len(group) > 12:
        half = len(group) // 2
        cards_html = ('<div class="cards">' + ''.join(name_card(e) for e in group[:half]) + '</div>'
                      '<div class="ad-slot" data-slot="list-mid"></div>'
                      '<div class="cards">' + ''.join(name_card(e) for e in group[half:]) + '</div>')
    else:
        cards_html = '<div class="cards">' + ''.join(name_card(e) for e in group) + '</div>'
    return page(title, desc, f"/listas/{slug}/", f"""
<section class="hero">
  <span class="kicker">{kicker}</span>
  <h1>{esc(title.split(' — ')[0].split(' | ')[0])}</h1>
  <p class="lede">{lede}</p>
</section>
{extra}
{cards_html}
""", items_ld + breadcrumb_ld([(BRAND, "/"), (title.split(' — ')[0], f"/listas/{slug}/")]))

PAGES["listas/nomes-biblicos/index.html"] = list_page(
    "nomes-biblicos",
    "Nomes bíblicos e significados | Nomes do Brasil",
    f"{len(biblicos)} nomes bíblicos com significado, origem hebraica/grega e a história de cada personagem.",
    f"{len(biblicos)} nomes da Bíblia",
    "Nomes que aparecem na Bíblia — patriarcas, profetas, reis, apóstolos e as mulheres da narrativa bíblica — cada um com o significado no hebraico ou no grego e a sua história.",
    biblicos)
PAGES["listas/nomes-curtos/index.html"] = list_page(
    "nomes-curtos",
    "Nomes curtos até 5 letras | Nomes do Brasil",
    f"{len(curtos)} nomes curtos (até 5 letras) com significado e origem: fortes, modernos e fáceis de escrever.",
    f"{len(curtos)} nomes de até 5 letras",
    "Nomes curtos estão no topo das listas dos cartórios: são fáceis de falar, de escrever e combinam com sobrenomes longos. Aqui estão todos os da nossa base, com o significado de cada um.",
    curtos)
PAGES["listas/nomes-compostos/index.html"] = list_page(
    "nomes-compostos",
    "Nomes compostos do Brasil | Nomes do Brasil",
    f"{len(compostos)} nomes compostos brasileiros: Maria Clara, João Pedro, Ana Júlia, Pedro Henrique e mais, com o significado de cada parte.",
    f"{len(compostos)} nomes compostos",
    "O nome composto é uma tradição brasileira: junta dois nomes e dois significados. Veja o que cada combinação quer dizer, parte por parte.",
    compostos)

femininos = [e for e in NAMES if e["gender"] == "F"]
masculinos = [e for e in NAMES if e["gender"] == "M"]
PAGES["listas/nomes-femininos/index.html"] = list_page(
    "nomes-femininos",
    "Nomes femininos de A a Z | Nomes do Brasil",
    f"Todos os {len(femininos)} nomes femininos da base, com significado, origem e variantes.",
    f"{len(femininos)} nomes femininos",
    "Todos os nomes femininos da base, em ordem alfabética — dos clássicos bíblicos aos que lideram os registros de 2025.",
    femininos)
PAGES["listas/nomes-masculinos/index.html"] = list_page(
    "nomes-masculinos",
    "Nomes masculinos de A a Z | Nomes do Brasil",
    f"Todos os {len(masculinos)} nomes masculinos da base, com significado, origem e variantes.",
    f"{len(masculinos)} nomes masculinos",
    "Todos os nomes masculinos da base, em ordem alfabética — dos patriarcas bíblicos aos nomes curtos que dominam os cartórios hoje.",
    masculinos)

emalta_extra = f"""
<section>
  <h2>Ranking geral de 2025</h2>
  {rank_rows(RANK_GERAL)}
  <h2>Femininos mais registrados em 2025</h2>
  {rank_rows(RANK_F)}
  <h2>Masculinos mais registrados em 2025</h2>
  {rank_rows(RANK_M)}
  <div class="note-box">
    <h3 style="margin-top:0">De onde vêm estes números</h3>
    <p>Levantamento anual da <strong>Arpen-Brasil</strong> (Associação Nacional dos Registradores de Pessoas Naturais), feito com os dados do <strong>Portal da Transparência do Registro Civil</strong> — ou seja, as certidões de nascimento emitidas pelos cartórios de todo o país em 2025. Helena lidera o ranking geral pelo segundo ano consecutivo; Ravi assumiu a liderança masculina, ultrapassando Miguel. Página verificada em {CHECKED}.</p>
  </div>
</section>
"""
emalta_group = []
for n, _ in RANK_GERAL + RANK_F + RANK_M:
    e = BY_SLUG.get(slugify(n))
    if e and e not in emalta_group:
        emalta_group.append(e)
PAGES["listas/nomes-em-alta/index.html"] = list_page(
    "nomes-em-alta",
    "Nomes em alta 2026 (dados de 2025) | Nomes do Brasil",
    "Os nomes mais registrados nos cartórios brasileiros em 2025, segundo a Arpen-Brasil: Helena, Ravi, Miguel, Maitê, Cecília… Veja o ranking completo e o significado de cada nome.",
    "Dados oficiais dos cartórios · Arpen-Brasil 2025",
    "Estes são os nomes que o Brasil mais escolheu em 2025 — e que seguem em alta em 2026. Toque em qualquer nome para ver o significado, a origem e as variantes.",
    emalta_group, extra=emalta_extra)

# ------------------------------------------------------------------ favoritos / lista curta
PAGES["favoritos/index.html"] = page(
    "Meus favoritos e lista curta | Nomes do Brasil",
    "Salve nomes favoritos neste aparelho, compare significado, origem e registros de 2025 lado a lado e monte uma lista curta imprimível com filtros de gênero, letra e origem. Grátis, sem cadastro.",
    "/favoritos/", f"""
<section class="hero">
  <span class="kicker">Grátis · sem cadastro · salvo só neste aparelho</span>
  <h1>Meus <span class="hl">favoritos</span></h1>
  <p class="lede">Os nomes que você salvar nas páginas de cada nome ficam guardados aqui, neste navegador, para comparar lado a lado e decidir com calma.</p>
  <div class="note-box">
    <p style="margin:0"><strong>Só neste aparelho:</strong> os favoritos ficam salvos apenas no armazenamento local deste navegador (neste celular ou computador). Nada é enviado para nós, não há conta nem sincronização — se trocar de aparelho ou limpar os dados do navegador, a lista não acompanha. Limitação honesta: a coluna de popularidade mostra somente os registros de 2025 da Arpen-Brasil dos nomes que estão no ranking; os demais aparecem como “sem contagem no ranking de 2025”.</p>
  </div>
</section>
<section data-print-section="favoritos">
  <h2>Seus nomes salvos</h2>
  <p id="fav-empty">Você ainda não salvou nenhum nome. Abra a página de um nome — por exemplo <a href="/nomes/helena/">Helena</a> ou <a href="/nomes/ravi/">Ravi</a> — e toque em “Salvar em Meus favoritos”. Também dá para salvar direto pelo montador de lista curta, logo abaixo.</p>
  <div id="fav-cards" class="cards"></div>
  <h3>Comparar lado a lado</h3>
  <div id="fav-compare"><p class="small">Salve pelo menos um nome para ver a comparação de significado, origem, gênero e registros de 2025.</p></div>
  <p><button class="btn" type="button" id="fav-print">Imprimir meus favoritos</button></p>
</section>
<section>
  <h2>Combina com os seus favoritos</h2>
  <p>Salvou um nome e quer um irmão ou irmã que combine? Abaixo, sugestões tiradas <strong>somente dos dados da base</strong>: variantes registradas do mesmo nome e nomes do mesmo estilo (mesma origem e gênero) — cada sugestão diz de qual favorito ela veio e por quê.</p>
  <div id="fav-combina"></div>
</section>
<section data-print-section="lista">
  <h2>Monte sua lista curta em menos de 30 segundos</h2>
  <p>Escolha os filtros e gere uma lista curta de nomes da nossa base de {len(NAMES)} nomes — depois salve os preferidos ou imprima a lista para conversar em família.</p>
  <div class="filters">
    <label>Gênero
      <select id="b-genero"><option value="">Todos</option><option value="F">Feminino</option><option value="M">Masculino</option></select></label>
    <label>Letra inicial
      <select id="b-letra"><option value="">Todas</option></select></label>
    <label>Origem
      <select id="b-origem"><option value="">Todas</option></select></label>
  </div>
  <p><button class="btn" type="button" id="b-gerar">Gerar lista curta</button> <button class="btn dark" type="button" id="b-print">Imprimir a lista</button></p>
  <p id="b-count" class="small"></p>
  <div id="b-results"></div>
</section>
""", breadcrumb_ld([(BRAND, "/"), ("Meus favoritos", "/favoritos/")]),
    scripts='<script src="/assets/js/search-index.js" defer></script><script src="/assets/js/favoritos.js" defer></script><script src="/assets/js/recursos.js" defer></script>')

# ------------------------------------------------------------------ sobre / privacidade / 404
PAGES["sobre/index.html"] = page(
    "Sobre o Nomes do Brasil",
    "Como o Nomes do Brasil pesquisa e verifica o significado, a origem e as variantes de cada nome — e as fontes que usamos.",
    "/sobre/", f"""
<section class="hero">
  <span class="kicker">Sobre</span>
  <h1>Como fazemos o <span class="hl">Nomes do Brasil</span></h1>
  <p class="lede">Somos um site brasileiro de significados de nomes, feito para ser rápido no celular e honesto no conteúdo.</p>
</section>
<section>
  <h2>Nossas regras</h2>
  <ul class="notes">
    <li><strong>Etimologia de verdade.</strong> Cada significado segue os dicionários de nomes consagrados (Behind the Name, Dicionário de Nomes Próprios e a onomástica clássica). Se a origem é debatida, a página apresenta o debate.</li>
    <li><strong>Uma página por nome.</strong> Grafias alternativas (Luísa/Luiza, Mateus/Matheus) ficam como variantes dentro da página canônica — nada de páginas duplicadas para encher o site.</li>
    <li><strong>Famosos só verificáveis.</strong> Só citamos quem tem o nome quando é fato público e inconfundível (personagens bíblicos, figuras históricas).</li>
    <li><strong>Dados com fonte.</strong> O ranking de nomes em alta vem do levantamento da Arpen-Brasil sobre o Portal da Transparência do Registro Civil, citado na própria página.</li>
    <li><strong>Rápido e leve.</strong> Sem cadastro, sem aplicativo, sem enrolação: buscou, achou.</li>
  </ul>
  <p>Hoje a base reúne <strong>{len(NAMES)} nomes</strong> de {len(ORIGINS)} origens — e cresce nome a nome, com verificação. Verificado em {CHECKED}.</p>
</section>
""", breadcrumb_ld([(BRAND, "/"), ("Sobre", "/sobre/")]))

PAGES["privacidade/index.html"] = page(
    "Privacidade — Nomes do Brasil",
    "Política de privacidade do Nomes do Brasil: o que coletamos (quase nada), buscas e anúncios.",
    "/privacidade/", f"""
<section class="hero">
  <span class="kicker">Privacidade</span>
  <h1>Política de <span class="hl">privacidade</span></h1>
</section>
<section>
  <h2>O básico</h2>
  <ul class="notes">
    <li>O Nomes do Brasil <strong>não tem cadastro</strong> e não pede nome, e-mail ou telefone.</li>
    <li>A busca de nomes roda <strong>no seu próprio navegador</strong>: o que você digita não é enviado para nós.</li>
    <li>Os <strong>Meus favoritos</strong> ficam salvos somente no armazenamento local do seu navegador, neste aparelho. Não recebemos, não vemos e não sincronizamos a sua lista — ao limpar os dados do navegador, ela é apagada.</li>
    <li>Hoje o site <strong>não usa ferramenta de estatísticas</strong> nem cookies de medição. Se um dia usarmos, esta página será atualizada antes.</li>
    <li>Quando os anúncios forem ativados, eles serão servidos pela rede de anúncios (Adsterra), que pode usar cookies próprios conforme a política dela. Os espaços de anúncio do site ficam vazios até lá.</li>
    <li>Links para outros sites (a nossa rede de sites gratuitos) levam a páginas com políticas próprias.</li>
  </ul>
  <p class="small">Página verificada em {CHECKED}.</p>
</section>
""", breadcrumb_ld([(BRAND, "/"), ("Privacidade", "/privacidade/")]))

PAGES["404.html"] = head(
    "Página não encontrada — Nomes do Brasil",
    "Essa página não existe. Busque um nome para ver o significado.",
    "/404.html", noindex=True) + f"""
<section class="hero">
  <span class="kicker">Erro 404</span>
  <h1>Esse nome não está <span class="hl">aqui</span></h1>
  <p class="lede">A página que você procura não existe — mas o nome, provavelmente, sim. Tente a busca:</p>
  {search_box()}
  <p><a class="btn" href="/nomes/">Ver todos os {len(NAMES)} nomes</a></p>
</section>
""" + foot() + '<script src="/assets/js/search-index.js" defer></script><script src="/assets/js/app.js" defer></script>'


# ------------------------------------------------------------------ saída
def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    for path, html in PAGES.items():
        write(path, html)
    # índice de busca (JS)
    idx = [{"n": e["name"], "s": e["slug"], "g": e["gender"], "o": e["origin"],
            "m": e["meaning"], "v": [norm(v) for v in e["variants"]],
            **({"r": RANK_COUNTS[e["slug"]]} if e["slug"] in RANK_COUNTS else {})} for e in NAMES]
    write("assets/js/search-index.js",
          "window.NOMES_INDEX = " + json.dumps(idx, ensure_ascii=False) + ";\n")
    # sitemap
    urls = ["/", "/nomes/", "/origens/", "/sobre/", "/privacidade/", "/favoritos/",
            "/listas/nomes-biblicos/", "/listas/nomes-curtos/", "/listas/nomes-compostos/",
            "/listas/nomes-em-alta/", "/listas/nomes-femininos/", "/listas/nomes-masculinos/"]
    urls += [f"/letra/{l.lower()}/" for l in LETTERS]
    urls += [f"/origem/{slugify(o)}/" for o in ORIGINS]
    urls += [f"/nomes/{e['slug']}/" for e in NAMES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{BASE}{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    write("site.webmanifest", json.dumps({
        "name": BRAND, "short_name": BRAND, "start_url": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": ACCENT,
        "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))
    print(f"OK: {len(PAGES)} páginas · {len(NAMES)} nomes · {len(ORIGINS)} origens · sitemap {len(urls)} URLs")


if __name__ == "__main__":
    main()
