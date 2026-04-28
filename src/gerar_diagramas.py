"""Gera os diagramas de transição das cinco MEFDs como arquivos PNG.

Usa apenas matplotlib para evitar dependência externa do Graphviz.
A posição dos estados é definida manualmente para cada máquina porque
um layout automático degrada a leitura quando há laços e arestas múltiplas.
"""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from automatos import todas_as_maquinas
from dfa import MEFD


SAIDA = Path(__file__).resolve().parent.parent / "diagramas"

POSICOES: dict[str, dict[str, tuple[float, float]]] = {
    "MEFD-0": {"q0": (0.0, 0.0), "q1": (3.0, 0.0), "qd": (1.5, -2.4)},
    "MEFD-1": {"q0": (0.0, 0.0), "q1": (3.0, 0.0), "q2": (6.0, 0.0)},
    "MEFD-2": {
        "q0": (0.0, 0.0),
        "q1": (2.5, 0.0),
        "q2": (5.0, 0.0),
        "q3": (7.5, 0.0),
        "q4": (10.0, 0.0),
    },
    "MEFD-3": {"q0": (0.0, 0.0), "q1": (3.0, 1.2), "qd": (3.0, -1.2)},
    "MEFD-4": {"q0": (0.0, 0.0), "q1": (3.0, 1.2), "qd": (3.0, -1.2)},
}

RAIO = 0.55


def _agrupar_arestas(maquina: MEFD) -> dict[tuple[str, str], list[str]]:
    """Une transições com o mesmo (origem, destino) — desenhamos uma seta com 'a,b'."""
    arestas: dict[tuple[str, str], list[str]] = defaultdict(list)
    for (origem, simbolo), destino in maquina.transicoes.items():
        arestas[(origem, destino)].append(simbolo)
    return arestas


def _desenhar_estado(ax, x: float, y: float, nome: str, aceitacao: bool) -> None:
    circulo = mpatches.Circle((x, y), RAIO, fill=True, facecolor="#f5f5f5",
                              edgecolor="#222", linewidth=1.6, zorder=3)
    ax.add_patch(circulo)
    if aceitacao:
        circulo_interno = mpatches.Circle((x, y), RAIO * 0.78, fill=False,
                                          edgecolor="#222", linewidth=1.4, zorder=4)
        ax.add_patch(circulo_interno)
    ax.text(x, y, nome, ha="center", va="center", fontsize=12,
            fontfamily="monospace", zorder=5)


def _desenhar_seta_inicial(ax, x: float, y: float) -> None:
    inicio = (x - RAIO - 1.0, y)
    fim = (x - RAIO - 0.05, y)
    seta = FancyArrowPatch(inicio, fim, arrowstyle="-|>", mutation_scale=14,
                           color="#1565c0", linewidth=1.6)
    ax.add_patch(seta)
    ax.text(inicio[0] - 0.1, y, "início", ha="right", va="center",
            fontsize=9, color="#1565c0")


def _desenhar_laco(ax, x: float, y: float, rotulo: str) -> None:
    """Desenha um laço acima do estado."""
    centro_x, centro_y = x, y + RAIO + 0.45
    laco = mpatches.Circle((centro_x, centro_y), 0.45, fill=False,
                           edgecolor="#222", linewidth=1.3, zorder=2)
    ax.add_patch(laco)
    seta = FancyArrowPatch(
        (centro_x + 0.30, centro_y - 0.32),
        (centro_x + 0.05, centro_y - RAIO + 0.05),
        arrowstyle="-|>", mutation_scale=12, color="#222", linewidth=1.3,
    )
    ax.add_patch(seta)
    ax.text(centro_x, centro_y + 0.55, rotulo, ha="center", va="center",
            fontsize=11, fontfamily="monospace")


def _ponto_na_borda(centro: tuple[float, float], alvo: tuple[float, float],
                    raio: float = RAIO) -> tuple[float, float]:
    dx = alvo[0] - centro[0]
    dy = alvo[1] - centro[1]
    distancia = math.hypot(dx, dy) or 1.0
    return (centro[0] + dx / distancia * raio, centro[1] + dy / distancia * raio)


def _desenhar_aresta(ax, origem_pos: tuple[float, float],
                     destino_pos: tuple[float, float],
                     rotulo: str, curvatura: float) -> None:
    inicio = _ponto_na_borda(origem_pos, destino_pos)
    fim = _ponto_na_borda(destino_pos, origem_pos)
    seta = FancyArrowPatch(
        inicio, fim,
        connectionstyle=f"arc3,rad={curvatura}",
        arrowstyle="-|>", mutation_scale=14, color="#222", linewidth=1.3, zorder=2,
    )
    ax.add_patch(seta)

    meio_x = (inicio[0] + fim[0]) / 2
    meio_y = (inicio[1] + fim[1]) / 2
    dx = fim[0] - inicio[0]
    dy = fim[1] - inicio[1]
    comprimento = math.hypot(dx, dy) or 1.0
    sinal = 1.0 if curvatura >= 0 else -1.0
    perpendicular_x = dy / comprimento * sinal
    perpendicular_y = -dx / comprimento * sinal
    deslocamento = 0.45 + abs(curvatura) * comprimento * 0.5
    rotulo_x = meio_x + perpendicular_x * deslocamento
    rotulo_y = meio_y + perpendicular_y * deslocamento
    ax.text(rotulo_x, rotulo_y, rotulo, ha="center", va="center",
            fontsize=11, fontfamily="monospace",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))


def _passa_por_outro_no(origem_pos: tuple[float, float],
                        destino_pos: tuple[float, float],
                        posicoes_outros: list[tuple[float, float]],
                        tolerancia: float = RAIO * 1.6) -> bool:
    """Verifica se a reta entre dois nós passa próxima de algum terceiro nó."""
    ox, oy = origem_pos
    dx, dy = destino_pos[0] - ox, destino_pos[1] - oy
    comprimento_quadrado = dx * dx + dy * dy
    if comprimento_quadrado == 0:
        return False
    for px, py in posicoes_outros:
        t = ((px - ox) * dx + (py - oy) * dy) / comprimento_quadrado
        if not (0.05 < t < 0.95):
            continue
        proj_x = ox + t * dx
        proj_y = oy + t * dy
        distancia = math.hypot(px - proj_x, py - proj_y)
        if distancia < tolerancia:
            return True
    return False


def desenhar(maquina: MEFD, caminho: Path) -> None:
    posicoes = POSICOES[maquina.nome]
    arestas = _agrupar_arestas(maquina)

    fig, ax = plt.subplots(figsize=(13, 7))
    ax.set_aspect("equal")
    ax.axis("off")

    _desenhar_seta_inicial(ax, *posicoes[maquina.estado_inicial])

    for (origem, destino), simbolos in arestas.items():
        rotulo = ", ".join(sorted(simbolos))
        if origem == destino:
            _desenhar_laco(ax, *posicoes[origem], rotulo)
        else:
            ida_volta = (destino, origem) in arestas and origem != destino
            outros = [pos for nome, pos in posicoes.items() if nome not in (origem, destino)]
            atravessa = _passa_por_outro_no(posicoes[origem], posicoes[destino], outros)
            if atravessa:
                curvatura = -0.5
            elif ida_volta:
                curvatura = 0.25
            else:
                curvatura = 0.0
            _desenhar_aresta(ax, posicoes[origem], posicoes[destino], rotulo, curvatura)

    for nome_estado, (x, y) in posicoes.items():
        _desenhar_estado(ax, x, y, nome_estado,
                         aceitacao=nome_estado in maquina.estados_de_aceitacao)

    titulo = f"{maquina.nome} — L = {{ {maquina.descricao} }}"
    ax.set_title(titulo, fontsize=13, pad=12)

    xs = [p[0] for p in posicoes.values()]
    ys = [p[1] for p in posicoes.values()]
    ax.set_xlim(min(xs) - 2.0, max(xs) + 2.0)
    ax.set_ylim(min(ys) - 2.0, max(ys) + 2.0)

    fig.tight_layout()
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    for maquina in todas_as_maquinas():
        caminho = SAIDA / f"{maquina.nome}.png"
        desenhar(maquina, caminho)
        print(f"gerado: {caminho.relative_to(SAIDA.parent)}")


if __name__ == "__main__":
    main()
