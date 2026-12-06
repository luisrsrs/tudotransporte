"""Imagens do Tudo Transporte.

- Foto real: o post informa `imagem` (URL da foto), `imagem_credito`, `imagem_licenca`,
  `imagem_fonte` (página onde a foto foi encontrada) e `imagem_legenda`.
  No build (GitHub Actions) a foto é baixada, reduzida para 1200 px e salva em /img/.
  Só use fotos de fontes com licença que permita reuso (ver redacao/imagens.md).
- Capa gerada: sem foto (ou se o download falhar), o build desenha uma capa
  1200x630 com o título, usada no WhatsApp, redes sociais e Google.
"""
import hashlib, io, json, re, html as _html, urllib.request, urllib.error, urllib.parse, textwrap
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # sem Pillow: o site ainda gera, só sem capas
    Image = None

ROOT = Path(__file__).parent
FONT_B = ROOT / "assets/fonts/DejaVuSans-Bold.ttf"
FONT_R = ROOT / "assets/fonts/DejaVuSans.ttf"
CACHE = ROOT / ".cache/img"
UA = "TudoTransporteBot/1.0 (+https://tudotransporte.com.br; contato@tudotransporte.com.br)"

CORES = {"cargas": (120, 72, 20), "rodoviarias": (20, 100, 70), "tarifas-e-diesel": (150, 40, 40), "opiniao": (60, 50, 110)}
AZUL = (0, 92, 200)


def _baixar(url, cache=True):
    CACHE.mkdir(parents=True, exist_ok=True)
    c = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".bin")
    if cache and c.exists():
        return c.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read(20_000_000)
    except urllib.error.HTTPError as e:
        print(f"    HTTP {e.code} em {url[:100]}")
        raise
    c.write_bytes(data)
    return data


LIC_OK = re.compile(r"^(cc0|public domain|pd|domínio público|cc[ -]by(-sa)?( \d\.\d)?( [a-z]{2,3})?)$", re.I)


def _commons(nome):
    """Consulta o Wikimedia Commons: devolve (url_1280, autor, licença, página) se a licença for livre."""
    nome = nome.strip().removeprefix("File:").removeprefix("Arquivo:")
    q = urllib.parse.urlencode({"action": "query", "titles": "File:" + nome, "prop": "imageinfo",
                                "iiprop": "url|extmetadata", "iiurlwidth": 1280, "format": "json"})
    info = json.loads(_baixar("https://commons.wikimedia.org/w/api.php?" + q, cache=False))
    page = next(iter(info["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    lic = meta.get("LicenseShortName", {}).get("value", "").strip()
    if not LIC_OK.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
        raise ValueError(f"licença não permitida: {lic or 'desconhecida'}")
    autor = re.sub(r"<[^>]+>", "", _html.unescape(meta.get("Artist", {}).get("value", ""))).strip() or "autor desconhecido"
    return ii.get("thumburl") or ii["url"], autor[:80], lic, ii.get("descriptionurl", "")


def foto(item, out_dir, slug):
    """Baixa e salva a foto do post. Devolve (caminho_publico, largura, altura) ou None."""
    urls = [u.strip() for u in item.get("imagem", "").split("|") if u.strip()]
    if not urls or Image is None:
        return None
    try:
        data, err = None, None
        for url in urls:  # aceita URLs alternativas separadas por " | "
            try:
                if url.lower().startswith("commons:"):
                    url, autor, lic, pagina = _commons(url.split(":", 1)[1])
                    item.setdefault("imagem_credito", f"{autor} / Wikimedia Commons")
                    item.setdefault("imagem_licenca", lic)
                    item.setdefault("imagem_fonte", pagina)
                data = _baixar(url)
                break
            except Exception as e:
                err = e
        if data is None:
            raise err
        im = Image.open(io.BytesIO(data)).convert("RGB")
        if im.width > 1200:
            im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        dest = out_dir / "img/fotos" / f"{slug}.jpg"
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)
        return (f"/img/fotos/{slug}.jpg", im.width, im.height)
    except Exception as e:  # rede fora, URL quebrada etc.: segue com a capa gerada
        print(f"  aviso: foto de {slug} não baixou ({e.__class__.__name__}); usando capa gerada")
        return None


def capa(titulo, rotulo, out_dir, slug, editoria=None, foto_path=None):
    """Gera a capa 1200x630 para redes sociais. Devolve o caminho público ou None."""
    if Image is None:
        return None
    W, H = 1200, 630
    cor = CORES.get(editoria, AZUL)
    if foto_path:
        base = Image.open(out_dir / foto_path.lstrip("/")).convert("RGB")
        r = max(W / base.width, H / base.height)
        base = base.resize((round(base.width * r), round(base.height * r)), Image.LANCZOS)
        x, y = (base.width - W) // 2, (base.height - H) // 2
        img = base.crop((x, y, x + W, y + H))
        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sombra)
        for i in range(H):
            a = int(215 * max(0, (i - H * 0.30) / (H * 0.70)))
            ds.line([(0, i), (W, i)], fill=(0, 0, 0, a))
        img = Image.alpha_composite(img.convert("RGBA"), sombra).convert("RGB")
    else:
        img = Image.new("RGB", (W, H), cor)
        d0 = ImageDraw.Draw(img)
        for i in range(0, W + H, 28):  # textura leve de trilhos
            d0.line([(i, 0), (i - H, H)], fill=tuple(min(255, c + 14) for c in cor), width=3)
    d = ImageDraw.Draw(img)
    fb = lambda s: ImageFont.truetype(str(FONT_B), s)
    # faixa LED no topo
    d.rectangle([0, 0, W, 74], fill=(14, 14, 16))
    d.text((40, 18), "TUDO TRANSPORTE", font=fb(34), fill=(255, 196, 0))
    if rotulo:
        tw = d.textlength(rotulo.upper(), font=fb(22))
        d.rounded_rectangle([W - tw - 76, 18, W - 36, 56], radius=8, fill=cor if foto_path else (255, 255, 255))
        d.text((W - tw - 56, 23), rotulo.upper(), font=fb(22), fill=(255, 255, 255) if foto_path else cor)
    size = 60
    while size > 34:
        linhas = textwrap.wrap(titulo, width=int(1050 / (size * 0.58)))
        if len(linhas) <= 4:
            break
        size -= 4
    y = H - 50 - len(linhas) * int(size * 1.18)
    for ln in linhas:
        d.text((40, y), ln, font=fb(size), fill=(255, 255, 255))
        y += int(size * 1.18)
    dest = out_dir / "img/capas" / f"{slug}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "JPEG", quality=85, optimize=True)
    return f"/img/capas/{slug}.jpg"
