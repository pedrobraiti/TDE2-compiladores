# TDE 2 — Análise Léxica e Sintática

> Máquinas de Estado Finito e Gramáticas — Compiladores
> **Aluno:** Pedro Alessandrini Braiti
> **Professor:** Frank Coelho de Alcantara
> **Data:** 28/04/2026

Solução completa do TDE 2: cinco MEFDs (Máquinas de Estados Finitos Determinísticas) implementadas como simuladores reais (estados + transições, sem regex nem atalhos), diagramas de transição gerados programaticamente, suíte de testes com 58 casos e a resposta dissertativa sobre a Hierarquia de Chomsky.

## 📄 Documento de entrega (PDF)

A entrega oficial do TDE — com identificação, link para este repositório, enunciados na íntegra e todas as respostas — está em:

**[`respostas/TDE2_PedroBraiti.pdf`](respostas/TDE2_PedroBraiti.pdf)**

A versão Markdown das respostas (mais fácil de ler online) está em [`respostas/respostas.md`](respostas/respostas.md).

## Estrutura

```
TDE2-compiladores/
├── src/
│   ├── dfa.py               # classe genérica MEFD
│   ├── automatos.py         # MEFD-0..MEFD-4 (5-tuplas formais)
│   ├── main.py              # CLI: demo e modo interativo
│   ├── gerar_diagramas.py   # gera as imagens das 5 máquinas
│   └── gerar_pdf.py         # gera o PDF de entrega
├── tests/
│   └── test_automatos.py    # 58 casos com pytest
├── diagramas/               # MEFD-{0..4}.png
├── respostas/               # PDF de entrega + versão markdown
├── enunciado/               # PDF original do TDE
├── requirements.txt
└── README.md
```

## Como rodar

```bash
# Cria e ativa o virtualenv
python -m venv .venv

# Windows (PowerShell):
& ".venv\Scripts\Activate.ps1"
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt

# Demo: roda exemplos pré-definidos para as 5 MEFDs
python src/main.py

# Modo interativo
python src/main.py --interativo

# Suíte de testes (58 casos)
python -m pytest tests/ -v

# Regerar diagramas e PDF
python src/gerar_diagramas.py
python src/gerar_pdf.py
```

## Diagramas

| | Linguagem | Diagrama |
|---|---|---|
| **MEFD-0** | cada 0 é imediatamente seguido por pelo menos um 1 | [`diagramas/MEFD-0.png`](diagramas/MEFD-0.png) |
| **MEFD-1** | termina com 00 | [`diagramas/MEFD-1.png`](diagramas/MEFD-1.png) |
| **MEFD-2** | contém exatamente 3 zeros | [`diagramas/MEFD-2.png`](diagramas/MEFD-2.png) |
| **MEFD-3** | inicia com 1 | [`diagramas/MEFD-3.png`](diagramas/MEFD-3.png) |
| **MEFD-4** | não começa com 1 (inclui ε) | [`diagramas/MEFD-4.png`](diagramas/MEFD-4.png) |

## Sobre a simulação

O enunciado da Questão 2 é específico:
> *a simulação precisa ser da máquina (estados e transições) não de um programa equivalente.*

Esse requisito foi respeitado:

- A classe `MEFD` em [`src/dfa.py`](src/dfa.py) é a 5-tupla formal `(Q, Σ, δ, q₀, F)`.
- Cada MEFD em [`src/automatos.py`](src/automatos.py) declara apenas os seus estados e transições — não há lógica imperativa específica para cada linguagem.
- O método `executar` consome a cadeia **um símbolo por vez** percorrendo a função δ. O veredito é exclusivamente "estado final ∈ F?".
- Não há `re`, `str.endswith`, `str.count` ou qualquer atalho que reproduza o resultado por outro meio.
