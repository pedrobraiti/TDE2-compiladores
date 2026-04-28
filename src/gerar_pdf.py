"""Gera o PDF de entrega do TDE 2.

Saída: respostas/TDE2_PedroBraiti.pdf
Inclui: identificação do aluno, link para o repositório, enunciado de cada
questão na íntegra e as respostas correspondentes (texto + diagramas + código).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def _registrar_fontes_unicode() -> tuple[str, str]:
    """Registra DejaVu Sans/Mono no reportlab para suporte amplo a Unicode."""
    fontes_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVu", str(fontes_dir / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(fontes_dir / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Oblique", str(fontes_dir / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(
        TTFont("DejaVu-BoldOblique", str(fontes_dir / "DejaVuSans-BoldOblique.ttf"))
    )
    pdfmetrics.registerFontFamily(
        "DejaVu", normal="DejaVu", bold="DejaVu-Bold",
        italic="DejaVu-Oblique", boldItalic="DejaVu-BoldOblique",
    )
    pdfmetrics.registerFont(TTFont("DejaVuMono", str(fontes_dir / "DejaVuSansMono.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuMono-Bold", str(fontes_dir / "DejaVuSansMono-Bold.ttf")))
    pdfmetrics.registerFontFamily("DejaVuMono", normal="DejaVuMono", bold="DejaVuMono-Bold")
    return "DejaVu", "DejaVuMono"


FONTE_TEXTO, FONTE_MONO = _registrar_fontes_unicode()


RAIZ = Path(__file__).resolve().parent.parent
DIAGRAMAS = RAIZ / "diagramas"
SAIDA = RAIZ / "respostas" / "TDE2_PedroBraiti.pdf"

ALUNO = "Pedro Alessandrini Braiti"
DATA = "28/04/2026"
DISCIPLINA = "Compiladores"
PROFESSOR = "Frank Coelho de Alcantara"
LINK_REPO = "https://github.com/pedrobraiti/TDE2-compiladores"


def _estilos() -> dict:
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle(
            "titulo", parent=base["Title"], fontName=FONTE_TEXTO + "-Bold",
            fontSize=18, spaceAfter=8, alignment=TA_LEFT
        ),
        "subtitulo": ParagraphStyle(
            "subtitulo", parent=base["Heading2"], fontName=FONTE_TEXTO + "-Bold",
            fontSize=14, spaceBefore=12, spaceAfter=6
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontName=FONTE_TEXTO + "-Bold",
            fontSize=12, spaceBefore=10, spaceAfter=4
        ),
        "corpo": ParagraphStyle(
            "corpo", parent=base["BodyText"], fontName=FONTE_TEXTO,
            fontSize=10.5, leading=14, alignment=TA_JUSTIFY, spaceAfter=6
        ),
        "enunciado": ParagraphStyle(
            "enunciado", parent=base["BodyText"], fontName=FONTE_TEXTO,
            fontSize=10, leading=13, alignment=TA_JUSTIFY,
            leftIndent=14, rightIndent=14,
            backColor=colors.HexColor("#f4f4f4"),
            borderColor=colors.HexColor("#cccccc"), borderWidth=0.5,
            borderPadding=8, spaceAfter=10
        ),
        "codigo": ParagraphStyle(
            "codigo", parent=base["Code"], fontName=FONTE_MONO,
            fontSize=9, leading=11, leftIndent=6, rightIndent=6,
            backColor=colors.HexColor("#f7f7f7"),
            borderColor=colors.HexColor("#cccccc"), borderWidth=0.5,
            borderPadding=6
        ),
        "rodape_capa": ParagraphStyle(
            "rodape_capa", parent=base["BodyText"], fontName=FONTE_TEXTO,
            fontSize=10, leading=14
        ),
        "link": ParagraphStyle(
            "link", parent=base["BodyText"], fontName=FONTE_TEXTO,
            fontSize=11, leading=16, textColor=colors.HexColor("#1565c0")
        ),
    }


def _tabela_transicoes(linhas: list[list[str]]) -> Table:
    cabecalho = ["Estado", "δ(_, 0)", "δ(_, 1)"]
    dados = [cabecalho] + linhas
    tabela = Table(dados, colWidths=[3.5 * cm, 3.0 * cm, 3.0 * cm], hAlign="LEFT")
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1565c0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONTE_TEXTO + "-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), FONTE_MONO),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f4f4f4")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tabela


def _imagem_diagrama(arquivo: str, largura_cm: float = 15.0):
    caminho = DIAGRAMAS / arquivo
    img = Image(str(caminho))
    proporcao = img.imageHeight / img.imageWidth
    img.drawWidth = largura_cm * cm
    img.drawHeight = largura_cm * cm * proporcao
    img.hAlign = "CENTER"
    return img


def _enunciado_q1():
    return Paragraph(
        "Faça os diagramas de transição Máquinas de Estados Finitos Determinísticas "
        "(MEFD-0, MEFD-1, MEFD-2, MEFD-3, MEFD-4) para reconhecer cada uma das "
        "seguintes linguagens a seguir:<br/>"
        "<b>a)</b> L0 = { x | x ∈ {0,1}* e cada 0 em x é seguido por pelo menos um 1 }. "
        "Exemplos: 010111, 1111, 01110111011.<br/>"
        "<b>b)</b> L1 = { x | x ∈ {0,1}* e x termina com 00 };<br/>"
        "<b>c)</b> L2 = { x | x ∈ {0,1}* e x contém exatamente 3 zeros };<br/>"
        "<b>d)</b> L3 = { x | x ∈ {0,1}* e x inicia com 1 };<br/>"
        "<b>e)</b> L4 = { x | x ∈ {0,1}* e x não começa com 1 }.",
        E["enunciado"],
    )


def _enunciado_q2():
    return Paragraph(
        "Implemente, utilizando a linguagem C, C++ ou Python um programa capaz "
        "de simular cada uma destas máquinas. Observe que a simulação precisa "
        "ser da máquina (estados e transições) não de um programa equivalente.",
        E["enunciado"],
    )


def _enunciado_q3():
    return Paragraph(
        "Explique a hierarquia de Chomsky para as gramáticas, destacando as "
        "características de cada uma, notadamente no que se refere às "
        "limitações impostas à criação de regras de produção. Importante, "
        "você precisa explicar a formação das regras de produção para cada "
        "uma das gramáticas na hierarquia de Chomsky com exemplos práticos.",
        E["enunciado"],
    )


def _bloco_mefd(letra: str, nome: str, descricao: str,
                linhas_tabela: list[list[str]], imagem: str,
                justificativa: str) -> list:
    titulo = Paragraph(f"<b>{letra}) {nome}</b> &mdash; {descricao}", E["h3"])
    return [
        KeepTogether([
            titulo,
            _tabela_transicoes(linhas_tabela),
            Spacer(1, 0.2 * cm),
            _imagem_diagrama(imagem, largura_cm=14.5),
            Spacer(1, 0.15 * cm),
            Paragraph(justificativa, E["corpo"]),
            Spacer(1, 0.3 * cm),
        ])
    ]


def construir_documento() -> None:
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(SAIDA),
        pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="TDE 2 — Pedro Alessandrini Braiti",
        author=ALUNO,
    )

    story: list = []
    story += _capa()
    story.append(PageBreak())
    story += _questao_1()
    story.append(PageBreak())
    story += _questao_2()
    story.append(PageBreak())
    story += _questao_3()

    doc.build(story)
    print(f"PDF gerado: {SAIDA.relative_to(RAIZ)}")


def _capa() -> list:
    return [
        Paragraph("TDE 2 &mdash; Análise Léxica e Sintática", E["titulo"]),
        Paragraph("Máquinas de Estado Finito e Gramáticas", E["subtitulo"]),
        Spacer(1, 1.2 * cm),
        Paragraph(f"<b>Aluno:</b> {ALUNO}", E["rodape_capa"]),
        Paragraph(f"<b>Disciplina:</b> {DISCIPLINA}", E["rodape_capa"]),
        Paragraph(f"<b>Professor:</b> {PROFESSOR}", E["rodape_capa"]),
        Paragraph(f"<b>Data:</b> {DATA}", E["rodape_capa"]),
        Spacer(1, 0.6 * cm),
        Paragraph(
            f"<b>Link para o arquivo com as soluções:</b><br/>"
            f'<a href="{LINK_REPO}">{LINK_REPO}</a>',
            E["link"],
        ),
        Spacer(1, 1.0 * cm),
        Paragraph(
            "Este documento contém o enunciado integral de cada questão e as "
            "respostas correspondentes. O código-fonte completo, os diagramas "
            "em alta resolução e a suíte de testes encontram-se no repositório "
            "indicado acima.",
            E["corpo"],
        ),
    ]


def _questao_1() -> list:
    elementos: list = [Paragraph("Questão 1", E["subtitulo"]), _enunciado_q1()]

    elementos += _bloco_mefd(
        "a", "MEFD-0",
        "L₀ = { x ∈ {0,1}* | cada 0 é imediatamente seguido por pelo menos um 1 }",
        [
            ["→ q0 ✓", "q1", "q0"],
            ["q1", "qd", "q0"],
            ["qd", "qd", "qd"],
        ],
        "MEFD-0.png",
        "Sempre que um 0 for lido, a máquina vai para q1 — uma 'dívida pendente' "
        "esperando o 1. Se o próximo símbolo for 1, volta a q0 (dívida quitada); "
        "se for 0, cai em qd (dívida quebrada — rejeitada para sempre). A cadeia "
        "vazia é aceita por permanecer em q0.",
    )

    elementos += _bloco_mefd(
        "b", "MEFD-1", "L₁ = { x ∈ {0,1}* | x termina com 00 }",
        [
            ["→ q0", "q1", "q0"],
            ["q1", "q2", "q0"],
            ["q2 ✓", "q2", "q0"],
        ],
        "MEFD-1.png",
        "O estado representa quantos 0s consecutivos foram vistos por último: "
        "q0 = nenhum, q1 = um, q2 = dois ou mais. Qualquer 1 reseta a contagem. "
        "A cadeia só é aceita se a leitura terminar em q2.",
    )

    elementos += _bloco_mefd(
        "c", "MEFD-2", "L₂ = { x ∈ {0,1}* | x contém exatamente 3 zeros }",
        [
            ["→ q0", "q1", "q0"],
            ["q1", "q2", "q1"],
            ["q2", "q3", "q2"],
            ["q3 ✓", "q4", "q3"],
            ["q4", "q4", "q4"],
        ],
        "MEFD-2.png",
        "Os estados q0..q3 contam de 0 a 3 zeros lidos; q4 é a armadilha "
        "disparada pelo quarto zero. Os 1s não alteram a contagem (auto-laço "
        "em todos os estados), apenas os 0s avançam o contador.",
    )

    elementos += _bloco_mefd(
        "d", "MEFD-3", "L₃ = { x ∈ {0,1}* | x inicia com 1 }",
        [
            ["→ q0", "qd", "q1"],
            ["q1 ✓", "q1", "q1"],
            ["qd", "qd", "qd"],
        ],
        "MEFD-3.png",
        "Se o primeiro símbolo for 1, a máquina entra em q1 e nunca mais sai "
        "(autoaceitação para qualquer sufixo). Se o primeiro for 0, cai em qd "
        "permanentemente. A cadeia vazia é rejeitada porque q0 não é de aceitação.",
    )

    elementos += _bloco_mefd(
        "e", "MEFD-4", "L₄ = { x ∈ {0,1}* | x não começa com 1 }",
        [
            ["→ q0 ✓", "q1", "qd"],
            ["q1 ✓", "q1", "q1"],
            ["qd", "qd", "qd"],
        ],
        "MEFD-4.png",
        "A cadeia vazia satisfaz 'não começa com 1' (vacuamente), portanto q0 "
        "também é de aceitação. Se o primeiro símbolo for 0, vai a q1 (também "
        "de aceitação) e o restante é livre. Se for 1, cai em qd permanentemente.",
    )
    return elementos


def _questao_2() -> list:
    codigo_executar = (
        "def executar(self, entrada: str):\n"
        "    \"\"\"Executa a máquina sobre a entrada.\n"
        "    Retorna o estado final atingido e o traço completo da execução.\n"
        "    \"\"\"\n"
        "    for simbolo in entrada:\n"
        "        if simbolo not in self.alfabeto:\n"
        "            raise SimboloForaDoAlfabeto(...)\n"
        "\n"
        "    estado_atual = self.estado_inicial\n"
        "    traco = []\n"
        "    for simbolo in entrada:\n"
        "        proximo = self.transicoes[(estado_atual, simbolo)]\n"
        "        traco.append((estado_atual, simbolo, proximo))\n"
        "        estado_atual = proximo\n"
        "    return estado_atual, traco\n"
        "\n"
        "def aceita(self, entrada: str) -> bool:\n"
        "    estado_final, _ = self.executar(entrada)\n"
        "    return estado_final in self.estados_de_aceitacao"
    )

    estrutura = (
        "TDE2-compiladores/\n"
        " ├── src/\n"
        " │   ├── dfa.py               # classe genérica MEFD (simulador formal)\n"
        " │   ├── automatos.py         # definições de MEFD-0..MEFD-4\n"
        " │   ├── main.py              # CLI: demo e modo interativo\n"
        " │   └── gerar_diagramas.py   # geração das imagens dos diagramas\n"
        " ├── tests/\n"
        " │   └── test_automatos.py    # 58 casos com pytest\n"
        " ├── diagramas/               # PNGs gerados\n"
        " ├── respostas/               # este PDF e a versão markdown\n"
        " └── enunciado/               # PDF original do TDE"
    )

    saida_simulador = (
        "'01110111011'  ->  ACEITA   [estado final: q0]\n"
        "  traço: q0 --0-> q1 --1-> q0 --1-> q0 --1-> q0 --0-> q1\n"
        "         --1-> q0 --1-> q0 --1-> q0 --0-> q1 --1-> q0 --1-> q0"
    )

    return [
        Paragraph("Questão 2", E["subtitulo"]),
        _enunciado_q2(),
        Paragraph("Decisões de projeto", E["h3"]),
        Paragraph(
            "A implementação foi feita em <b>Python 3.12+</b> (testada em "
            "Python 3.14). O ponto crucial do enunciado &mdash; <i>'a simulação "
            "precisa ser da máquina (estados e transições), não de um programa "
            "equivalente'</i> &mdash; foi respeitado da seguinte forma:",
            E["corpo"],
        ),
        Paragraph(
            "&bull; A classe <b>MEFD</b> em <font face='DejaVuMono'>src/dfa.py</font> "
            "é uma 5-tupla formal: estados, alfabeto, função de transição "
            "(dicionário <font face='DejaVuMono'>(estado, símbolo) → estado</font>), "
            "estado inicial e estados de aceitação.",
            E["corpo"],
        ),
        Paragraph(
            "&bull; O método <font face='DejaVuMono'>executar(entrada)</font> consome "
            "a cadeia <b>um símbolo por vez</b> e percorre a função de transição "
            "δ. Não há regex, contagem nativa de Python ou comparação direta de "
            "sufixos &mdash; o veredito sai exclusivamente de o estado final "
            "pertencer (ou não) ao conjunto de aceitação.",
            E["corpo"],
        ),
        Paragraph(
            "&bull; Cada uma das cinco MEFDs é declarada em "
            "<font face='DejaVuMono'>src/automatos.py</font> apenas com seus "
            "estados e transições &mdash; não há lógica imperativa específica "
            "de cada linguagem.",
            E["corpo"],
        ),
        Paragraph(
            "&bull; O construtor da MEFD valida que a função de transição é "
            "<b>total</b> (todo par estado×símbolo tem destino), o que é exigido "
            "por uma MEFD.",
            E["corpo"],
        ),
        Paragraph("Estrutura do projeto", E["h3"]),
        Preformatted(estrutura, E["codigo"]),
        Spacer(1, 0.3 * cm),
        Paragraph("Núcleo do simulador (trecho de <font face='DejaVuMono'>src/dfa.py</font>)", E["h3"]),
        Preformatted(codigo_executar, E["codigo"]),
        Spacer(1, 0.3 * cm),
        Paragraph("Exemplo de saída", E["h3"]),
        Paragraph("Para a cadeia <font face='DejaVuMono'>01110111011</font> na MEFD-0:", E["corpo"]),
        Preformatted(saida_simulador, E["codigo"]),
        Spacer(1, 0.3 * cm),
        Paragraph("Resultado dos testes", E["h3"]),
        Paragraph(
            "A suíte <font face='DejaVuMono'>tests/test_automatos.py</font> contém "
            "<b>58 casos</b> entre cadeias aceitas e rejeitadas para as cinco "
            "máquinas, mais testes de traço e de validação de alfabeto. "
            "Todos passam:",
            E["corpo"],
        ),
        Preformatted("58 passed in 0.09s", E["codigo"]),
    ]


def _questao_3() -> list:
    return [
        Paragraph("Questão 3 — Hierarquia de Chomsky", E["subtitulo"]),
        _enunciado_q3(),
        Paragraph("Visão geral", E["h3"]),
        Paragraph(
            "Em 1956 Noam Chomsky propôs uma classificação das gramáticas formais "
            "em quatro <b>tipos</b> (0, 1, 2 e 3), organizados em uma hierarquia "
            "estritamente inclusiva:",
            E["corpo"],
        ),
        Preformatted(
            "Tipo 3 (Regular)  ⊂  Tipo 2 (Livre de Contexto)  ⊂  "
            "Tipo 1 (Sensível ao Contexto)  ⊂  Tipo 0 (Irrestrita)",
            E["codigo"],
        ),
        Paragraph(
            "Toda gramática é definida por uma 4-tupla <b>G = (V, Σ, P, S)</b> onde "
            "V é o conjunto de variáveis (não-terminais), Σ é o conjunto de "
            "terminais, P é o conjunto de regras de produção da forma α → β, e "
            "S ∈ V é o símbolo de partida. A diferença entre os tipos está "
            "exatamente em <b>quais formatos são permitidos para α e β nas regras</b>. "
            "Cada restrição adicional troca poder expressivo por tratabilidade "
            "computacional.",
            E["corpo"],
        ),
        Paragraph("Tipo 0 — Gramáticas Irrestritas", E["h3"]),
        Paragraph(
            "<b>Forma das regras:</b> α → β, com α contendo pelo menos uma "
            "variável e β qualquer. <b>Limitação:</b> praticamente nenhuma. "
            "<b>Reconhecedor:</b> Máquina de Turing. <b>Pertinência:</b> "
            "semi-decidível (pode rodar para sempre).",
            E["corpo"],
        ),
        Paragraph(
            "<b>Exemplo prático:</b> a linguagem L = { aⁿbⁿcⁿ | n ≥ 1 } pode ser "
            "gerada por uma gramática irrestrita. A regra característica do tipo "
            "<i>CB → HB</i> mostra a substituição de dois símbolos por outros "
            "dois, dependendo do contexto local da derivação:",
            E["corpo"],
        ),
        Preformatted(
            "S   → aSBC | aBC\n"
            "CB  → HB\n"
            "HB  → HC\n"
            "HC  → BC\n"
            "aB  → ab\n"
            "bB  → bb\n"
            "bC  → bc\n"
            "cC  → cc",
            E["codigo"],
        ),
        Paragraph("Tipo 1 — Gramáticas Sensíveis ao Contexto", E["h3"]),
        Paragraph(
            "<b>Forma das regras:</b> αAβ → αγβ, onde A é variável, α e β são "
            "cadeias quaisquer e γ é não-vazia. Equivalentemente: qualquer "
            "α → β com |β| ≥ |α| (gramática <i>não-comprimente</i>), com a "
            "exceção controlada de S → ε. <b>Limitação principal:</b> o lado "
            "direito nunca pode ser menor que o esquerdo. <b>Reconhecedor:</b> "
            "Autômato Linearmente Limitado (LBA). <b>Pertinência:</b> decidível "
            "(PSPACE-completa).",
            E["corpo"],
        ),
        Paragraph(
            "<b>Exemplo prático:</b> a mesma linguagem L = { aⁿbⁿcⁿ | n ≥ 1 } "
            "<b>não</b> é livre de contexto (pelo lema do bombeamento) mas é "
            "sensível ao contexto. A regra <i>xAy → xBy</i> reescreve A como B "
            "<b>somente se</b> estiver imediatamente entre x e y na forma "
            "sentencial corrente.",
            E["corpo"],
        ),
        Paragraph("Tipo 2 — Gramáticas Livres de Contexto (GLC)", E["h3"]),
        Paragraph(
            "<b>Forma das regras:</b> A → β, com A ∈ V (um único não-terminal "
            "no lado esquerdo) e β ∈ (V ∪ Σ)*. <b>Limitação:</b> o lado esquerdo "
            "deve ser <b>exatamente um não-terminal</b>. <b>Reconhecedor:</b> "
            "Autômato com Pilha (PDA). <b>Pertinência:</b> O(n³) com CYK e O(n) "
            "para subclasses LL(k) e LR(k).",
            E["corpo"],
        ),
        Paragraph(
            "<b>Importância:</b> é a classe usada para descrever a sintaxe da "
            "maioria das linguagens de programação. <b>Exemplos práticos:</b>",
            E["corpo"],
        ),
        Preformatted(
            "L = { aⁿbⁿ | n ≥ 0 }:\n"
            "    S → aSb | ε\n"
            "\n"
            "Expressões aritméticas (com precedência de * sobre +):\n"
            "    E → E + T | T\n"
            "    T → T * F | F\n"
            "    F → ( E ) | id",
            E["codigo"],
        ),
        Paragraph("Tipo 3 — Gramáticas Regulares", E["h3"]),
        Paragraph(
            "<b>Forma das regras (regular à direita):</b> A → aB, A → a ou A → ε, "
            "onde A, B ∈ V e a ∈ Σ. Existe variante regular à esquerda (A → Ba), "
            "mas não se pode misturar as duas formas dentro de uma mesma "
            "gramática sem perder a equivalência com autômatos finitos. "
            "<b>Limitação:</b> lado esquerdo é um único não-terminal e o lado "
            "direito tem no máximo um terminal seguido (ou precedido) de no "
            "máximo um não-terminal &mdash; sem recursão central. "
            "<b>Reconhecedor:</b> Autômato Finito (DFA/NFA), exatamente o tipo "
            "de máquina pedido nas Questões 1 e 2 deste TDE. "
            "<b>Pertinência:</b> linear no tamanho da entrada.",
            E["corpo"],
        ),
        Paragraph(
            "<b>Importância:</b> é a classe das expressões regulares e de toda "
            "a análise léxica (lex, flex, tokenizadores). <b>Exemplos práticos:</b>",
            E["corpo"],
        ),
        Preformatted(
            "Identificadores estilo C (l = letra, d = dígito):\n"
            "    S → l A | _ A\n"
            "    A → l A | d A | _ A | l | d | _\n"
            "\n"
            "Cadeias que terminam em 00 (mesma L₁ da MEFD-1):\n"
            "    S → 0 S | 1 S | 1 A | 0 A\n"
            "    A → 0 B\n"
            "    B → 0 | 0 B | 1 S | 0 S",
            E["codigo"],
        ),
        Paragraph("Por que a hierarquia importa para Compiladores", E["h3"]),
        Paragraph(
            "A análise léxica usa Tipo 3 (regulares) porque tokens como "
            "identificadores, números e palavras-chave são reconhecíveis por "
            "DFAs &mdash; rápido e simples. A análise sintática usa Tipo 2 (GLC) "
            "porque construções aninhadas (parênteses, blocos, expressões) "
            "exigem pilha. A análise semântica vai além de Tipo 2 (regras como "
            "'variável precisa estar declarada antes de usada' são sensíveis ao "
            "contexto) e em geral é tratada fora da gramática, com tabelas de "
            "símbolos. <b>A escolha de subir um nível na hierarquia tem custo:</b> "
            "mais poder expressivo significa pior complexidade no parser, por "
            "isso se usa a classe mais restrita que ainda dá conta do trabalho.",
            E["corpo"],
        ),
    ]


E = _estilos()


if __name__ == "__main__":
    construir_documento()
