"""Simulador genérico de Máquina de Estados Finita Determinística (MEFD/DFA).

A simulação reproduz o comportamento da máquina formal: conjunto de estados,
alfabeto, função de transição total, estado inicial e estados de aceitação.
A entrada é consumida símbolo a símbolo, percorrendo as transições — não há
qualquer atalho que reproduza o resultado por outro meio.
"""

from dataclasses import dataclass, field


class TransicaoIndefinida(Exception):
    """Levantada quando a função de transição não cobre (estado, símbolo)."""


class SimboloForaDoAlfabeto(Exception):
    """Levantada quando a entrada contém um símbolo fora do alfabeto."""


@dataclass(frozen=True)
class MEFD:
    """Máquina de Estados Finita Determinística.

    Atributos:
        nome: identificador da máquina (ex.: "MEFD-0").
        estados: conjunto finito de estados.
        alfabeto: conjunto finito de símbolos de entrada.
        transicoes: função δ: Estados × Alfabeto -> Estados, na forma de dict.
        estado_inicial: estado em que a máquina começa.
        estados_de_aceitacao: subconjunto de `estados` em que a entrada é aceita.
        descricao: linguagem reconhecida (texto humano).
    """

    nome: str
    estados: frozenset[str]
    alfabeto: frozenset[str]
    transicoes: dict[tuple[str, str], str]
    estado_inicial: str
    estados_de_aceitacao: frozenset[str]
    descricao: str = ""
    _trace: list[tuple[str, str, str]] = field(default_factory=list, compare=False)

    def __post_init__(self) -> None:
        self._validar_consistencia()

    def _validar_consistencia(self) -> None:
        if self.estado_inicial not in self.estados:
            raise ValueError(
                f"Estado inicial '{self.estado_inicial}' não pertence ao conjunto de estados."
            )
        if not self.estados_de_aceitacao.issubset(self.estados):
            raise ValueError("Há estados de aceitação fora do conjunto de estados.")
        for (estado, simbolo), destino in self.transicoes.items():
            if estado not in self.estados:
                raise ValueError(f"Transição parte de estado inexistente: {estado}.")
            if simbolo not in self.alfabeto:
                raise ValueError(f"Transição usa símbolo fora do alfabeto: {simbolo}.")
            if destino not in self.estados:
                raise ValueError(f"Transição leva a estado inexistente: {destino}.")
        for estado in self.estados:
            for simbolo in self.alfabeto:
                if (estado, simbolo) not in self.transicoes:
                    raise TransicaoIndefinida(
                        f"Função de transição incompleta em ({estado}, {simbolo})."
                    )

    def aceita(self, entrada: str) -> bool:
        """Retorna True se a máquina aceita a cadeia, False caso contrário."""
        estado_final, _ = self.executar(entrada)
        return estado_final in self.estados_de_aceitacao

    def executar(self, entrada: str) -> tuple[str, list[tuple[str, str, str]]]:
        """Executa a máquina sobre a entrada.

        Retorna o estado final atingido e o traço completo da execução
        (lista de triplas (estado_atual, simbolo, proximo_estado)).
        """
        for simbolo in entrada:
            if simbolo not in self.alfabeto:
                raise SimboloForaDoAlfabeto(
                    f"Símbolo '{simbolo}' não pertence ao alfabeto {sorted(self.alfabeto)}."
                )

        estado_atual = self.estado_inicial
        traco: list[tuple[str, str, str]] = []
        for simbolo in entrada:
            proximo = self.transicoes[(estado_atual, simbolo)]
            traco.append((estado_atual, simbolo, proximo))
            estado_atual = proximo
        return estado_atual, traco

    def descrever(self) -> str:
        """Devolve uma descrição formal da máquina."""
        partes = [
            f"{self.nome} — {self.descricao}",
            f"  Estados: {{{', '.join(sorted(self.estados))}}}",
            f"  Alfabeto: {{{', '.join(sorted(self.alfabeto))}}}",
            f"  Estado inicial: {self.estado_inicial}",
            f"  Estados de aceitação: {{{', '.join(sorted(self.estados_de_aceitacao))}}}",
            "  Transições:",
        ]
        for (estado, simbolo), destino in sorted(self.transicoes.items()):
            partes.append(f"    δ({estado}, {simbolo}) = {destino}")
        return "\n".join(partes)
