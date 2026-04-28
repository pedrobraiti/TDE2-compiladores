"""CLI para simular as cinco MEFDs do TDE 2.

Uso:
    python src/main.py                # roda a bateria de exemplos pré-definidos
    python src/main.py --interativo   # modo interativo: escolhe máquina e digita cadeias
"""

import argparse
import io
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
elif isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from automatos import todas_as_maquinas


CASOS_DEMO: dict[str, list[str]] = {
    "MEFD-0": ["", "010111", "1111", "01110111011", "0", "00", "10", "011010"],
    "MEFD-1": ["00", "100", "0100", "11100", "", "0", "1", "01", "0010"],
    "MEFD-2": ["000", "0001", "1000", "10010", "11000", "", "00", "0000", "111"],
    "MEFD-3": ["1", "10", "11", "100000", "110101", "", "0", "01", "0111"],
    "MEFD-4": ["", "0", "00", "0111", "0101010", "1", "10", "11", "1000"],
}


def _formatar_traco(traco: list[tuple[str, str, str]]) -> str:
    if not traco:
        return "(sem transições — cadeia vazia)"
    passos = [traco[0][0]]
    for _, simbolo, destino in traco:
        passos.append(f"--{simbolo}-> {destino}")
    return " ".join(passos)


def rodar_demo() -> None:
    for maquina in todas_as_maquinas():
        print("=" * 72)
        print(maquina.descrever())
        print("\nExemplos:")
        for entrada in CASOS_DEMO[maquina.nome]:
            estado_final, traco = maquina.executar(entrada)
            veredito = "ACEITA" if estado_final in maquina.estados_de_aceitacao else "REJEITA"
            entrada_repr = repr(entrada) if entrada else "ε (cadeia vazia)"
            print(f"  {entrada_repr:>30}  ->  {veredito:<8}  [estado final: {estado_final}]")
            print(f"      traço: {_formatar_traco(traco)}")
        print()


def rodar_interativo() -> None:
    maquinas = todas_as_maquinas()
    print("Máquinas disponíveis:")
    for i, m in enumerate(maquinas):
        print(f"  [{i}] {m.nome} — {m.descricao}")
    while True:
        escolha = input("\nDigite o índice da máquina (ou 'q' para sair): ").strip()
        if escolha.lower() in {"q", "quit", "sair"}:
            return
        try:
            idx = int(escolha)
            maquina = maquinas[idx]
        except (ValueError, IndexError):
            print("Índice inválido.")
            continue
        cadeia = input(f"Cadeia para {maquina.nome} (alfabeto {{0,1}}): ").strip()
        try:
            estado_final, traco = maquina.executar(cadeia)
        except Exception as exc:
            print(f"Erro: {exc}")
            continue
        veredito = "ACEITA" if estado_final in maquina.estados_de_aceitacao else "REJEITA"
        print(f"  Resultado: {veredito} (estado final: {estado_final})")
        print(f"  Traço: {_formatar_traco(traco)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Simulador das MEFDs do TDE 2.")
    parser.add_argument("--interativo", action="store_true", help="entra em modo interativo")
    args = parser.parse_args(argv)
    if args.interativo:
        rodar_interativo()
    else:
        rodar_demo()
    return 0


if __name__ == "__main__":
    sys.exit(main())
