# TDE 2 — Máquinas de Estado Finito e Gramáticas

**Aluno:** Pedro Alessandrini Braiti
**Disciplina:** Compiladores
**Professor:** Frank Coelho de Alcantara
**Data:** 28/04/2026
**Repositório com o código-fonte:** https://github.com/pedrobraiti/TDE2-compiladores

---

## Questão 1 — Diagramas de transição das MEFDs

> Faça os diagramas de transição Máquinas de Estados Finitos Determinísticas
> (MEFD-0, MEFD-1, MEFD-2, MEFD-3, MEFD-4) para reconhecer cada uma das
> seguintes linguagens.

Em todas as máquinas o alfabeto é **Σ = {0, 1}**, o estado inicial é apontado pela seta rotulada "início" e os estados de aceitação são representados por **círculo duplo**. Estados nomeados `qd` são estados-armadilha (dead/sink) — uma vez atingidos, a cadeia será rejeitada.

### a) MEFD-0 — L₀ = { x ∈ {0,1}* | cada 0 em x é seguido por pelo menos um 1 }

A interpretação adotada (consistente com os exemplos dados — `010111`, `1111`, `01110111011`) é a de que **todo 0 deve ser imediatamente seguido por um 1**. Logo, cadeias terminadas em 0 ou contendo `00` são rejeitadas.

| | δ(_, 0) | δ(_, 1) |
|---|---|---|
| → **q0** ✓ | q1 | q0 |
| q1 | qd | q0 |
| qd | qd | qd |

![MEFD-0](diagramas/MEFD-0.png)

**Aceitação:** `q0` (estado inicial e único de aceitação).
**Justificativa:** sempre que um `0` for lido, a máquina vai para `q1` ("dívida pendente: preciso ver um 1"). Se o próximo símbolo for `1`, volta a `q0` (dívida quitada). Se for `0`, cai em `qd` (dívida quebrada). A cadeia vazia é aceita porque parte de `q0`.

### b) MEFD-1 — L₁ = { x ∈ {0,1}* | x termina com 00 }

| | δ(_, 0) | δ(_, 1) |
|---|---|---|
| → q0 | q1 | q0 |
| q1 | q2 | q0 |
| **q2** ✓ | q2 | q0 |

![MEFD-1](diagramas/MEFD-1.png)

**Aceitação:** apenas `q2`.
**Justificativa:** o estado representa "quantos 0s consecutivos vi por último": q0 = nenhum, q1 = um, q2 = dois ou mais. Qualquer `1` reseta a contagem. A cadeia só é aceita se terminar em `q2`.

### c) MEFD-2 — L₂ = { x ∈ {0,1}* | x contém exatamente 3 zeros }

| | δ(_, 0) | δ(_, 1) |
|---|---|---|
| → q0 | q1 | q0 |
| q1 | q2 | q1 |
| q2 | q3 | q2 |
| **q3** ✓ | q4 | q3 |
| q4 | q4 | q4 |

![MEFD-2](diagramas/MEFD-2.png)

**Aceitação:** apenas `q3`.
**Justificativa:** os estados `q0..q3` contam de 0 a 3 zeros lidos. `q4` é a armadilha disparada pelo quarto zero — qualquer cadeia que passe por ela é rejeitada para sempre. Os 1s não alteram a contagem (auto-laço em todos os estados).

### d) MEFD-3 — L₃ = { x ∈ {0,1}* | x inicia com 1 }

| | δ(_, 0) | δ(_, 1) |
|---|---|---|
| → q0 | qd | q1 |
| **q1** ✓ | q1 | q1 |
| qd | qd | qd |

![MEFD-3](diagramas/MEFD-3.png)

**Aceitação:** apenas `q1`.
**Justificativa:** se o primeiro símbolo for `1`, a máquina entra em `q1` e nunca mais sai (autoaceitação para qualquer sufixo). Se o primeiro for `0`, cai em `qd` permanentemente. A cadeia vazia é rejeitada porque `q0` não é de aceitação.

### e) MEFD-4 — L₄ = { x ∈ {0,1}* | x não começa com 1 }

| | δ(_, 0) | δ(_, 1) |
|---|---|---|
| → **q0** ✓ | q1 | qd |
| **q1** ✓ | q1 | q1 |
| qd | qd | qd |

![MEFD-4](diagramas/MEFD-4.png)

**Aceitação:** `q0` e `q1`.
**Justificativa:** a cadeia vazia satisfaz "não começa com 1" (vacuamente), então `q0` precisa ser de aceitação. Se o primeiro símbolo for `0`, vai a `q1` (também de aceitação) e o restante é livre. Se for `1`, cai em `qd` permanentemente.

---

## Questão 2 — Implementação dos simuladores

> Implemente, utilizando a linguagem C, C++ ou Python um programa capaz de
> simular cada uma destas máquinas. Observe que a simulação precisa ser da
> máquina (estados e transições), não de um programa equivalente.

### Decisões de projeto

A implementação foi feita em **Python 3.12+** (testada em Python 3.14). O ponto crucial do enunciado — *"a simulação precisa ser da máquina (estados e transições) não de um programa equivalente"* — foi respeitado da seguinte forma:

- A classe `MEFD` em `src/dfa.py` é uma 5-tupla formal: estados, alfabeto, função de transição (dicionário `(estado, símbolo) → estado`), estado inicial e estados de aceitação.
- O método `executar(entrada)` consome a cadeia **um símbolo por vez** e percorre a função de transição `δ`. Não há regex, contagem nativa de Python ou comparação direta de sufixos — o veredito sai exclusivamente de o estado final pertencer ou não ao conjunto de aceitação.
- Cada uma das cinco MEFDs é declarada em `src/automatos.py` apenas com seus estados e transições — não há lógica imperativa específica de cada linguagem.
- O construtor da `MEFD` valida que a função de transição é **total** (todo par estado×símbolo tem destino), o que é exigido por uma MEFD.

### Estrutura do projeto

```
TDE2-compiladores/
├── src/
│   ├── dfa.py               # classe genérica MEFD (simulador formal)
│   ├── automatos.py         # definições de MEFD-0..MEFD-4
│   ├── main.py              # CLI: demo e modo interativo
│   └── gerar_diagramas.py   # geração das imagens dos diagramas
├── tests/
│   └── test_automatos.py    # 58 casos com pytest
├── diagramas/               # PNGs gerados
├── respostas/               # este documento (md) e o PDF de entrega
└── enunciado/               # PDF original do TDE
```

### Como executar

```bash
# Cria e ativa o venv (Windows PowerShell)
python -m venv .venv
& ".venv\Scripts\Activate.ps1"
pip install -r requirements.txt

# Roda a bateria de exemplos
python src/main.py

# Modo interativo — escolhe a máquina e digita cadeias
python src/main.py --interativo

# Roda a suíte de testes
python -m pytest tests/ -v

# Regera os diagramas das máquinas
python src/gerar_diagramas.py
```

### Núcleo do simulador (trecho de `src/dfa.py`)

```python
def executar(self, entrada: str) -> tuple[str, list[tuple[str, str, str]]]:
    """Executa a máquina sobre a entrada.

    Retorna o estado final atingido e o traço completo da execução
    (lista de triplas (estado_atual, simbolo, proximo_estado)).
    """
    for simbolo in entrada:
        if simbolo not in self.alfabeto:
            raise SimboloForaDoAlfabeto(...)

    estado_atual = self.estado_inicial
    traco = []
    for simbolo in entrada:
        proximo = self.transicoes[(estado_atual, simbolo)]
        traco.append((estado_atual, simbolo, proximo))
        estado_atual = proximo
    return estado_atual, traco

def aceita(self, entrada: str) -> bool:
    estado_final, _ = self.executar(entrada)
    return estado_final in self.estados_de_aceitacao
```

### Exemplo de saída do simulador

Para a cadeia `01110111011` na MEFD-0:

```
'01110111011'  ->  ACEITA   [estado final: q0]
  traço: q0 --0-> q1 --1-> q0 --1-> q0 --1-> q0 --0-> q1
         --1-> q0 --1-> q0 --1-> q0 --0-> q1 --1-> q0 --1-> q0
```

### Resultados dos testes

A suíte `tests/test_automatos.py` contém **58 casos** entre cadeias aceitas e rejeitadas para as cinco máquinas, mais testes de traço e de validação de alfabeto. Todos passam:

```
58 passed in 0.09s
```

---

## Questão 3 — A hierarquia de Chomsky

> Explique a hierarquia de Chomsky para as gramáticas, destacando as
> características de cada uma, notadamente no que se refere às limitações
> impostas à criação de regras de produção. Importante, você precisa explicar
> a formação das regras de produção para cada uma das gramáticas na hierarquia
> de Chomsky com exemplos práticos.

### Visão geral

Em 1956 Noam Chomsky propôs uma classificação das gramáticas formais em quatro **tipos** (0, 1, 2 e 3), organizados em uma hierarquia estritamente inclusiva:

```
Tipo 3 (Regular)  ⊂  Tipo 2 (Livre de Contexto)  ⊂  Tipo 1 (Sensível ao Contexto)  ⊂  Tipo 0 (Irrestrita)
```

Toda gramática é definida por uma 4-tupla **G = (V, Σ, P, S)** onde:

- **V** é o conjunto finito de *variáveis* (não-terminais), normalmente em maiúsculas;
- **Σ** é o conjunto finito de *terminais*, normalmente em minúsculas;
- **P** é o conjunto de *regras de produção*, da forma `α → β`;
- **S ∈ V** é o símbolo de partida.

A diferença entre os tipos está exatamente em **quais formatos são permitidos para α e β nas regras de produção**. Cada restrição adicional troca poder expressivo por tratabilidade computacional.

---

### Tipo 0 — Gramáticas Irrestritas (recursivamente enumeráveis)

**Forma das regras:** `α → β`, com `α ∈ (V ∪ Σ)*` contendo pelo menos uma variável e `β ∈ (V ∪ Σ)*` qualquer.

**Limitações:** praticamente nenhuma — a única exigência é que o lado esquerdo tenha pelo menos um não-terminal. `α` pode ser maior, igual ou menor que `β`, e não há restrição sobre o entorno em que se aplica.

**Reconhecedor equivalente:** Máquina de Turing.
**Decidibilidade:** o problema de pertinência (`w ∈ L(G)`?) é **semi-decidível** — pode rodar para sempre.

**Exemplo prático.** Linguagem `L = { aⁿbⁿcⁿ | n ≥ 1 }`. Não é livre de contexto, mas é gerável por Tipo 0 (na verdade até por Tipo 1, abaixo). Uma gramática Tipo 0 que a gera:

```
S      → aSBC | aBC
CB     → HB
HB     → HC
HC     → BC
aB     → ab
bB     → bb
bC     → bc
cC     → cc
```

A regra `CB → HB` é caracteristicamente Tipo 0 (e também Tipo 1 — ver seguir): substitui dois símbolos por outros dois, dependendo do contexto local da derivação.

---

### Tipo 1 — Gramáticas Sensíveis ao Contexto (Context-Sensitive)

**Forma das regras:** `αAβ → αγβ`, onde `A ∈ V`, `α, β ∈ (V ∪ Σ)*`, e `γ ∈ (V ∪ Σ)⁺` (não-vazio). Equivalentemente, qualquer regra `α → β` com `|β| ≥ |α|` (gramática *não-comprimente*) e, opcionalmente, a regra `S → ε` se `S` não aparece no lado direito de nenhuma outra regra.

**Limitações:** o lado direito **nunca pode ser menor** que o esquerdo (com a exceção controlada de `S → ε` para permitir a cadeia vazia). O nome "sensível ao contexto" vem do fato de que `A` só é reescrito como `γ` quando estiver entre `α` e `β`.

**Reconhecedor equivalente:** Autômato Linearmente Limitado (LBA — uma Máquina de Turing cuja fita é proporcional ao tamanho da entrada).
**Decidibilidade:** pertinência é **decidível**, embora PSPACE-completa.

**Exemplo prático.** Linguagem `L = { aⁿbⁿcⁿ | n ≥ 1 }` — clássico exemplo que **não** é livre de contexto (provável pelo lema do bombeamento) mas **é** sensível ao contexto. A gramática anterior também serve aqui (todas as regras são não-comprimentes).

Outro exemplo de regra sensível ao contexto: `xAy → xBy` permite reescrever `A` como `B` **somente se** estiver imediatamente entre um `x` e um `y` na forma sentencial corrente.

---

### Tipo 2 — Gramáticas Livres de Contexto (Context-Free, GLC)

**Forma das regras:** `A → β`, com `A ∈ V` (um único não-terminal no lado esquerdo) e `β ∈ (V ∪ Σ)*`.

**Limitações:** o lado esquerdo **deve ser exatamente um não-terminal**. Daí o nome "livre de contexto" — não importa o que estiver ao redor de `A`, ele pode ser substituído por `β`.

**Reconhecedor equivalente:** Autômato com Pilha (PDA).
**Decidibilidade:** pertinência decidível em tempo polinomial (O(n³) com CYK; O(n) para subclasses como LL(k), LR(k)).

**Importância prática:** é a classe usada para descrever a **sintaxe da maior parte das linguagens de programação** (parsers ANTLR, Bison, yacc geram parsers a partir de GLCs).

**Exemplo prático 1.** Linguagem `L = { aⁿbⁿ | n ≥ 0 }`:

```
S → aSb | ε
```

**Exemplo prático 2.** Expressões aritméticas com `+`, `*`, parênteses e identificadores:

```
E → E + T | T
T → T * F | F
F → ( E ) | id
```

Esse fragmento gera, por exemplo, `id + id * id` ou `( id + id ) * id`. A precedência de `*` sobre `+` está embutida na estrutura recursiva.

---

### Tipo 3 — Gramáticas Regulares

**Forma das regras (regular à direita):** `A → aB`, `A → a` ou `A → ε`, onde `A, B ∈ V` e `a ∈ Σ`. Existe variante regular à esquerda (`A → Ba`), mas não se pode misturar as duas formas dentro de uma mesma gramática sem perder a equivalência com autômatos finitos.

**Limitações:** lado esquerdo de cada regra é **um único não-terminal**, e o lado direito tem no máximo **um terminal seguido (ou precedido) de no máximo um não-terminal**. Não há recursão central — apenas recursão à direita ou à esquerda.

**Reconhecedor equivalente:** Autômato Finito (DFA/NFA) — exatamente o tipo de máquina pedido nas Questões 1 e 2 deste TDE.
**Decidibilidade:** pertinência em tempo linear no tamanho da entrada.

**Importância prática:** é a classe das **expressões regulares** e de todo o trabalho de **análise léxica** (lex, flex, tokenizadores).

**Exemplo prático 1.** A mesma `L₁` da MEFD-1 (cadeias que terminam em `00`) escrita como gramática regular:

```
S → 0 S | 1 S | 1 A | 0 A
A → 0 B
B → 0 | 0 B | 1 S | 0 S
```

(Há gramáticas regulares mais elegantes para essa linguagem; o ponto é que ela existe.)

**Exemplo prático 2.** Identificadores ao estilo C — sequência iniciada por letra ou `_` seguida de letras, dígitos ou `_`:

```
S → l A | _ A      (l = qualquer letra)
A → l A | d A | _ A | l | d | _   (d = qualquer dígito)
```

### Por que a hierarquia importa para Compiladores

| Fase do compilador | Classe usada | Razão |
|---|---|---|
| **Análise léxica** | Tipo 3 (Regulares) | Tokens (identificadores, números, palavras-chave) são reconhecíveis por DFAs — rápido e simples. |
| **Análise sintática** | Tipo 2 (GLC) | Construções aninhadas (parênteses, blocos, expressões) exigem pilha — não são regulares. |
| **Análise semântica** | Acima de Tipo 2 | Regras como "variável precisa estar declarada antes de usada" são sensíveis ao contexto e geralmente são tratadas fora da gramática, com tabelas de símbolos. |

A escolha de subir um nível na hierarquia tem custo: **mais poder expressivo significa pior complexidade no parser**. Por isso usa-se a classe mais restrita que ainda dá conta do trabalho — Tipo 3 para léxico, Tipo 2 (e em geral subclasses LL/LR) para sintático.

---

*Pedro Alessandrini Braiti — Compiladores — 28/04/2026*
