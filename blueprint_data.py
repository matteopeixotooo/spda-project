#!/usr/bin/env python3
"""Dados geométricos reais extraídos das pranchas DWG do diretório `local/`.

Pranchas analisadas (unidade original: metros, sistema alinhado ao eixo do elevador):
- `Prancha_01_Cobertura.dwg`: Contorno real da cobertura (24,95 m × 19,55 m),
  telhados em telha de amianto (10%), calhas (2%), casa de máquinas, platô, escada e
  área de escape descoberta.
- `prancha_02_Subsolo.dwg`: Limites do terreno, contorno do subsolo (estacionamento,
  grupo gerador, depósitos) e 34 pilares estruturais.
- `prancha_03_Terreo.dwg`, `prancha_04_Mezzanino.dwg`, `prancha_05_Apto_Tipo.dwg`:
  Projeção da torre tipo (16 pavimentos) e pilares estruturais alinhados.
"""

from __future__ import annotations

import math
from typing import Any

# Origem de referência no desenho da cobertura: (0.00, 0.00) = canto inferior esquerdo
# da projeção da torre (x_dwg=191.443, y_dwg=172.894).
ENVELOPE_COBERTURA_M: tuple[float, float] = (24.95, 19.55)
ALTURA_TORRE_PADRAO_M: float = 49.0
ALTURA_ATICO_PADRAO_M: float = 3.8
NG_PADRAO_LOCAL: float = 2.5

# Contorno poligonal fechado da Cobertura (12 vértices em sentido anti-horário, metros)
POLIGONO_COBERTURA_M: list[tuple[float, float]] = [
    (0.00, 6.90),
    (8.05, 6.90),
    (8.05, 0.00),
    (19.15, 0.00),
    (19.15, 5.10),
    (24.95, 5.10),
    (24.95, 19.10),
    (11.55, 19.10),
    (11.55, 18.10),
    (8.20, 18.10),
    (8.20, 19.55),
    (0.00, 19.55),
]

# Zonas funcionais reais extraídas da Prancha_01_Cobertura.dwg
ZONAS_COBERTURA: list[dict[str, Any]] = [
    {
        "nome": "Telhado Fibrocimento/Amianto (Ala Superior — Incl. 10%)",
        "tipo": "telhado_nao_metalico",
        "poligono": [
            (0.00, 6.90),
            (8.05, 6.90),
            (8.05, 9.00),
            (24.95, 9.00),
            (24.95, 19.10),
            (11.55, 19.10),
            (11.55, 18.10),
            (8.20, 18.10),
            (8.20, 19.55),
            (0.00, 19.55),
        ],
    },
    {
        "nome": "Telhado Fibrocimento/Amianto (Ala Leste — Incl. 10%)",
        "tipo": "telhado_nao_metalico",
        "poligono": [
            (19.15, 5.10),
            (24.95, 5.10),
            (24.95, 9.00),
            (19.15, 9.00),
        ],
    },
    {
        "nome": "Calha Principal (Incl. 2%)",
        "tipo": "calha",
        "poligono": [
            (0.15, 13.65),
            (24.80, 13.65),
            (24.80, 14.40),
            (0.15, 14.40),
        ],
    },
    {
        "nome": "Calha Ala Leste (Incl. 2%)",
        "tipo": "calha",
        "poligono": [
            (19.15, 5.10),
            (24.80, 5.10),
            (24.80, 6.10),
            (19.15, 6.10),
        ],
    },
    {
        "nome": "Núcleo Elevado (Escada / C. Máquinas / Platô / Área Disp.)",
        "tipo": "volume_elevado",
        "poligono": [
            (8.05, 0.00),
            (13.25, 0.00),
            (13.25, 9.00),
            (8.05, 9.00),
        ],
    },
    {
        "nome": "Área de Escape Descoberta (49,45 m²)",
        "tipo": "laje_descoberta",
        "poligono": [
            (13.25, 0.00),
            (19.15, 0.00),
            (19.15, 9.00),
            (13.25, 9.00),
        ],
    },
]

# Limites do Terreno reais extraídos de prancha_02_Subsolo.dwg:
# Na prancha original, a polilinha de recuo frontal/esquerdo vai de (0.05, 22.68) até (29.70, -4.65),
# enquanto as divisas norte (y=26.65) e leste (x=30.80) coincidem com o alinhamento do subsolo.
POLIGONO_TERRENO_M: list[tuple[float, float]] = [
    (-4.15, 22.68),
    (-4.15, -5.85),
    (29.70, -5.85),
    (30.80, -4.65),
    (30.80, 26.65),
    (0.05, 26.65),
    (0.05, 22.68),
]

# Contorno externo real do Subsolo / Fundação (prancha_02_Subsolo.dwg)
POLIGONO_SUBSOLO_M: list[tuple[float, float]] = [
    (0.05, 8.80),
    (2.95, 6.80),
    (7.96, 6.80),
    (7.96, 0.00),
    (19.06, 0.00),
    (19.06, -4.65),
    (29.70, -4.65),
    (30.80, 26.65),
    (0.05, 26.65),
]

# Sala do Grupo Gerador no Subsolo (ponto crítico de equipotencialização / BEP)
POLIGONO_GRUPO_GERADOR_M: list[tuple[float, float]] = [
    (3.16, 11.40),
    (7.65, 11.40),
    (7.65, 14.10),
    (3.16, 14.10),
]

# Pilares estruturais reais da Torre (alinhados ao contorno de Pav. Tipo / Cobertura)
# Extraídos da camada `Pilares` de prancha_05_Apto_Tipo.dwg e prancha_02_Subsolo.dwg
PILARES_TORRE_M: list[dict[str, Any]] = [
    {"id": "P01", "x": 3.03, "y": 7.28, "perimetro": True},
    {"id": "P02", "x": 3.03, "y": 14.75, "perimetro": True},
    {"id": "P03", "x": 3.03, "y": 18.62, "perimetro": True},
    {"id": "P04", "x": 4.83, "y": 17.05, "perimetro": False},
    {"id": "P05", "x": 8.33, "y": 0.12, "perimetro": True},
    {"id": "P06", "x": 8.28, "y": 2.97, "perimetro": True},
    {"id": "P07", "x": 8.28, "y": 6.62, "perimetro": True},
    {"id": "P08", "x": 9.93, "y": 6.62, "perimetro": False},
    {"id": "P09", "x": 11.58, "y": 12.68, "perimetro": False},
    {"id": "P10", "x": 11.58, "y": 16.62, "perimetro": True},
    {"id": "P11", "x": 13.03, "y": 0.38, "perimetro": True},
    {"id": "P12", "x": 13.03, "y": 2.42, "perimetro": False},
    {"id": "P13", "x": 13.03, "y": 6.58, "perimetro": False},
    {"id": "P14", "x": 14.73, "y": 12.68, "perimetro": False},
    {"id": "P15", "x": 14.73, "y": 16.50, "perimetro": True},
    {"id": "P16", "x": 17.93, "y": 16.50, "perimetro": True},
    {"id": "P17", "x": 18.68, "y": 2.67, "perimetro": True},
    {"id": "P18", "x": 18.71, "y": 0.12, "perimetro": True},
    {"id": "P19", "x": 21.08, "y": 12.68, "perimetro": False},
    {"id": "P20", "x": 21.18, "y": 5.33, "perimetro": True},
    {"id": "P21", "x": 24.73, "y": 5.30, "perimetro": True},
    {"id": "P22", "x": 24.73, "y": 10.65, "perimetro": True},
    {"id": "P23", "x": 24.73, "y": 12.22, "perimetro": True},
    {"id": "P24", "x": 24.73, "y": 16.65, "perimetro": True},
]

# Pilares adicionais exclusivos do Subsolo (garagem norte/leste/sul)
PILARES_SUBSOLO_M: list[dict[str, Any]] = PILARES_TORRE_M + [
    {"id": "PS05", "x": 7.80, "y": 21.80, "perimetro": True},
    {"id": "PS12", "x": 12.80, "y": 21.80, "perimetro": True},
    {"id": "PS19", "x": 17.80, "y": 21.80, "perimetro": True},
    {"id": "PS28", "x": 22.80, "y": 21.80, "perimetro": True},
    {"id": "PS34", "x": 27.80, "y": 21.80, "perimetro": True},
    {"id": "PS29", "x": 24.30, "y": 0.12, "perimetro": True},
    {"id": "PS18", "x": 16.61, "y": 7.78, "perimetro": False},
    {"id": "PS24", "x": 18.71, "y": 7.78, "perimetro": False},
]


def calcular_area_poligono(vertices: list[tuple[float, float]]) -> float:
    """Calcula a área de um polígono simples (fórmula de Gauss / Shoelace)."""
    n = len(vertices)
    if n < 3:
        return 0.0
    soma = 0.0
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        soma += x0 * y1 - x1 * y0
    return abs(soma) * 0.5


def calcular_perimetro_poligono(vertices: list[tuple[float, float]]) -> float:
    """Calcula o perímetro total de um polígono fechado."""
    n = len(vertices)
    if n < 2:
        return 0.0
    total = 0.0
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        total += math.hypot(x1 - x0, y1 - y0)
    return total


def ponto_no_poligono(
    x: float,
    y: float,
    vertices: list[tuple[float, float]],
    tolerancia: float = 1e-6,
) -> bool:
    """Verifica se (x, y) está dentro ou sobre a borda de um polígono (ray casting)."""
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        # Verifica se o ponto pertence ao segmento (borda)
        dx, dy = x1 - x0, y1 - y0
        comp2 = dx * dx + dy * dy
        if comp2 > 0:
            t = ((x - x0) * dx + (y - y0) * dy) / comp2
            if -tolerancia <= t <= 1.0 + tolerancia:
                px = x0 + max(0.0, min(1.0, t)) * dx
                py = y0 + max(0.0, min(1.0, t)) * dy
                if math.hypot(x - px, y - py) <= 1e-4:
                    return True

    dentro = False
    j = n - 1
    for i in range(n):
        xi, yi = vertices[i]
        xj, yj = vertices[j]
        cruza = (yi > y) != (yj > y)
        if cruza:
            x_inter = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < x_inter:
                dentro = not dentro
        j = i
    return dentro


def recortar_segmento_no_poligono(
    p0: tuple[float, float],
    p1: tuple[float, float],
    vertices: list[tuple[float, float]],
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Recorta um segmento horizontal ou vertical no interior de um polígono ortogonal."""
    x0, y0 = p0
    x1, y1 = p1
    n = len(vertices)
    ts: list[float] = [0.0, 1.0]

    eh_horizontal = abs(y1 - y0) < 1e-7 and abs(x1 - x0) > 1e-7
    eh_vertical = abs(x1 - x0) < 1e-7 and abs(y1 - y0) > 1e-7

    for i in range(n):
        ax, ay = vertices[i]
        bx, by = vertices[(i + 1) % n]
        if eh_horizontal and abs(ax - bx) < 1e-7:
            if min(ay, by) - 1e-7 <= y0 <= max(ay, by) + 1e-7:
                t = (ax - x0) / (x1 - x0)
                if 0.0 < t < 1.0:
                    ts.append(t)
        elif eh_vertical and abs(ay - by) < 1e-7:
            if min(ax, bx) - 1e-7 <= x0 <= max(ax, bx) + 1e-7:
                t = (ay - y0) / (y1 - y0)
                if 0.0 < t < 1.0:
                    ts.append(t)

    ts = sorted(set(round(t, 6) for t in ts))
    segmentos: list[tuple[tuple[float, float], tuple[float, float]]] = []
    for ta, tb in zip(ts, ts[1:]):
        if tb - ta < 1e-5:
            continue
        tm = 0.5 * (ta + tb)
        xm = x0 + tm * (x1 - x0)
        ym = y0 + tm * (y1 - y0)
        if ponto_no_poligono(xm, ym, vertices):
            pa = (round(x0 + ta * (x1 - x0), 3), round(y0 + ta * (y1 - y0), 3))
            pb = (round(x0 + tb * (x1 - x0), 3), round(y0 + tb * (y1 - y0), 3))
            segmentos.append((pa, pb))
    return segmentos


def gerar_malha_no_poligono(
    vertices: list[tuple[float, float]],
    malha_max_l: float,
    malha_max_w: float,
) -> dict[str, Any]:
    """Gera malha captora (Faraday) seguindo os eixos arquitetônicos da cobertura real."""
    xs = [p[0] for p in vertices]
    ys = [p[1] for p in vertices]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    larg_x = max_x - min_x
    larg_y = max_y - min_y

    # Eixos arquitetônicos reais da cobertura (calha principal y=14.02, transição núcleo y=9.00,
    # divisas do núcleo/asa x=8.05, x=13.25, x=19.15) complementados se malha_max < vão.
    eixos_x = [8.05, 13.25, 19.15]
    eixos_y = [9.00, 14.02]

    def _subdividir(lim_a: float, lim_b: float, fixos: list[float], passo_max: float) -> list[float]:
        pontos = sorted(set([lim_a] + [v for v in fixos if lim_a < v < lim_b] + [lim_b]))
        extras: list[float] = []
        for a, b in zip(pontos, pontos[1:]):
            n_sub = max(1, math.ceil((b - a) / passo_max))
            for k in range(1, n_sub):
                extras.append(round(a + k * (b - a) / n_sub, 3))
        return sorted(set([v for v in fixos if lim_a < v < lim_b] + extras))

    linhas_x = _subdividir(min_x, max_x, eixos_x, malha_max_l)
    linhas_y = _subdividir(min_y, max_y, eixos_y, malha_max_w)

    segmentos: list[tuple[tuple[float, float], tuple[float, float]]] = []
    # Contorno perimetral da cobertura
    for i in range(len(vertices)):
        segmentos.append((vertices[i], vertices[(i + 1) % len(vertices)]))

    # Condutores internos verticais recortados no polígono real (contornando núcleo elevado x=8.05..13.25, y=0..9)
    for x in linhas_x:
        for pa, pb in recortar_segmento_no_poligono((x, min_y), (x, max_y), vertices):
            if 8.05 < x < 13.25 and min(pa[1], pb[1]) < 9.0:
                if max(pa[1], pb[1]) > 9.0:
                    segmentos.append(((x, 9.0), (x, max(pa[1], pb[1]))))
            else:
                segmentos.append((pa, pb))

    # Condutores internos horizontais recortados no polígono real
    for y in linhas_y:
        for pa, pb in recortar_segmento_no_poligono((min_x, y), (max_x, y), vertices):
            if y < 9.0 and min(pa[0], pb[0]) < 13.25 and max(pa[0], pb[0]) > 8.05:
                if max(pa[0], pb[0]) > 13.25:
                    segmentos.append(((13.25, y), (max(pa[0], pb[0]), y)))
            else:
                segmentos.append((pa, pb))

    # Anel periférico independente no topo do Núcleo Elevado (C. Máquinas / Platô / Escada)
    nucleo = [(8.05, 0.00), (13.25, 0.00), (13.25, 9.00), (8.05, 9.00)]
    for i in range(len(nucleo)):
        segmentos.append((nucleo[i], nucleo[(i + 1) % len(nucleo)]))

    metragem_total = sum(
        math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segmentos
    )

    mod_x = len(linhas_x) + 1
    mod_y = len(linhas_y) + 1
    dx = larg_x / mod_x
    dy = larg_y / mod_y

    return {
        "segmentos": segmentos,
        "modulos_LxW": (mod_x, mod_y),
        "dimensao_projetada_malha_m": (dx, dy),
        "metragem_total_m": metragem_total,
    }


def _amostrar_perimetro(
    vertices: list[tuple[float, float]],
    num_pontos: int,
) -> list[tuple[float, float]]:
    """Distribui `num_pontos` uniformemente ao longo do perímetro do polígono."""
    arestas = []
    perim = 0.0
    n = len(vertices)
    for i in range(n):
        a = vertices[i]
        b = vertices[(i + 1) % n]
        comp = math.hypot(b[0] - a[0], b[1] - a[1])
        arestas.append((a, b, comp))
        perim += comp

    passo = perim / max(1, num_pontos)
    pontos: list[tuple[float, float]] = []
    for k in range(num_pontos):
        alvo = k * passo
        acum = 0.0
        for a, b, comp in arestas:
            if acum + comp >= alvo - 1e-6:
                fator = (alvo - acum) / comp if comp > 0 else 0.0
                fator = max(0.0, min(1.0, fator))
                pontos.append((a[0] + fator * (b[0] - a[0]), a[1] + fator * (b[1] - a[1])))
                break
            acum += comp
    return pontos


def selecionar_descidas_em_pilares_reais(
    num_descidas: int,
    usar_pilares_naturais: bool,
) -> list[dict[str, Any]]:
    """Seleciona `num_descidas` distribuídas pelo perímetro da torre real.

    Quando `usar_pilares_naturais=True`, associa cada descida ao pilar estrutural real
    mais próximo (evitando duplicidades sempre que possível); caso contrário, distribui
    prumadas externas uniformemente sobre o contorno real da cobertura.
    """
    alvos = _amostrar_perimetro(POLIGONO_COBERTURA_M, num_descidas)
    candidatos = [p for p in PILARES_TORRE_M if p["perimetro"]]
    if not usar_pilares_naturais or not candidatos:
        return [
            {
                "rotulo": f"D{idx + 1}",
                "x": round(pt[0], 2),
                "y": round(pt[1], 2),
                "pilar_ref": "Externa",
            }
            for idx, pt in enumerate(alvos)
        ]

    usados: set[str] = set()
    resultado: list[dict[str, Any]] = []
    for idx, (ax, ay) in enumerate(alvos):
        disponiveis = [p for p in candidatos if p["id"] not in usados]
        pool = disponiveis if disponiveis else candidatos
        escolhido = min(pool, key=lambda p: math.hypot(p["x"] - ax, p["y"] - ay))
        usados.add(escolhido["id"])
        resultado.append(
            {
                "rotulo": f"D{idx + 1} ({escolhido['id']})",
                "x": escolhido["x"],
                "y": escolhido["y"],
                "pilar_ref": escolhido["id"],
            }
        )
    return resultado


def expandir_poligono_externo(
    vertices: list[tuple[float, float]],
    afastamento_m: float = 1.0,
) -> list[tuple[float, float]]:
    """Gera contorno expandido ortogonalmente/radialmente para anel de aterramento externo."""
    cx = sum(p[0] for p in vertices) / len(vertices)
    cy = sum(p[1] for p in vertices) / len(vertices)
    expandido: list[tuple[float, float]] = []
    for x, y in vertices:
        dx = x - cx
        dy = y - cy
        sx = afastamento_m if dx >= 0 else -afastamento_m
        sy = afastamento_m if dy >= 0 else -afastamento_m
        expandido.append((round(x + sx, 2), round(y + sy, 2)))
    return expandido


def gerar_interligacoes_subsolo(
    pontos_descidas: list[dict[str, Any]],
    bep_xy: tuple[float, float] = (8.90, 12.75),
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Gera as interligações da malha de fundação/subsolo ligando todas as CIs e o BEP ao anel."""
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    # Eixos internos principais de vigas baldrame / cabo 50 mm² no Subsolo
    segs.append(((0.05, 16.60), (30.40, 16.60)))
    segs.append(((0.05, 6.80), (30.10, 6.80)))
    segs.append(((13.03, 0.00), (13.03, 26.65)))
    segs.append(((24.73, -4.65), (24.73, 26.65)))
    # Ligação BEP <-> Grupo Gerador <-> malha
    segs.append(((7.65, 12.75), bep_xy))
    segs.append((bep_xy, (13.03, 12.75)))
    # Garante ramal de cada CI até o eixo/anel mais próximo
    for pt in pontos_descidas:
        px, py = pt["x"], pt["y"]
        # Conecta ao segmento horizontal y=16.60 ou y=6.80 ou borda inferior mais próxima
        alvo_y = 16.60 if abs(py - 16.60) <= abs(py - 6.80) else 6.80
        if py < 2.0:
            alvo_y = 0.0
        segs.append(((px, py), (px, alvo_y)))
    return segs


AREA_COBERTURA_REAL_M2: float = calcular_area_poligono(POLIGONO_COBERTURA_M)
PERIMETRO_COBERTURA_REAL_M: float = calcular_perimetro_poligono(POLIGONO_COBERTURA_M)
AREA_SUBSOLO_REAL_M2: float = calcular_area_poligono(POLIGONO_SUBSOLO_M)
PERIMETRO_SUBSOLO_REAL_M: float = calcular_perimetro_poligono(POLIGONO_SUBSOLO_M)
AREA_TERRENO_REAL_M2: float = calcular_area_poligono(POLIGONO_TERRENO_M)
