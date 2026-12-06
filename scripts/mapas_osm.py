"""Baixa do OpenStreetMap (Overpass API) o traçado real das linhas sobre trilhos e as estações
de São Paulo, Rio de Janeiro e Belo Horizonte, e salva em dados/mapas/<cidade>.geojson.

Roda no GitHub Actions (workflow "Atualizar dados dos mapas"), não no build normal.
Dados © colaboradores do OpenStreetMap, licença ODbL.
"""
import json, math, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "dados/mapas"
UA = "TudoTransporte/1.0 (+https://tudotransporte.com.br; contato@tudotransporte.com.br)"
APIS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
# Correções de nome (estação mapeada com nome de outro equipamento no OSM)
NOME_FIX = {"Transfer CPTM-GRU": "Aeroporto-Guarulhos", "Rua Professor Luís Sanches": "João Paulo I", "Horto": "Horto Florestal", "Terminal José Cândido da Silveira": "José Cândido da Silveira"}
# Estações em trilho paralelo / de outra linha que não devem entrar na lista desta linha (cidade, ref): [nomes]
REMOVER = {("sp", "10"): {"Parada Pirelli", "Júlio Prestes"}, ("sp", "7"): {"Lapa - Senac (Linha 8)", "Lapa - Senac"}, ("sp", "8"): {"Lapa (Linha 7)", "Lapa"},
           ("rio", "Saracuruna"): {"Praça da Bandeira", "Mangueira / Jamelão"}, ("rio", "Belford Roxo"): {"Praça da Bandeira", "Mangueira / Jamelão", "Wal-Mart"}}
# Estações ainda em obras que aparecem perto de linhas em operação
NAO_OPERA = {"bh": {"Nova Suíça", "Amazonas"}}

CIDADES = {
    "sp": (-23.85, -47.00, -23.10, -46.15),
    "rio": (-23.10, -43.85, -22.45, -42.90),
    "bh": (-20.05, -44.15, -19.75, -43.85),
}
EXCLUIR = re.compile(r"aerom[oó]vel|corcovado|esfeco|efvm|vit[oó]ria.?minas|tur[ií]stic|turismo|maria[- ]fuma|trem de natal|republicano|carga|freight|museu|teleférico|expresso aeroporto|expresso linha|ligeirinho|serra verde", re.I)


def overpass(q):
    data = urllib.parse.urlencode({"data": q}).encode()
    for tent in range(6):
        try:
            req = urllib.request.Request(APIS[tent % len(APIS)], data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except Exception as e:
            print("  tentativa", tent + 1, "falhou:", e)
            time.sleep(20 * (tent + 1))
    raise RuntimeError("Overpass indisponível")


def dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return 6371000 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def rdp(pts, eps=0.00004):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-12
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / n
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def cidade(slug, bbox):
    s, w, n, e = bbox
    bb = f"{s},{w},{n},{e}"
    print(f"== {slug}")
    q = f"""[out:json][timeout:280];
rel["type"="route"]["route"~"^(subway|light_rail|monorail|train|tram)$"]({bb})->.r;
.r out geom;
node(r.r)->.n;
.n out body;
node["railway"="station"]({bb})->.st;
.st out body;
node["public_transport"="station"]({bb})->.ps;
.ps out body;"""
    data = overpass(q)
    els = data["elements"]
    nodes = {x["id"]: x for x in els if x["type"] == "node"}
    stations = [x for x in els if x["type"] == "node" and x.get("tags", {}).get("name") and
                (x["tags"].get("railway") == "station" or x["tags"].get("public_transport") == "station") and
                x["tags"].get("station") not in ("funicular",) and "bus" not in x["tags"].get("station", "") ]
    rels = [x for x in els if x["type"] == "relation"]
    print("  relações:", len(rels), "estações:", len(stations))

    def nome_estacao(lat, lon, hint):
        best, bd = None, 1e9
        for st in stations:
            d = dist((lat, lon), (st["lat"], st["lon"]))
            if d < bd:
                best, bd = st, d
        if best and bd < 450:
            return best["tags"]["name"], (best["lat"], best["lon"])
        return hint, (lat, lon)

    linhas = {}
    for r in rels:
        t = r.get("tags", {})
        nome = t.get("name", "")
        if EXCLUIR.search(nome) or EXCLUIR.search(t.get("network", "")) or t.get("service") in ("tourism", "long_distance"):
            continue
        if t.get("disused") or t.get("abandoned"):
            continue
        ref = (t.get("ref") or "").strip()
        if EXCLUIR.search(ref) or EXCLUIR.search(t.get("operator", "")):
            continue
        if t.get("state") in ("proposed", "construction") or t["route"] in ("construction",):
            continue
        chave = t["route"].replace("subway", "metro").replace("light_rail", "tram") + ":" + (ref or nome)
        if not (ref or nome):
            continue
        stops, seen = [], set()
        for m in r.get("members", []):
            if m["type"] == "node" and m.get("role", "").startswith(("stop", "platform")):
                nd = nodes.get(m["ref"])
                if not nd:
                    continue
                nm, pos = nome_estacao(nd["lat"], nd["lon"], nd.get("tags", {}).get("name", ""))
                nm = re.sub(r"^Estação (de Metrô )?", "", nm or "").strip()
                nm = NOME_FIX.get(nm, nm)
                if nm in NAO_OPERA.get(slug, ()):
                    continue
                if nm and nm not in seen:
                    seen.add(nm)
                    stops.append({"nome": nm, "lat": round(pos[0], 6), "lon": round(pos[1], 6)})
        geom = []
        for m in r.get("members", []):
            if m["type"] == "way" and m.get("geometry") and not m.get("role", "").startswith("platform"):
                pts = [(round(p["lon"], 5), round(p["lat"], 5)) for p in m["geometry"]]
                geom.append(rdp(pts))
        if not geom or len(stops) < 3:
            continue
        info = {"ref": ref, "nome": nome, "cor": t.get("colour", ""), "operador": t.get("operator", ""),
                "rede": t.get("network", ""), "modo": t["route"], "estacoes": stops, "geom": geom}
        atual = linhas.get(chave)
        if not atual:
            linhas[chave] = info
            continue
        # mesma linha em outro sentido ou ramal: junta traçado e estações que faltam
        principal, outro = (info, atual) if len(stops) > len(atual["estacoes"]) else (atual, info)
        nomes = {e["nome"] for e in principal["estacoes"]}
        principal["estacoes"] += [e for e in outro["estacoes"] if e["nome"] not in nomes and
                                  all(dist((e["lat"], e["lon"]), (x["lat"], x["lon"])) > 300 for x in principal["estacoes"])]
        principal["geom"] += [g for g in outro["geom"] if g not in principal["geom"]]
        linhas[chave] = principal

    # Estações que estão sobre o traçado mas faltam no cadastro da linha (ex.: paradas omitidas na relação)
    TIPO = {"subway": {"subway"}, "train": {"train"}, "monorail": {"monorail"}, "light_rail": {"light_rail", "tram"}, "tram": {"tram", "light_rail"}}

    def seg_dist(p, a, b):
        k = math.cos(math.radians(p[0]))
        ax, ay, bx, by, px, py = a[0] * k, a[1], b[0] * k, b[1], p[1] * k, p[0]
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1e-18)))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy)) * 111_320

    for L in linhas.values():
        nomes = {e["nome"] for e in L["estacoes"]}
        for st in stations:
            tg = st["tags"]
            if tg.get("railway") != "station" or tg.get("disused") or tg.get("abandoned") or tg.get("construction"):
                continue
            tipo = tg.get("station") or ("subway" if tg.get("subway") == "yes" else "train" if tg.get("train") == "yes" else "")
            if tipo and tipo not in TIPO.get(L["modo"], {L["modo"]}):
                continue
            nm = NOME_FIX.get(re.sub(r"^Estação (de Metrô )?", "", tg["name"]).strip(), re.sub(r"^Estação (de Metrô )?", "", tg["name"]).strip())
            if nm in nomes or nm in NAO_OPERA.get(slug, ()) or nm in REMOVER.get((slug, L["ref"]), ()):
                continue
            pt = (st["lat"], st["lon"])
            if any(dist(pt, (e["lat"], e["lon"])) < 250 for e in L["estacoes"]):
                continue
            d = min((seg_dist(pt, g[i], g[i + 1]) for g in L["geom"] for i in range(len(g) - 1)), default=1e9)
            if d < 40:
                viz = min(range(len(L["estacoes"])), key=lambda i: dist(pt, (L["estacoes"][i]["lat"], L["estacoes"][i]["lon"])))
                L["estacoes"].insert(viz + 1, {"nome": nm, "lat": round(pt[0], 6), "lon": round(pt[1], 6)})
                nomes.add(nm)
                print(f"  + {nm} acrescentada à linha {L['ref'] or L['nome']} (sobre o traçado, a {d:.0f} m)")

    for L in linhas.values():
        fora = REMOVER.get((slug, L["ref"]), set())
        L["estacoes"] = [e for e in L["estacoes"] if e["nome"] not in fora]

    feats = []
    for chave, L in sorted(linhas.items()):
        feats.append({"type": "Feature", "geometry": {"type": "MultiLineString", "coordinates": L["geom"]},
                      "properties": {k: L[k] for k in ("ref", "nome", "cor", "operador", "rede", "modo", "estacoes")}})
        print(f"  {chave:28.28} {len(L['estacoes']):3} est.  {L['operador'][:30]} | {' · '.join(e['nome'] for e in L['estacoes'])}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.geojson").write_text(json.dumps({"type": "FeatureCollection", "fonte": "© colaboradores do OpenStreetMap (ODbL)",
                                                      "gerado": time.strftime("%Y-%m-%d"), "features": feats}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    falhas = []
    for slug in (sys.argv[1:] or CIDADES):
        try:
            cidade(slug, CIDADES[slug])
        except Exception as e:
            print("FALHOU", slug, e)
            falhas.append(slug)
        time.sleep(15)
    if falhas:
        print("Cidades com falha:", falhas)
