"""Definições das cinco MEFDs pedidas no TDE 2.

Cada função abaixo devolve uma instância de :class:`MEFD` com os estados,
alfabeto e transições explícitos — sem usar regex ou contagens nativas
de Python para decidir aceitação.
"""

from dfa import MEFD


ALFABETO_BIN = frozenset({"0", "1"})


def construir_mefd_0() -> MEFD:
    """L0 = {x | x ∈ {0,1}* e cada 0 em x é seguido por pelo menos um 1}.

    Estratégia: três estados.
      - q0: estado inicial e de aceitação. Nenhum 0 pendente.
      - q1: acabei de ler um 0 e ainda preciso de um 1 imediatamente depois.
      - qd: estado-armadilha (dead). Vi 0 seguido de 0, ou cadeia terminou em 0.
    """
    estados = frozenset({"q0", "q1", "qd"})
    transicoes = {
        ("q0", "0"): "q1",
        ("q0", "1"): "q0",
        ("q1", "0"): "qd",
        ("q1", "1"): "q0",
        ("qd", "0"): "qd",
        ("qd", "1"): "qd",
    }
    return MEFD(
        nome="MEFD-0",
        estados=estados,
        alfabeto=ALFABETO_BIN,
        transicoes=transicoes,
        estado_inicial="q0",
        estados_de_aceitacao=frozenset({"q0"}),
        descricao="cada 0 deve ser imediatamente seguido por pelo menos um 1",
    )


def construir_mefd_1() -> MEFD:
    """L1 = {x | x ∈ {0,1}* e x termina com 00}.

    Estados: q0 (último símbolo não foi 0), q1 (último símbolo foi 0),
    q2 (últimos dois símbolos foram 00 — aceitação).
    """
    estados = frozenset({"q0", "q1", "q2"})
    transicoes = {
        ("q0", "0"): "q1",
        ("q0", "1"): "q0",
        ("q1", "0"): "q2",
        ("q1", "1"): "q0",
        ("q2", "0"): "q2",
        ("q2", "1"): "q0",
    }
    return MEFD(
        nome="MEFD-1",
        estados=estados,
        alfabeto=ALFABETO_BIN,
        transicoes=transicoes,
        estado_inicial="q0",
        estados_de_aceitacao=frozenset({"q2"}),
        descricao="cadeia que termina com 00",
    )


def construir_mefd_2() -> MEFD:
    """L2 = {x | x ∈ {0,1}* e x contém exatamente 3 zeros}.

    Cinco estados contam quantos 0s já foram lidos:
    q0..q3 representam 0..3 zeros; q4 é a armadilha (4 ou mais zeros).
    Apenas q3 aceita.
    """
    estados = frozenset({"q0", "q1", "q2", "q3", "q4"})
    transicoes = {
        ("q0", "0"): "q1", ("q0", "1"): "q0",
        ("q1", "0"): "q2", ("q1", "1"): "q1",
        ("q2", "0"): "q3", ("q2", "1"): "q2",
        ("q3", "0"): "q4", ("q3", "1"): "q3",
        ("q4", "0"): "q4", ("q4", "1"): "q4",
    }
    return MEFD(
        nome="MEFD-2",
        estados=estados,
        alfabeto=ALFABETO_BIN,
        transicoes=transicoes,
        estado_inicial="q0",
        estados_de_aceitacao=frozenset({"q3"}),
        descricao="cadeia com exatamente três 0s",
    )


def construir_mefd_3() -> MEFD:
    """L3 = {x | x ∈ {0,1}* e x inicia com 1}.

    Três estados: q0 inicial, q1 aceita (vi 1 como primeiro símbolo),
    qd armadilha (primeiro símbolo foi 0). A cadeia vazia não inicia
    com 1, portanto não é aceita.
    """
    estados = frozenset({"q0", "q1", "qd"})
    transicoes = {
        ("q0", "0"): "qd",
        ("q0", "1"): "q1",
        ("q1", "0"): "q1",
        ("q1", "1"): "q1",
        ("qd", "0"): "qd",
        ("qd", "1"): "qd",
    }
    return MEFD(
        nome="MEFD-3",
        estados=estados,
        alfabeto=ALFABETO_BIN,
        transicoes=transicoes,
        estado_inicial="q0",
        estados_de_aceitacao=frozenset({"q1"}),
        descricao="cadeia que começa com 1",
    )


def construir_mefd_4() -> MEFD:
    """L4 = {x | x ∈ {0,1}* e x não começa com 1}.

    A cadeia vazia satisfaz a condição (não tem primeiro símbolo, logo
    não começa com 1), por isso o estado inicial é também de aceitação.
    Três estados: q0 inicial-aceitação, q1 aceitação após 0, qd armadilha
    se o primeiro símbolo foi 1.
    """
    estados = frozenset({"q0", "q1", "qd"})
    transicoes = {
        ("q0", "0"): "q1",
        ("q0", "1"): "qd",
        ("q1", "0"): "q1",
        ("q1", "1"): "q1",
        ("qd", "0"): "qd",
        ("qd", "1"): "qd",
    }
    return MEFD(
        nome="MEFD-4",
        estados=estados,
        alfabeto=ALFABETO_BIN,
        transicoes=transicoes,
        estado_inicial="q0",
        estados_de_aceitacao=frozenset({"q0", "q1"}),
        descricao="cadeia que não começa com 1 (inclui a cadeia vazia)",
    )


def todas_as_maquinas() -> list[MEFD]:
    """Devolve todas as máquinas na ordem MEFD-0..MEFD-4."""
    return [
        construir_mefd_0(),
        construir_mefd_1(),
        construir_mefd_2(),
        construir_mefd_3(),
        construir_mefd_4(),
    ]
