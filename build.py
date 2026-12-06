#!/usr/bin/env python3
"""Gerador do site Tudo Transporte.

Lê os textos em conteudo/ e paginas/, e gera o site pronto na pasta site/.
Uso:  python3 build.py
Não precisa instalar nada além do Python 3.
"""
import json, re, shutil, html, datetime as dt
import imagens
from pathlib import Path
from email.utils import format_datetime

ROOT = Path(__file__).parent
OUT = ROOT / "site"
CFG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
BASE = CFG.get("base", "").rstrip("/")
URL = CFG["url"].rstrip("/")
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
esc = lambda s: html.escape(str(s), quote=True)


# ---------- Markdown simples ----------
def inline(t):
    t = esc(t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m.group(2)}"' + (' rel="noopener" target="_blank"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*", r"<em>\1</em>", t)
    return t


def md(text):
    out, blocks = [], re.split(r"\n\s*\n", text.strip())
    for b in blocks:
        lines = b.strip().split("\n")
        first = lines[0]
        mg = re.fullmatch(r"\[\[mapa:(\w+)\]\]", first.strip()) if len(lines) == 1 else None
        if mg:
            out.append(mapa_html(mg.group(1)))
            continue
        img = re.fullmatch(r"!\[([^\]]*)\]\(([^)\s]+)\)", first.strip()) if len(lines) == 1 else None
        if img:
            alt, src = img.group(1), img.group(2)
            out.append(f'<figure class="mapa"><a href="{esc(src)}" target="_blank" rel="noopener"><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy"></a><figcaption>{inline(alt)} · toque para ampliar</figcaption></figure>')
        elif first.startswith("### "):
            out.append(f"<h3>{inline(first[4:])}</h3>")
        elif first.startswith("## "):
            out.append(f"<h2>{inline(first[3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif all(re.match(r"\d+\. ", l) for l in lines):
            items = [inline(re.sub(r"^\d+\. ", "", l)) for l in lines]
            out.append("<ol>" + "".join("<li>" + i + "</li>" for i in items) + "</ol>")
        elif all(l.startswith(">") for l in lines):
            out.append("<blockquote><p>" + inline(" ".join(l.lstrip("> ") for l in lines)) + "</p></blockquote>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


MAPA_HEAD = '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">'
MAPA_JS = '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script><script src="/assets/mapa.js" defer></script>'


def mapa_html(slug):
    """Mapa geográfico interativo + lista completa de estações por linha (dados do OpenStreetMap)."""
    f = ROOT / f"dados/mapas/{slug}.geojson"
    if not f.exists():
        return '<p class="mapa-erro">Mapa em atualização.</p>'
    dados = json.loads(f.read_text(encoding="utf-8"))
    def chave(ft):
        r = ft["properties"].get("ref", "")
        n = re.match(r"\d+", r)
        return (0, int(n.group()), r) if n else (1, 0, r or ft["properties"].get("nome", ""))
    itens = []
    for ft in sorted(dados["features"], key=chave):
        p = ft["properties"]
        r = (p.get("ref") or "").strip()
        nome = p.get("nome") or r
        tit = esc((r + " · " if r and r not in nome else "") + nome)
        est = p.get("estacoes") or []
        op = f' <span class="op">({esc(p["operador"])})</span>' if p.get("operador") else ""
        itens.append(f'<li><strong>{tit}</strong>{op} — {len(est)} estações: {esc(" · ".join(s["nome"] for s in est))}</li>')
    gerado = esc(dados.get("gerado", ""))
    return (f'<div class="mapa-geo" data-cidade="{slug}" data-geo="/dados/mapas/{slug}.geojson" tabindex="0" aria-label="Mapa interativo das linhas sobre trilhos"></div>'
            f'<p class="mapa-nota">Traçados e estações nas posições reais, sobre o mapa da região. Use dois dedos ou os botões + e − para aproximar; toque numa estação para ver as linhas. Dados © colaboradores do OpenStreetMap (ODbL), atualizados em {gerado}.</p>'
            f'<details class="mapa-lista" open><summary>Todas as estações, linha por linha</summary><ul>{"".join(itens)}</ul></details>')


def read_md(path):
    raw = path.read_text(encoding="utf-8")
    meta, body = {}, raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for l in fm.strip().split("\n"):
            if ":" in l:
                k, v = l.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    meta["slug"] = path.stem
    meta["body"] = body.strip()
    return meta


def data_br(s):
    d = dt.date.fromisoformat(s[:10])
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


# ---------- Layout ----------
def page(title, desc, path, body, *, ticker="", extra_head="", extra_js="", jsonld=None, nav="", og_image=None, og_type="website"):
    canon = URL + path
    ads = ""
    if CFG.get("adsense_client"):
        ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(CFG["adsense_client"])}" crossorigin="anonymous"></script>'
    ga = ""
    if CFG.get("ga_id"):
        g = esc(CFG["ga_id"])
        ga = f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{g}");</script>'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    navs = [("Notícias", "/noticias/"), ("Rodoviárias", "/rodoviarias/"), ("Cargas", "/cargas/"), ("Tarifas e Diesel", "/tarifas-e-diesel/"), ("Opinião", "/opiniao/"),
            ("Simulador", "/simulador/"), ("Sobre", "/sobre.html")]
    nav_html = "".join(f'<a href="{h}"' + (' aria-current="page"' if nav == n else "") + f">{n}</a>" for n, h in navs)
    subs = [("Mapas", "/guias/mapas/"), ("História", "/guias/historia/"), ("Cultura", "/guias/cultura/"), ("Integrações", "/guias/integracoes/"), ("Como funciona", "/guias/como-funciona/")]
    sub_html = '<a class="lbl" href="/guias/"' + (' aria-current="page"' if nav == "Guias" else "") + '>Guias</a>' + "".join(f'<a href="{h}"' + (' aria-current="page"' if nav == n else "") + f">{n}</a>" for n, h in subs)
    full_title = title if title == CFG["nome"] else f"{title} | {CFG['nome']}"
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:site_name" content="{esc(CFG['nome'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="pt_BR">
<meta property="og:type" content="{og_type}">
<meta property="og:image" content="{URL + (og_image or "/assets/og-padrao.jpg")}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{URL + (og_image or "/assets/og-padrao.jpg")}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(CFG['nome'])}" href="/rss.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/assets/style.css">
{extra_head}{ads}{ga}{ld}
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="top"><div class="wrap">
<a class="brand" href="/" aria-label="{esc(CFG['nome'])} — página inicial"><canvas data-led-logo="{esc(CFG['nome'])}"></canvas></a>
<nav class="nav" aria-label="Principal">{nav_html}</nav>
</div><nav class="subnav" aria-label="Guias"><div>{sub_html}</div></nav></header>
<div class="ticker" role="marquee" aria-label="Últimas notícias"><div><canvas data-ticker="{esc(ticker)}"></canvas></div></div>
<main id="conteudo">
{body}
</main>
<footer class="foot band"><div class="wrap">
<div><p><strong>{esc(CFG['nome'])}</strong> — {esc(CFG['descricao'])}</p><p>© {dt.date.today().year} {esc(CFG['nome'])}. Notícias resumidas com link para a fonte original.</p></div>
<nav aria-label="Institucional"><a href="/sobre.html">Sobre</a><a href="/contato.html">Contato</a><a href="/privacidade.html">Privacidade</a><a href="/termos.html">Termos de uso</a><a href="/rss.xml">RSS</a></nav>
</div></footer>
<script src="/assets/led.js"></script>
<script src="/assets/share.js" defer></script>
{extra_js}
</body>
</html>"""
    if BASE:
        doc = re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', doc)
    return doc


def write(rel, content):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def card(p, kind="noticias"):
    loc = f" · {esc(p['cidade'])}" if p.get("cidade") else ""
    kick = SECAO_NAME.get(p.get("secao_k"), "Guia") if kind == "guias" else p.get("categoria", "Notícia")
    th = f'<a class="thumb" href="/{kind}/{p['slug']}.html" tabindex="-1" aria-hidden="true"><img src="{p['thumb']}" alt="" loading="lazy" width="1200" height="675"></a>' if p.get("thumb") else ""
    return f"""<article class="card{' has-thumb' if th else ''}">{th}<p class="kick">{esc(kick)}{loc}</p>
<h3><a href="/{kind}/{p['slug']}.html">{esc(p['titulo'])}</a></h3>
<p>{esc(p.get('resumo', ''))}</p><p class="meta"><time datetime="{p['data'][:10]}">{data_br(p['data'])}</time></p></article>"""


def hero_html(n):
    ph = n.get("photo")
    if not ph:
        return ""
    leg = esc(n.get("imagem_legenda", ""))
    cred = esc(n.get("imagem_credito", ""))
    lic = esc(n.get("imagem_licenca", ""))
    fonte = n.get("imagem_fonte", "")
    credito = f'Foto: {cred}' + (f' ({lic})' if lic else "")
    if fonte:
        credito = f'<a href="{esc(fonte)}" rel="noopener nofollow" target="_blank">{credito}</a>'
    return f'<figure class="hero"><img src="{ph[0]}" alt="{leg or esc(n["titulo"])}" width="{ph[1]}" height="{ph[2]}" fetchpriority="high"><figcaption>{leg + " · " if leg else ""}{credito}</figcaption></figure>'


SHARE_ICONS = {
    "wa": '<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3Zm4.9 12.7c-.2.6-1.2 1.1-1.7 1.2-.4 0-.9.2-3-.6-2.5-1-4.1-3.6-4.2-3.8-.1-.2-1-1.3-1-2.5s.6-1.8.9-2c.2-.3.5-.3.6-.3h.5c.1 0 .4 0 .6.4l.8 1.9c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.6 2 1.1 1 2 1.3 2.3 1.4.3.1.5.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.8.9c.3.1.4.2.5.3 0 .1 0 .6-.2 1.2Z"/>',
    "fb": '<path d="M14 8h2.5V4.6H14c-2.4 0-4 1.7-4 4.1V11H7.5v3.4H10V21h3.4v-6.6h2.7l.5-3.4h-3.2V9c0-.6.3-1 .6-1Z"/>',
    "x": '<path d="M4 4h4.6l3.8 5.3L17 4h3l-6.2 7 6.7 9h-4.6l-4.1-5.6L6.7 20h-3l6.6-7.5L4 4Z"/>',
    "tg": '<path d="M20.7 4.3 3.4 11c-1.2.5-1.2 1.2-.2 1.5l4.4 1.4 1.7 5.2c.2.6.1.8.7.8.4 0 .6-.2.9-.4l2.1-2 4.4 3.2c.8.5 1.4.2 1.6-.8l2.9-13.6c.3-1.2-.4-1.7-1.3-1.3ZM8.6 13.6l9.6-6.1c.5-.3.9-.1.5.2l-8 7.3-.3 3.4-1.8-4.8Z"/>',
    "in": '<path d="M5 9h3v11H5V9Zm1.5-5a1.7 1.7 0 1 1 0 3.5 1.7 1.7 0 0 1 0-3.5ZM10 9h2.9v1.5c.4-.8 1.4-1.7 3-1.7 3.1 0 3.7 2 3.7 4.7V20h-3v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9V20H10V9Z"/>',
    "lk": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
}


def share_html(titulo, path, fim=False):
    from urllib.parse import quote
    u = URL + path
    t, uq = quote(titulo), quote(u)
    links = [("wa", "WhatsApp", f"https://api.whatsapp.com/send?text={quote(titulo + ' ' + u)}"),
             ("fb", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={uq}"),
             ("x", "X", f"https://twitter.com/intent/tweet?text={t}&url={uq}"),
             ("tg", "Telegram", f"https://t.me/share/url?url={uq}&text={t}"),
             ("in", "LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={uq}")]
    ico = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">{SHARE_ICONS[k]}</svg>'
    a = "".join(f'<a class="sh sh-{k}" href="{h}" target="_blank" rel="noopener nofollow" aria-label="Compartilhar no {n}">{ico(k)}<span>{n}</span></a>' for k, n, h in links)
    a += f'<button type="button" class="sh sh-lk" data-url="{esc(u)}" data-title="{esc(titulo)}" aria-label="Copiar link">{ico("lk")}<span>Copiar link</span></button>'
    lab = "Gostou? Compartilhe" if fim else "Compartilhe"
    return f'<div class="share{" share-fim" if fim else ""}" role="group" aria-label="Compartilhar"><span class="share-l">{lab}</span>{a}</div>'


def guide_card(g):
    return f'<article class="guide"><p class="gk">{SECAO_NAME[g["secao_k"]]}</p><h3><a href="/guias/{g["slug"]}.html">{esc(g["titulo"])}</a></h3><p>{esc(g.get("resumo", ""))}</p></article>'



# ---------- Modais ----------
def _I(d):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'


MODAIS = [
    ("onibus", "Ônibus", "Linhas, frota, tarifas e empresas de ônibus urbanos e metropolitanos.", _I('<rect x="5" y="3" width="14" height="15" rx="2"/><path d="M5 11h14M8 21v-3M16 21v-3"/><circle cx="8.5" cy="14.5" r=".6"/><circle cx="15.5" cy="14.5" r=".6"/>')),
    ("trens", "Trens", "Trens metropolitanos e suburbanos: avisos, obras, eventos e novidades.", _I('<rect x="6" y="3" width="12" height="14" rx="3"/><path d="M6 10h12M9 21l1.5-4M15 21l-1.5-4"/><circle cx="9.5" cy="13.5" r=".6"/><circle cx="14.5" cy="13.5" r=".6"/>')),
    ("metro", "Metrô", "Linhas de metrô, expansões, avisos de operação e novidades.", _I('<circle cx="12" cy="12" r="9"/><path d="M8 16V8l4 5 4-5v8"/>')),
    ("vlt", "VLT", "Veículos leves sobre trilhos: operação, obras e novos trechos.", _I('<path d="M9 3h6M12 3v3"/><rect x="5" y="6" width="14" height="12" rx="2"/><path d="M5 11h14M8 21l1-3M16 21l-1-3"/>')),
    ("brt", "BRT", "Corredores e sistemas BRT: estações, linhas e melhorias.", _I('<rect x="6" y="3" width="12" height="12" rx="2"/><path d="M6 9h12M3 21l3-6M21 21l-3-6M12 17v4"/>')),
    ("rodoviario", "Rodoviário", "Ônibus intermunicipais e interestaduais, rodoviárias e ANTT.", _I('<path d="M8 3 4 21M16 3l4 18M12 4v3M12 11v3M12 18v3"/>')),
]
ICON_ALL = _I('<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/>')
MODAL_NAME = {m[0]: m[1] for m in MODAIS}
_ALIAS = {"onibus": "onibus", "trem": "trens", "trens": "trens", "metro": "metro", "metros": "metro", "vlt": "vlt", "brt": "brt", "rodoviario": "rodoviario"}


def _plain(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn").lower().strip()


def modais_of(p):
    """Modal do post: campo 'modal' (pode ter vários, separados por vírgula) ou, se faltar, a categoria."""
    raw = p.get("modal") or p.get("categoria", "")
    if _plain(raw) in ("nenhum", "-", "nao se aplica"):
        return []
    out = [_ALIAS[_plain(x)] for x in raw.split(",") if _plain(x) in _ALIAS]
    return list(dict.fromkeys(out)) or ["onibus"]


def sidebar(news, guides, current=None):
    counts = {m[0]: 0 for m in MODAIS}
    for n in news:
        for m in n["modais"]:
            counts[m] += 1
    cur = ' aria-current="page"'
    items = [f'<li><a href="/noticias/"{cur if current == "todos" else ""}><span class="ic">{ICON_ALL}</span><span class="nm">Todos</span><span class="ct">{len(news)}</span></a></li>']
    for k, name, _, ic in MODAIS:
        items.append(f'<li><a href="/modal/{k}/"{cur if current == k else ""}><span class="ic">{ic}</span><span class="nm">{name}</span><span class="ct">{counts[k]}</span></a></li>')
    gl = "".join(f'<a href="/guias/{k}/">{n}<span>{sum(1 for g in guides if g.get("secao_k") == k)}</span></a>' for k, n, _ in SECOES) + '<a href="/guias/">Todos os guias</a>'
    return ('<aside class="side" aria-label="Notícias por modal"><h2 class="side-h">Por modal</h2><ul>' + "".join(items) + "</ul>"
            + '<div class="side-g"><h2 class="side-h">Guias</h2>' + gl + "</div></aside>")


def with_side(main, side):
    return f'<div class="cols2"><div class="main">{main}</div>{side}</div>'




# ---------- Editorias (abas temáticas) ----------
EDITORIAS = [
    ("rodoviarias", "Rodoviárias", "Terminais rodoviários pelo Brasil: obras, reformas, concessões, novas linhas e serviços para o passageiro."),
    ("cargas", "Cargas", "Transporte de cargas por ferrovia e rodovia: concessões, ANTT, investimentos e o que muda na logística do país."),
    ("tarifas-e-diesel", "Tarifas e Diesel", "Reajustes de tarifas de ônibus, trens e metrôs nas cidades brasileiras e o preço do diesel, que pesa no custo do transporte."),
    ("opiniao", "Opinião", "Artigos de opinião da redação: reflexões sobre os problemas, os negócios e o futuro do transporte público no Brasil."),
]
ED_NAME = {k: n for k, n, _ in EDITORIAS}


def editorias_of(p):
    out = []
    for x in p.get("editoria", "").split(","):
        w = _plain(x)
        for k, n, _ in EDITORIAS:
            if w and (w == k or w == _plain(n)):
                out.append(k)
    return out

# ---------- Seções dos guias ----------
SECOES = [
    ("mapas", "Mapas", "Mapas das redes de metrô, trem, VLT e ônibus explicados linha por linha."),
    ("historia", "História", "Como o transporte público nasceu e mudou as cidades brasileiras."),
    ("cultura", "Cultura", "Festas, tradições, música e curiosidades sobre trilhos e ônibus."),
    ("integracoes", "Integrações", "Bilhetes, tarifas e como combinar ônibus, metrô e trem pagando menos."),
    ("como-funciona", "Como funciona", "Letreiros, tipos de veículos, BRT, eletromobilidade e outros sistemas por dentro."),
]
SECAO_NAME = {k: n for k, n, _ in SECOES}


def secao_of(g):
    want = _plain(g.get("secao", ""))
    for k, n, _ in SECOES:
        if _plain(n) == want or k == want:
            return k
    return "como-funciona"


def secao_chips(guides, current=None):
    out = []
    for k, n, _ in SECOES:
        c = sum(1 for g in guides if g["secao_k"] == k)
        if not c:
            continue
        cur = ' aria-current="page"' if current == k else ""
        out.append(f'<a class="chip" href="/guias/{k}/"{cur}>{n} <span>{c}</span></a>')
    return '<nav class="chips" aria-label="Seções dos guias">' + "".join(out) + "</nav>"

# ---------- Build ----------
def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    if (ROOT / "dados/mapas").exists():
        shutil.copytree(ROOT / "dados/mapas", OUT / "dados/mapas")

    news = sorted((read_md(f) for f in (ROOT / "conteudo/noticias").glob("*.md")), key=lambda p: p["data"], reverse=True)
    news = [n for n in news if n.get("rascunho", "nao").lower() not in ("sim", "true")]
    guides = [read_md(f) for f in (ROOT / "conteudo/guias").glob("*.md")]
    order = {k: i for i, (k, _, _) in enumerate(SECOES)}
    for g in guides:
        g["secao_k"] = secao_of(g)
    guides.sort(key=lambda g: (g["data"], -order[g["secao_k"]]), reverse=True)
    for n in news:
        n["modais"] = modais_of(n)
        n["editorias"] = editorias_of(n)
    print("Preparando imagens...")
    for n in news:
        ph = imagens.foto(n, OUT, n["slug"])
        if not ph and n["data"][:10] >= "2026-12-06":
            print(f"  aviso: post sem foto: {n['slug']}")
        n["photo"] = ph
        n["thumb"] = ph[0] if ph else None
        rot = ED_NAME[n["editorias"][0]] if n["editorias"] else n.get("categoria", "")
        n["og"] = imagens.capa(n["titulo"], rot, OUT, n["slug"], n["editorias"][0] if n["editorias"] else None, ph[0] if ph else None)
    for g in guides:
        g["og"] = imagens.capa(g["titulo"], SECAO_NAME[g["secao_k"]], OUT, "guia-" + g["slug"])
    side = lambda cur=None: sidebar(news, guides, cur)
    ticker = "ULTIMAS: " + "   •   ".join(n["titulo"] for n in news[:5]) if news else CFG["nome"]
    urls = [("/", None)]

    # Início
    lead, rest = (news[0], news[1:9]) if news else (None, [])
    hero = ""
    if lead:
        loc = f" · {esc(lead['cidade'])}" if lead.get("cidade") else ""
        hero = f"""<div class="hero"><article><p class="kick">{esc(lead.get('categoria', 'Notícia'))}{loc}</p>
<h2><a href="/noticias/{lead['slug']}.html">{esc(lead['titulo'])}</a></h2><p class="sum">{esc(lead.get('resumo', ''))}</p>
<p class="meta"><time datetime="{lead['data'][:10]}">{data_br(lead['data'])}</time></p></article>
<aside class="promo"><canvas id="demo" aria-label="Letreiro de demonstração"></canvas><h3>Monte o seu letreiro de ônibus</h3>
<p>Escreva o destino, escolha os efeitos e baixe um GIF animado para postar.</p><a class="btn" href="/simulador/">Abrir o simulador</a></aside></div>"""
    home_main = with_side('<div class="sec-h"><h2>Últimas notícias</h2><a href="/noticias/">Ver todas</a></div><div class="grid">' + "".join(card(n) for n in rest) + '</div>', side())
    home = f"""<section class="band"><div class="wrap"><h1 class="sr">{esc(CFG['nome'])}: notícias de ônibus e transporte público</h1>{hero}</div></section>
<section class="band" style="padding-top:0"><div class="wrap">{home_main}</div></section>
<section class="band guides"><div class="wrap"><div class="sec-h"><h2>Guias do transporte</h2><a href="/guias/">Ver todos</a></div>
{secao_chips(guides)}<div class="grid">{''.join(guide_card(g) for g in guides[:6])}</div></div></section>"""
    demo_js = """<script>{const c=document.getElementById('demo');if(c&&window.LED){const p=LED.Panel(c,96,16,{pitch:6,color:'#f6f1e3'});const M=[{l1:'101'},{l1:'TERMINAL',l2:'CENTRAL'},{l1:'MONTE O SEU',l2:'LETREIRO'}].map(m=>LED.layer(m,true));let i=0,t0=performance.now();const r=matchMedia('(prefers-reduced-motion: reduce)').matches;const f=n=>{requestAnimationFrame(f);if(!r&&n-t0>2600){i=(i+1)%M.length;t0=n}const L=M[i];p.clear();p.blit(L,(96-L.w)>>1,(16-L.h)>>1);p.paint()};requestAnimationFrame(f)}}</script>"""
    write("index.html", page(CFG["nome"], CFG["descricao"], "/", home, ticker=ticker, extra_js=demo_js,
                             jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": CFG["nome"], "url": URL + "/"}))

    # Notícias
    write("noticias/index.html", page("Notícias de ônibus e transporte público", "Todas as notícias sobre ônibus, empresas, linhas e mobilidade urbana no Brasil.", "/noticias/",
          '<section class="band"><div class="wrap">' + with_side('<h1>Notícias</h1><p class="lead">Ônibus, trens, metrô e VLT: avisos, eventos, linhas, tarifas e mudanças no transporte público pelo Brasil, resumidos com link para a fonte original.</p><div class="grid">' + "".join(card(n) for n in news) + '</div>', side("todos")) + '</div></section>',
          ticker=ticker, nav="Notícias"))
    urls.append(("/noticias/", None))
    for k, name, desc, ic in MODAIS:
        items = [n for n in news if k in n["modais"]]
        if items:
            content = '<div class="grid">' + "".join(card(n) for n in items) + '</div>'
            head = ""
            urls.append((f"/modal/{k}/", items[0]["data"][:10]))
        else:
            content = f'<div class="empty"><p>Ainda não publicamos notícias de {esc(name)}. As primeiras chegam em breve.</p><a class="btn ghost" href="/noticias/">Ver as últimas de todos os modais</a></div>'
            head = '<meta name="robots" content="noindex">'
        main = f'<p class="crumb"><a href="/">Início</a> › <a href="/noticias/">Notícias</a></p><h1 class="mh"><span class="ic big">{ic}</span>{esc(name)}</h1><p class="lead">{esc(desc)}</p>' + content
        write(f"modal/{k}/index.html", page(f"Notícias de {name}", f"{desc} Notícias de {name} no Brasil.", f"/modal/{k}/",
              '<section class="band"><div class="wrap">' + with_side(main, side(k)) + '</div></section>', ticker=ticker, nav="Notícias", extra_head=head))

    for k, name, desc in EDITORIAS:
        items = [n for n in news if k in n["editorias"]]
        if items:
            content = '<div class="grid">' + "".join(card(n) for n in items) + '</div>'
            head = ""
            urls.append((f"/{k}/", items[0]["data"][:10]))
        else:
            content = f'<div class="empty"><p>As primeiras notícias de {esc(name)} chegam em breve.</p><a class="btn ghost" href="/noticias/">Ver as últimas notícias</a></div>'
            head = '<meta name="robots" content="noindex">'
        main = f'<p class="crumb"><a href="/">Início</a> › <a href="/noticias/">Notícias</a></p><h1>{esc(name)}</h1><p class="lead">{esc(desc)}</p>' + content
        write(f"{k}/index.html", page(f"{name}: notícias de todo o Brasil", desc, f"/{k}/",
              '<section class="band"><div class="wrap">' + with_side(main, side()) + '</div></section>', ticker=ticker, nav=name, extra_head=head))

    for i, n in enumerate(news):
        same = [x for x in news if x is not n and (set(x["modais"]) & set(n["modais"]) or set(x["editorias"]) & set(n["editorias"]))]
        rel = (same + [x for x in news if x is not n and x not in same])[:3]
        m0 = n["modais"][0] if n["modais"] else None
        if n["editorias"]:
            e0 = n["editorias"][0]
            crumb_last = f'<a href="/{e0}/">{ED_NAME[e0]}</a>'
        elif m0:
            crumb_last = f'<a href="/modal/{m0}/">{MODAL_NAME[m0]}</a>'
        else:
            crumb_last = ""
        src = ""
        if n.get("fonte_url"):
            src = f'<aside class="src"><strong>Fonte</strong>Informações de <a href="{esc(n["fonte_url"])}" rel="noopener" target="_blank">{esc(n.get("fonte_nome", "fonte original"))}</a>. Leia a reportagem completa no site original.</aside>'
        loc = f" · {esc(n['cidade'])}" if n.get("cidade") else ""
        op = "opiniao" in n["editorias"]
        op_note = f'<aside class="src"><strong>Opinião</strong>Este artigo expressa a visão da redação do {esc(CFG["nome"])} e convida o leitor à reflexão. Não é uma reportagem.</aside>' if op else ""
        if op and n.get("fonte_url"):
            src = f'<aside class="src"><strong>Para saber mais</strong>Contexto em <a href="{esc(n["fonte_url"])}" rel="noopener" target="_blank">{esc(n.get("fonte_nome", "fonte original"))}</a>.</aside>'
        body = f"""<section class="band"><div class="wrap"><div class="cols2"><div class="main"><article class="art"><p class="crumb"><a href="/">Início</a> › <a href="/noticias/">Notícias</a>{" › " + crumb_last if crumb_last else ""}</p>
<p class="kick">{esc(n.get('categoria', 'Notícia'))}{loc}</p><h1>{esc(n['titulo'])}</h1><p class="lead">{esc(n.get('resumo', ''))}</p>
<p class="meta">{"Artigo de opinião · " if op else ""}Publicado em <time datetime="{n['data'][:10]}">{data_br(n['data'])}</time> · Redação {esc(CFG['nome'])}</p>
{hero_html(n)}{share_html(n['titulo'], f"/noticias/{n['slug']}.html")}<div class="prose">{md(n['body'])}</div>{op_note}{src}{share_html(n['titulo'], f"/noticias/{n['slug']}.html", fim=True)}
<div class="related"><div class="sec-h"><h2>Leia também</h2></div><div class="grid">{''.join(card(r) for r in rel)}</div></div></article></div>{side(m0)}</div></div></section>"""
        ld = {"@context": "https://schema.org", "@type": "OpinionNewsArticle" if op else "NewsArticle", "headline": n["titulo"], "description": n.get("resumo", ""),
              "datePublished": n["data"], "author": {"@type": "Organization", "name": CFG["nome"]},
              "publisher": {"@type": "Organization", "name": CFG["nome"], "url": URL + "/"}, "mainEntityOfPage": URL + f"/noticias/{n['slug']}.html", "dateModified": n.get("atualizado", n["data"])}
        if n.get("og"):
            ld["image"] = [URL + (n["thumb"] or n["og"])]
        write(f"noticias/{n['slug']}.html", page(n["titulo"], n.get("resumo", ""), f"/noticias/{n['slug']}.html", body, ticker=ticker, jsonld=ld, nav=ED_NAME[n["editorias"][0]] if n["editorias"] else "Notícias", og_image=n.get("og"), og_type="article"))
        urls.append((f"/noticias/{n['slug']}.html", n["data"][:10]))

    # Guias
    groups = ""
    for k, n, d in SECOES:
        items = [g for g in guides if g["secao_k"] == k]
        if items:
            groups += f'<section class="gsec"><div class="sec-h"><h2>{n}</h2><a href="/guias/{k}/">Ver seção</a></div><p class="meta">{esc(d)}</p><div class="grid">' + "".join(card(g, "guias") for g in items) + "</div></section>"
    write("guias/index.html", page("Guias sobre transporte público: mapas, história, cultura e integrações", "Mapas, história, cultura e integrações: guias sobre ônibus, trens, metrô e VLT no Brasil.", "/guias/",
          '<section class="band"><div class="wrap">' + with_side('<h1>Guias</h1><p class="lead">Mapas, história, cultura e integrações: tudo para entender e aproveitar o transporte público no Brasil.</p>' + secao_chips(guides) + groups, side()) + '</div></section>',
          ticker=ticker, nav="Guias"))
    urls.append(("/guias/", None))
    for k, n, d in SECOES:
        items = [g for g in guides if g["secao_k"] == k]
        if not items:
            continue
        main = f'<p class="crumb"><a href="/">Início</a> › <a href="/guias/">Guias</a></p><h1>{n}</h1><p class="lead">{esc(d)}</p>' + secao_chips(guides, k) + '<div class="grid">' + "".join(card(g, "guias") for g in items) + "</div>"
        write(f"guias/{k}/index.html", page(f"{n}: guias de transporte público", f"{d}", f"/guias/{k}/",
              '<section class="band"><div class="wrap">' + with_side(main, side()) + '</div></section>', ticker=ticker, nav=n))
        urls.append((f"/guias/{k}/", items[0]["data"][:10]))
    for g in guides:
        body = f"""<section class="band"><div class="wrap"><div class="cols2"><div class="main"><article class="art"><p class="crumb"><a href="/">Início</a> › <a href="/guias/">Guias</a> › <a href="/guias/{g['secao_k']}/">{SECAO_NAME[g['secao_k']]}</a></p>
<p class="kick">{SECAO_NAME[g['secao_k']]}</p><h1>{esc(g['titulo'])}</h1><p class="lead">{esc(g.get('resumo', ''))}</p>
<p class="meta">Atualizado em <time datetime="{g['data'][:10]}">{data_br(g['data'])}</time> · Redação {esc(CFG['nome'])}</p>
{share_html(g['titulo'], f"/guias/{g['slug']}.html")}<div class="prose">{md(g['body'])}</div>{share_html(g['titulo'], f"/guias/{g['slug']}.html", fim=True)}</article></div>{side()}</div></div></section>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": g["titulo"], "description": g.get("resumo", ""), "dateModified": g["data"], "author": {"@type": "Organization", "name": CFG["nome"]}}
        write(f"guias/{g['slug']}.html", page(g["titulo"], g.get("resumo", ""), f"/guias/{g['slug']}.html", body, ticker=ticker, jsonld=ld, nav=SECAO_NAME[g["secao_k"]], og_image=g.get("og"), og_type="article",
                                                                   extra_head=MAPA_HEAD if "[[mapa:" in g["body"] else "", extra_js=MAPA_JS if "[[mapa:" in g["body"] else ""))
        urls.append((f"/guias/{g['slug']}.html", g["data"][:10]))

    # Simulador
    sim = (ROOT / "paginas/simulador.html").read_text(encoding="utf-8")
    write("simulador/index.html", page("Simulador de letreiro de ônibus online", "Crie um letreiro LED de ônibus animado: frontal e auxiliar, efeitos de rolagem e pisca, e baixe como GIF.", "/simulador/", sim,
          ticker=ticker, nav="Simulador", extra_head='<link rel="stylesheet" href="/assets/simulador.css">', extra_js='<script src="/assets/simulador.js"></script>',
          jsonld={"@context": "https://schema.org", "@type": "WebApplication", "name": "Simulador de letreiro de ônibus", "applicationCategory": "DesignApplication", "operatingSystem": "Web", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"}}))
    urls.append(("/simulador/", None))

    # Páginas institucionais
    for f in sorted((ROOT / "paginas").glob("*.md")):
        p = read_md(f)
        body_md = p["body"].replace("{email}", CFG["email"]).replace("{nome}", CFG["nome"]).replace("{url}", URL)
        nav = "Sobre" if p["slug"] == "sobre" else ""
        write(f"{p['slug']}.html", page(p["titulo"], p.get("resumo", p["titulo"]), f"/{p['slug']}.html",
              f'<section class="band"><article class="art"><h1>{esc(p["titulo"])}</h1><div class="prose">{md(body_md)}</div></article></section>', ticker=ticker, nav=nav))
        urls.append((f"/{p['slug']}.html", None))

    write("404.html", page("Página não encontrada", "Página não encontrada", "/404.html",
          '<section class="band"><div class="wrap"><h1>Esse ônibus não passa aqui</h1><p class="lead">A página que você procurou não existe ou mudou de endereço.</p><a class="btn" href="/">Voltar ao início</a></div></section>', ticker=ticker))

    # SEO: sitemap, robots, RSS, ads.txt, CNAME
    today = dt.date.today().isoformat()
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "\n".join(f"<url><loc>{URL}{u}</loc><lastmod>{d or today}</lastmod></url>" for u, d in urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
    items = "".join(f"""<item><title>{esc(n['titulo'])}</title><link>{URL}/noticias/{n['slug']}.html</link><guid>{URL}/noticias/{n['slug']}.html</guid>
<pubDate>{format_datetime(dt.datetime.fromisoformat(n['data'][:10] + 'T08:00:00-03:00'))}</pubDate><description>{esc(n.get('resumo', ''))}</description></item>""" for n in news[:30])
    write("rss.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{esc(CFG["nome"])}</title><link>{URL}/</link><description>{esc(CFG["descricao"])}</description><language>pt-br</language>{items}</channel></rss>\n')
    if CFG.get("adsense_client"):
        write("ads.txt", f"google.com, {CFG['adsense_client'].replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    if CFG.get("dominio"):
        write("CNAME", CFG["dominio"] + "\n")
    write(".nojekyll", "")
    print(f"Site gerado em {OUT}: {len(news)} notícias, {len(guides)} guias, {len(urls)} páginas no sitemap.")


if __name__ == "__main__":
    build()
