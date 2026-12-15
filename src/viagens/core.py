"""Núcleo do ARA 527 — Viagens.

Organiza um roteiro local (JSON seu): trechos, hospedagens, atividades e
orçamento. Calcula dias/noites, distâncias (haversine entre cidades da
tabela embutida), totais por categoria, lacunas de hospedagem, conflitos
de agenda, validade de documento e lista de mala por clima/duração.

Honestidade: nada aqui busca voo, preço ou disponibilidade ao vivo, e
nenhum dado sai da máquina. Custos são os que você digita; distâncias são
em linha reta entre coordenadas aproximadas das cidades da tabela.
"""
from __future__ import annotations

import json
import math
from datetime import date, timedelta

# Coordenadas aproximadas (lat, lon) — só para distância em linha reta.
CIDADES = {
    "São Paulo": (-23.5505, -46.6333),
    "Rio de Janeiro": (-22.9068, -43.1729),
    "Salvador": (-12.9714, -38.5014),
    "Curitiba": (-25.4284, -49.2733),
    "Brasília": (-15.7939, -47.8828),
    "Lisboa": (38.7223, -9.1393),
    "Porto": (41.1579, -8.6291),
    "Madri": (40.4168, -3.7038),
    "Paris": (48.8566, 2.3522),
    "Roma": (41.9028, 12.4964),
    "Buenos Aires": (-34.6037, -58.3816),
    "Santiago": (-33.4489, -70.6693),
    "Nova York": (40.7128, -74.0060),
}


def haversine_km(a: str, b: str) -> float:
    """Distância em linha reta (km) entre duas cidades da tabela."""
    if a not in CIDADES or b not in CIDADES:
        raise ValueError(f"cidade fora da tabela: {a if a not in CIDADES else b}")
    lat1, lon1 = map(math.radians, CIDADES[a])
    lat2, lon2 = map(math.radians, CIDADES[b])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def _data(s: str) -> date:
    return date.fromisoformat(s)


def analisar(roteiro: dict) -> dict:
    """Analisa um roteiro (dict no formato de exemplo/roteiro.json)."""
    inicio, fim = _data(roteiro["inicio"]), _data(roteiro["fim"])
    if fim < inicio:
        raise ValueError("fim antes do início")
    dias = (fim - inicio).days + 1
    noites = dias - 1
    trechos = sorted(roteiro.get("trechos", []), key=lambda t: t["data"])
    hospedagens = sorted(roteiro.get("hospedagens", []), key=lambda h: h["checkin"])
    atividades = sorted(roteiro.get("atividades", []), key=lambda a: a["data"])

    avisos: list[str] = []
    distancia = 0.0
    for t in trechos:
        d = _data(t["data"])
        if not inicio <= d <= fim:
            avisos.append(f"trecho {t['de']}→{t['para']} em {t['data']} fora do período da viagem")
        if t["de"] in CIDADES and t["para"] in CIDADES:
            t = dict(t)
            distancia += haversine_km(t["de"], t["para"])
        else:
            avisos.append(f"trecho {t['de']}→{t['para']}: cidade fora da tabela, distância não somada")

    # Noites cobertas por hospedagem (checkin <= noite < checkout)
    cobertas: set[date] = set()
    custo_hosp = 0.0
    for h in hospedagens:
        ci, co = _data(h["checkin"]), _data(h["checkout"])
        if co <= ci:
            avisos.append(f"hospedagem em {h['cidade']}: checkout não é depois do checkin")
            continue
        n = (co - ci).days
        custo_hosp += n * float(h["custo_noite"])
        for i in range(n):
            noite = ci + timedelta(days=i)
            if noite in cobertas:
                avisos.append(f"noite de {noite.isoformat()} com duas hospedagens")
            cobertas.add(noite)
    lacunas = [(inicio + timedelta(days=i)).isoformat()
               for i in range(noites) if inicio + timedelta(days=i) not in cobertas]
    if lacunas:
        avisos.append(f"{len(lacunas)} noite(s) sem hospedagem: {', '.join(lacunas)}")

    # Atividades no mesmo dia/horário
    vistos: dict[tuple, str] = {}
    for a in atividades:
        chave = (a["data"], a.get("hora", ""))
        if chave in vistos and a.get("hora"):
            avisos.append(f"conflito em {a['data']} às {a['hora']}: {vistos[chave]} × {a['nome']}")
        vistos[chave] = a["nome"]

    # Documento: muitos destinos pedem validade além do retorno (confira a regra)
    doc = roteiro.get("documento") or {}
    if doc.get("validade"):
        validade = _data(doc["validade"])
        folga = (validade - fim).days
        if folga < 0:
            avisos.append(f"{doc.get('tipo','documento')} vence antes do retorno ({doc['validade']})")
        elif folga < 180:
            avisos.append(
                f"{doc.get('tipo','documento')} vence {folga} dias após o retorno — "
                "muitos destinos pedem 6 meses de folga; confira a regra do seu destino")

    categorias = {
        "transporte": round(sum(float(t["custo"]) for t in trechos), 2),
        "hospedagem": round(custo_hosp, 2),
        "atividades": round(sum(float(a["custo"]) for a in atividades), 2),
        "alimentacao": round(float(roteiro.get("alimentacao_dia", 0)) * dias, 2),
    }
    total = round(sum(categorias.values()), 2)
    teto = roteiro.get("teto")
    return {
        "titulo": roteiro.get("titulo", "Viagem"),
        "inicio": roteiro["inicio"], "fim": roteiro["fim"],
        "dias": dias, "noites": noites,
        "cidades": sorted({t["para"] for t in trechos} | {h["cidade"] for h in hospedagens}),
        "distancia_km": round(distancia),
        "categorias": categorias, "total": total,
        "por_dia": round(total / dias, 2),
        "teto": teto,
        "saldo_teto": round(teto - total, 2) if teto is not None else None,
        "lacunas": lacunas, "avisos": avisos,
        "trechos": trechos, "hospedagens": hospedagens, "atividades": atividades,
    }


def mala(dias: int, clima: str) -> list[dict]:
    """Lista de mala por duração/clima. Regra simples e editável, sem mágica."""
    if dias < 1:
        raise ValueError("dias deve ser >= 1")
    if clima not in ("quente", "ameno", "frio"):
        raise ValueError("clima: quente, ameno ou frio")
    teto_roupa = min(dias, 7)  # acima de 7 dias, presume-se lavar roupa
    itens = [
        ("camisetas/blusas", teto_roupa),
        ("roupa íntima", teto_roupa + 1),
        ("meias (pares)", teto_roupa),
        ("calças/saias", max(2, teto_roupa // 2)),
        ("pijama", 1),
        ("calçado confortável", 2 if dias > 3 else 1),
        ("necessaire", 1),
        ("carregador + adaptador de tomada", 1),
    ]
    if clima == "quente":
        itens += [("bermuda/shorts", max(2, teto_roupa // 2)), ("protetor solar", 1),
                  ("roupa de banho", 2), ("chapéu/boné", 1)]
    elif clima == "frio":
        itens += [("casaco pesado", 1), ("segunda pele (conjuntos)", max(2, teto_roupa // 2)),
                  ("gorro + luvas + cachecol", 1), ("bota impermeável", 1)]
    else:
        itens += [("jaqueta leve", 1), ("camada térmica", 1), ("guarda-chuva pequeno", 1)]
    return [{"item": i, "quantidade": q} for i, q in itens]


def checklist(internacional: bool) -> list[str]:
    base = ["documento com foto", "cartões + algum dinheiro local",
            "remédios de uso contínuo na bagagem de mão",
            "cópia digital dos documentos (offline no celular)",
            "endereço da hospedagem anotado offline"]
    if internacional:
        base += ["passaporte (confira a validade exigida pelo destino)",
                 "seguro viagem", "visto/autorização, se o destino pedir",
                 "adaptador de tomada do destino"]
    return base


def demo_roteiro() -> dict:
    """Roteiro fixo da demo — valores inventados, só para demonstrar."""
    return {
        "titulo": "Portugal em março (exemplo)",
        "inicio": "2027-03-10", "fim": "2027-03-19",
        "alimentacao_dia": 55, "teto": 6500,
        "documento": {"tipo": "passaporte", "validade": "2027-08-01"},
        "trechos": [
            {"data": "2027-03-10", "de": "São Paulo", "para": "Lisboa", "meio": "voo", "custo": 2800},
            {"data": "2027-03-15", "de": "Lisboa", "para": "Porto", "meio": "trem", "custo": 120},
            {"data": "2027-03-19", "de": "Porto", "para": "São Paulo", "meio": "voo", "custo": 2650},
        ],
        "hospedagens": [
            {"cidade": "Lisboa", "checkin": "2027-03-10", "checkout": "2027-03-15", "custo_noite": 220},
            {"cidade": "Porto", "checkin": "2027-03-15", "checkout": "2027-03-19", "custo_noite": 180},
        ],
        "atividades": [
            {"data": "2027-03-11", "hora": "10:00", "nome": "Castelo de São Jorge", "custo": 60},
            {"data": "2027-03-12", "hora": "09:30", "nome": "Bate-volta a Sintra", "custo": 140},
            {"data": "2027-03-16", "hora": "11:00", "nome": "Livraria Lello", "custo": 45},
            {"data": "2027-03-17", "hora": "15:00", "nome": "Cruzeiro no Douro", "custo": 180},
        ],
    }


def grafico_svg(analise: dict) -> str:
    """Barras do orçamento por categoria — determinístico, gerado pelo agente."""
    cats = analise["categorias"]
    rotulos = {"transporte": "Transporte", "hospedagem": "Hospedagem",
               "atividades": "Atividades", "alimentacao": "Alimentação"}
    cores = {"transporte": "#1d3557", "hospedagem": "#457b9d",
             "atividades": "#e63946", "alimentacao": "#f4a261"}
    maximo = max(cats.values()) or 1
    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="320" viewBox="0 0 720 320">',
        '<rect width="720" height="320" fill="#fdf6e3"/>',
        '<text x="36" y="42" font-family="Georgia,serif" font-size="22" fill="#1d3557">'
        f'Orçamento — {analise["titulo"]}</text>',
        f'<text x="36" y="66" font-family="Georgia,serif" font-size="14" fill="#555">'
        f'{analise["dias"]} dias · total R$ {analise["total"]:.2f} · R$ {analise["por_dia"]:.2f}/dia</text>',
    ]
    y = 96
    for chave in ("transporte", "hospedagem", "atividades", "alimentacao"):
        valor = cats[chave]
        largura = int(420 * valor / maximo)
        linhas.append(f'<text x="36" y="{y + 16}" font-family="Georgia,serif" font-size="15" fill="#222">{rotulos[chave]}</text>')
        linhas.append(f'<rect x="170" y="{y}" width="{largura}" height="22" rx="3" fill="{cores[chave]}"/>')
        linhas.append(f'<text x="{178 + largura}" y="{y + 16}" font-family="Georgia,serif" font-size="15" fill="#222">R$ {valor:.2f}</text>')
        y += 48
    linhas.append('<text x="36" y="300" font-family="Georgia,serif" font-size="12" fill="#777">'
                  'ARA 527 Viagens — valores digitados por você, sem preços ao vivo.</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"


def carregar(caminho: str) -> dict:
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)
