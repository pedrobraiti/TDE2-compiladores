"""Testes de comportamento das cinco MEFDs.

Cada teste verifica casos que aceitam e que rejeitam — o que importa é o
veredito final, não como a máquina chega lá.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pytest

from automatos import (
    construir_mefd_0,
    construir_mefd_1,
    construir_mefd_2,
    construir_mefd_3,
    construir_mefd_4,
)


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("", True),
        ("1", True),
        ("11", True),
        ("01", True),
        ("010111", True),
        ("1111", True),
        ("01110111011", True),
        ("0", False),
        ("00", False),
        ("10", False),
        ("011010", False),
        ("100", False),
    ],
)
def test_mefd_0(entrada, esperado):
    maquina = construir_mefd_0()
    assert maquina.aceita(entrada) is esperado


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("00", True),
        ("100", True),
        ("0100", True),
        ("11100", True),
        ("000", True),
        ("", False),
        ("0", False),
        ("1", False),
        ("01", False),
        ("001", False),
        ("0010", False),
    ],
)
def test_mefd_1(entrada, esperado):
    maquina = construir_mefd_1()
    assert maquina.aceita(entrada) is esperado


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("000", True),
        ("0001", True),
        ("1000", True),
        ("01010101", False),
        ("10010", True),
        ("11000", True),
        ("100100100", False),
        ("", False),
        ("0", False),
        ("00", False),
        ("0000", False),
        ("000000", False),
        ("111", False),
    ],
)
def test_mefd_2(entrada, esperado):
    maquina = construir_mefd_2()
    assert maquina.aceita(entrada) is esperado


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("1", True),
        ("10", True),
        ("11", True),
        ("100000", True),
        ("110101", True),
        ("", False),
        ("0", False),
        ("01", False),
        ("0111", False),
        ("00", False),
    ],
)
def test_mefd_3(entrada, esperado):
    maquina = construir_mefd_3()
    assert maquina.aceita(entrada) is esperado


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        ("", True),
        ("0", True),
        ("00", True),
        ("01", True),
        ("0111", True),
        ("0101010", True),
        ("1", False),
        ("10", False),
        ("11", False),
        ("1000", False),
    ],
)
def test_mefd_4(entrada, esperado):
    maquina = construir_mefd_4()
    assert maquina.aceita(entrada) is esperado


def test_traco_passa_por_estados_corretos():
    """Sanidade: garante que a execução percorre estados na ordem certa."""
    maquina = construir_mefd_1()
    estado_final, traco = maquina.executar("100")
    assert estado_final == "q2"
    assert [t[2] for t in traco] == ["q0", "q1", "q2"]


def test_simbolo_invalido_levanta():
    from dfa import SimboloForaDoAlfabeto

    maquina = construir_mefd_0()
    with pytest.raises(SimboloForaDoAlfabeto):
        maquina.executar("01a")
