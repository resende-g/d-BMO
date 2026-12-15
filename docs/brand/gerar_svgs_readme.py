"""Gera as imagens do README a partir de código: o aparelho, o rosto e o mapa dos monorepos.

O rosto vem do firmware do d-BMO Body (body/firmware/rosto/rosto_faces.h), então o README
mostra os mesmos quadros que a tela do aparelho. Cores: docs/brand/DESIGN_TOKENS.md.

Uso, na raiz do repositório:
    python3 docs/brand/gerar_svgs_readme.py [body/firmware/rosto/rosto_faces.h]

Saída: docs/brand/assets/readme-hero.svg e docs/brand/assets/readme-monorepos.svg.
Só biblioteca padrão. Não depende de fonte externa: títulos são desenhados em blocos.
"""

import pathlib
import re
import sys
from xml.sax.saxutils import escape

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs/brand/assets"

# Tokens (DESIGN_TOKENS.md §1)
SILVER = "#D5D7D9"
SILVER_IND = "#AEB3B8"
RED = "#D92332"
RED_DARK = "#8F1722"
BLACK = "#090A0C"
GRAPHITE = "#24272B"
OFFWHITE = "#F2F0EB"

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"

# --------------------------------------------------------------------------- rosto


def ler_rostos(caminho: pathlib.Path) -> dict[str, list[tuple[list[str], int]]]:
    src = caminho.read_text()
    rostos = {}
    for nome, corpo in re.findall(r"const Frame ROSTO_(\w+)\[\] = \{(.*?)\n\};", src, re.S):
        quadros = []
        for linhas, ms in re.findall(r"\{\{(.*?)\},\s*(\d+)\}", corpo, re.S):
            grade = [
                "." * 16 if r == "VAZIO" else r.strip('"')
                for r in re.findall(r'"[.#+]{16}"|VAZIO', linhas)
            ]
            assert len(grade) == 12, (nome, len(grade))
            quadros.append((grade, int(ms)))
        rostos[nome] = quadros
    return rostos


# Roteiro do README (segundos em tela). Sem ALERT, ERROR ou OFFLINE: num loop parado
# assustariam e sugeririam um estado que o sistema não está vivendo (DESIGN_TOKENS §5).
ROTEIRO = [
    ("IDLE", 5.0),
    ("THINKING", 2.4),
    ("CURIOUS", 2.6),
    ("SCANNING", 2.4),
    ("ANALYZING", 2.4),
    ("SUCCESS", 2.6),
    ("IDLE", 3.5),
    ("HAPPY", 2.6),
]


def linha_do_tempo(rostos):
    """[(nome_do_estado, grade, segundos)] percorrendo os quadros de cada estado."""
    tl = []
    for estado, segura in ROTEIRO:
        quadros = rostos[estado]
        t, i = 0.0, 0
        while t < segura - 1e-9:
            grade, ms = quadros[i % len(quadros)]
            d = min(ms / 1000, segura - t)
            tl.append((estado, grade, d))
            t += d
            i += 1
    return tl


def caminho_blocos(linhas: list[str], char: str, bloco: float, x0=0.0, y0=0.0) -> str:
    """Um <path d> com um retângulo por sequência horizontal do caractere."""
    d = []
    for y, linha in enumerate(linhas):
        for m in re.finditer(re.escape(char) + "+", linha):
            w = (m.end() - m.start()) * bloco
            d.append(f"M{x0 + m.start() * bloco:g} {y0 + y * bloco:g}h{w:g}v{bloco:g}h-{w:g}z")
    return "".join(d)


def keyframes_visibilidade(nome: str, ativos: list[bool], duracoes: list[float]) -> str:
    """Keyframes de opacidade em degrau: 1 nos trechos ativos, 0 nos demais."""
    total = sum(duracoes)
    partes, t, anterior = [], 0.0, None
    for ativo, d in zip(ativos, duracoes):
        if ativo != anterior:
            partes.append(f"{t / total * 100:.3f}%{{opacity:{1 if ativo else 0}}}")
            anterior = ativo
        t += d
    if not partes[0].startswith("0.000%"):
        partes.insert(0, "0%{opacity:0}")
    partes.append(f"100%{{opacity:{1 if anterior else 0}}}")
    return f"@keyframes {nome}{{{''.join(partes)}}}"


def rosto_animado(rostos, x, y, bloco, prefixo="f"):
    """Grupos do rosto e o CSS que alterna entre eles. Devolve (svg, css, estados_svg_factory)."""
    tl = linha_do_tempo(rostos)
    total = sum(d for _, _, d in tl)
    duracoes = [d for _, _, d in tl]

    unicos: list[list[str]] = []
    idx = {}
    for _, grade, _ in tl:
        k = "".join(grade)
        if k not in idx:
            idx[k] = len(unicos)
            unicos.append(grade)

    svg, css = [], []
    for k, grade in enumerate(unicos):
        chave = "".join(grade)
        ativos = ["".join(g) == chave for _, g, _ in tl]
        nome = f"{prefixo}{k}"
        css.append(keyframes_visibilidade(nome, ativos, duracoes))
        css.append(f".{nome}{{opacity:0;animation:{nome} {total:.2f}s infinite steps(1,end)}}")
        verm = caminho_blocos(grade, "#", bloco, x, y)
        esc = caminho_blocos(grade, "+", bloco, x, y)
        svg.append(
            f"<g class='{nome}'>"
            + (f"<path fill='{RED_DARK}' d='{esc}'/>" if esc else "")
            + (f"<path filter='url(#brilho)' fill='#FF2E3F' opacity='.35' d='{verm}'/>" if verm else "")
            + (f"<path fill='{RED}' d='{verm}'/>" if verm else "")
            + "</g>"
        )
    # Sem movimento: fica o primeiro quadro do IDLE.
    css.append(
        "@media (prefers-reduced-motion:reduce){"
        + "".join(f".{prefixo}{k}{{animation:none}}" for k in range(len(unicos)))
        + f".{prefixo}0{{opacity:1}}}}"
    )

    def rotulos(xr, yr, tamanho, cor, prefixo_rotulo="s"):
        """Texto com o nome do estado, sincronizado com o rosto."""
        estados = list(dict.fromkeys(e for e, _ in ROTEIRO))
        out, regras = [], []
        for j, est in enumerate(estados):
            ativos = [e == est for e, _, _ in tl]
            nome = f"{prefixo_rotulo}{j}"
            regras.append(keyframes_visibilidade(nome, ativos, duracoes))
            regras.append(f".{nome}{{opacity:0;animation:{nome} {total:.2f}s infinite steps(1,end)}}")
            out.append(
                f"<text class='{nome}' x='{xr}' y='{yr}' font-family=\"{MONO}\" font-size='{tamanho}' "
                f"fill='{cor}' letter-spacing='2'>{est}</text>"
            )
        regras.append(
            "@media (prefers-reduced-motion:reduce){"
            + "".join(f".{prefixo_rotulo}{j}{{animation:none}}" for j in range(len(estados)))
            + f".{prefixo_rotulo}0{{opacity:1}}}}"
        )
        return "".join(out), "".join(regras)

    return "".join(svg), "".join(css), rotulos


# --------------------------------------------------------------------------- letras em blocos

FONTE = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "d": "....#|....#|.####|#...#|#...#|#...#|.####",
    "-": ".....|.....|.....|.###.|.....|.....|.....",
    " ": ".....|.....|.....|.....|.....|.....|.....",
}


def texto_blocos(texto: str, x: float, y: float, bloco: float, cor: str, espaco=1, extra="") -> tuple[str, float]:
    """Desenha o texto em blocos 5 × 7. Devolve (svg, largura)."""
    linhas = [""] * 7
    for i, ch in enumerate(texto):
        g = FONTE[ch].split("|")
        sep = "." * espaco if i < len(texto) - 1 else ""
        for r in range(7):
            linhas[r] += g[r] + sep
    d = caminho_blocos(linhas, "#", bloco, x, y)
    return f"<path fill='{cor}' {extra} d='{d}'/>", len(linhas[0]) * bloco


# --------------------------------------------------------------------------- aparelho


def aparelho(rosto_svg: str) -> str:
    """O d-BMO Body em vista frontal (CHARACTER_SPECIFICATION §2), em coordenadas 0..300 × 0..470."""
    p = []
    # gatilhos de ombro, atrás do corpo
    p.append(f"<rect x='22' y='6' width='78' height='30' rx='10' fill='{GRAPHITE}'/>")
    p.append(f"<rect x='200' y='6' width='78' height='30' rx='10' fill='{GRAPHITE}'/>")
    # sombra no chão
    p.append("<ellipse cx='150' cy='462' rx='120' ry='8' fill='#000' opacity='.55' filter='url(#sombra)'/>")
    # corpo prata
    p.append("<rect x='10' y='18' width='280' height='436' rx='34' fill='url(#prata)'/>")
    p.append("<rect x='10' y='18' width='280' height='436' rx='34' fill='none' stroke='#fff' stroke-opacity='.55' stroke-width='1.5'/>")
    p.append("<rect x='14' y='22' width='272' height='428' rx='31' fill='none' stroke='#000' stroke-opacity='.12'/>")
    p.append("<path d='M44 18h212' stroke='#fff' stroke-opacity='.8' stroke-width='2'/>")
    # moldura e tela 4:3 (16 × 12 blocos de 14 px = 224 × 168)
    p.append(f"<rect x='26' y='40' width='248' height='212' rx='16' fill='{BLACK}'/>")
    p.append(f"<rect x='38' y='62' width='224' height='168' fill='#050506'/>")
    p.append("<g clip-path='url(#tela)'>" + rosto_svg + "<rect x='38' y='62' width='224' height='168' fill='url(#varredura)'/>"
             "<rect x='38' y='62' width='224' height='168' fill='url(#reflexo)'/></g>")
    p.append(f"<circle cx='44' cy='51' r='2.5' fill='{RED}'/>")  # led de energia
    # cruz direcional
    p.append(f"<g fill='{GRAPHITE}'><rect x='44' y='292' width='20' height='60' rx='4'/><rect x='24' y='312' width='60' height='20' rx='4'/></g>")
    p.append("<circle cx='54' cy='322' r='5' fill='#000' opacity='.25'/>")
    # quatro botões em losango
    for cx, cy in ((246, 298), (222, 322), (270, 322), (246, 346)):
        p.append(f"<circle cx='{cx}' cy='{cy + 1.5}' r='12' fill='#000' opacity='.18'/>")
        p.append(f"<circle cx='{cx}' cy='{cy}' r='12' fill='{GRAPHITE}'/>")
        p.append(f"<circle cx='{cx - 3}' cy='{cy - 4}' r='3.5' fill='#fff' opacity='.12'/>")
    # select e start
    p.append(f"<rect x='122' y='300' width='22' height='8' rx='4' fill='{GRAPHITE}'/><rect x='156' y='300' width='22' height='8' rx='4' fill='{GRAPHITE}'/>")
    # analógicos
    for cx in (72, 228):
        p.append(f"<circle cx='{cx}' cy='402' r='26' fill='{SILVER_IND}' stroke='#000' stroke-opacity='.18'/>")
        p.append(f"<circle cx='{cx}' cy='402' r='18' fill='{GRAPHITE}'/>")
        p.append(f"<circle cx='{cx}' cy='402' r='12' fill='none' stroke='#fff' stroke-opacity='.10' stroke-width='3'/>")
    # grade de alto-falante
    for i in range(4):
        for j in range(3):
            p.append(f"<circle cx='{132 + i * 12}' cy='{388 + j * 12}' r='2.6' fill='{GRAPHITE}' opacity='.75'/>")
    return "".join(p)


DEFS_APARELHO = f"""
<linearGradient id='prata' x1='0' y1='0' x2='1' y2='1'>
  <stop offset='0' stop-color='#EEF0F2'/><stop offset='.35' stop-color='{SILVER}'/>
  <stop offset='.7' stop-color='{SILVER_IND}'/><stop offset='1' stop-color='#9AA0A6'/>
</linearGradient>
<linearGradient id='reflexo' x1='0' y1='0' x2='1' y2='1'>
  <stop offset='0' stop-color='#fff' stop-opacity='.07'/><stop offset='.45' stop-color='#fff' stop-opacity='0'/>
</linearGradient>
<pattern id='varredura' width='4' height='4' patternUnits='userSpaceOnUse'>
  <rect width='4' height='1' fill='#000' opacity='.35'/>
</pattern>
<clipPath id='tela'><rect x='38' y='62' width='224' height='168'/></clipPath>
<filter id='brilho' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='2.2'/></filter>
<filter id='sombra' x='-20%' y='-200%' width='140%' height='500%'><feGaussianBlur stdDeviation='6'/></filter>
"""


# --------------------------------------------------------------------------- hero


def gerar_hero(rostos) -> str:
    W, H = 960, 440
    rosto, css_rosto, rotulos = rosto_animado(rostos, 38, 62, 14)
    rot_svg, css_rot = rotulos(650, 373, 15, RED)

    partes = [
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' aria-labelledby='t d'>",
        "<title id='t'>d-BMO: BE MORE DARK</title>",
        "<desc id='d'>O aparelho d-BMO em vista frontal, com o rosto de pixels vermelhos do firmware "
        "alternando entre estados, ao lado do logotipo em blocos.</desc>",
        "<defs>",
        DEFS_APARELHO,
        f"<pattern id='pontos' width='24' height='24' patternUnits='userSpaceOnUse'><circle cx='1' cy='1' r='1' fill='{GRAPHITE}'/></pattern>",
        f"<radialGradient id='halo' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='{RED}' stop-opacity='.20'/><stop offset='1' stop-color='{RED}' stop-opacity='0'/></radialGradient>",
        f"<linearGradient id='fade' x1='0' x2='1'><stop offset='0' stop-color='{BLACK}' stop-opacity='0'/><stop offset='.5' stop-color='{BLACK}' stop-opacity='.0'/><stop offset='1' stop-color='{BLACK}' stop-opacity='.85'/></linearGradient>",
        "</defs>",
        f"<style>{css_rosto}{css_rot}</style>",
        f"<rect width='{W}' height='{H}' rx='18' fill='{BLACK}'/>",
        f"<rect width='{W}' height='{H}' rx='18' fill='url(#pontos)'/>",
        f"<rect width='{W}' height='{H}' rx='18' fill='url(#fade)'/>",
        "<ellipse cx='245' cy='190' rx='230' ry='190' fill='url(#halo)'/>",
        f"<g transform='translate(112 16) scale(.87)'>{aparelho(rosto)}</g>",
    ]
    # logotipo
    x0 = 470
    logo_d, wd = texto_blocos("d", x0, 96, 14, RED)
    logo_r, _ = texto_blocos("-BMO", x0 + wd + 14, 96, 14, OFFWHITE)
    partes += [logo_d, logo_r]
    sub, _ = texto_blocos("BE MORE DARK", x0 + 2, 226, 4.4, SILVER_IND, espaco=1)
    partes.append(sub)
    partes.append(
        f"<text x='{x0}' y='296' font-family=\"{SANS}\" font-size='22' fill='{OFFWHITE}'>"
        "Assistente pessoal de IA, local-first.</text>"
    )
    partes.append(
        f"<text x='{x0}' y='326' font-family=\"{SANS}\" font-size='16' fill='{SILVER_IND}'>"
        "Modular, auditável e sob controle do usuário.</text>"
    )
    partes.append(f"<rect x='{x0}' y='354' width='420' height='28' rx='6' fill='{GRAPHITE}'/>")
    partes.append(
        f"<text x='{x0 + 14}' y='372' font-family=\"{MONO}\" font-size='13' fill='{SILVER_IND}' letter-spacing='1'>"
        "estado do rosto</text>"
    )
    partes.append(f"<circle cx='636' cy='368' r='4' fill='{RED}'/>")
    partes.append(rot_svg)
    partes.append(
        f"<text x='{W - 24}' y='{H - 20}' text-anchor='end' font-family=\"{MONO}\" font-size='11' "
        f"fill='#4A4F55'>quadros: body/firmware/rosto/rosto_faces.h</text>"
    )
    partes.append("</svg>")
    return "\n".join(partes)


# --------------------------------------------------------------------------- mapa dos monorepos

ICONES = {
    # 12 × 12. '#' vermelho, '+' vermelho escuro, 'o' prata.
    "heart": [
        "............",
        "..##....##..",
        ".####..####.",
        "############",
        "############",
        "############",
        ".##########.",
        "..########..",
        "...######...",
        "....####....",
        ".....##.....",
        "............",
    ],
    "brain": [
        "....##.##...",
        "..###+#+##..",
        ".##+##+##+#.",
        ".#+###+####.",
        "####+#+#+###",
        "#+####+###+#",
        "###+##+##+##",
        ".####+#+###.",
        "..###+#+##..",
        "....######..",
        "......##....",
        "......##....",
    ],
    "body": [
        "..oooooooo..",
        ".oooooooooo.",
        ".o++++++++o.",
        ".o+#++++#+o.",
        ".o+#++++#+o.",
        ".o++####++o.",
        ".o++++++++o.",
        ".oooooooooo.",
        ".o#oooo##oo.",
        ".###ooo##oo.",
        ".o#oooooooo.",
        "..oooooooo..",
    ],
}


def grafo_icone() -> list[str]:
    """Ícone do Stomach: um grafo pequeno, nós 2 × 2 em vermelho e arestas em vermelho escuro."""
    grade = [["."] * 12 for _ in range(12)]
    nos = {"a": (5, 0), "b": (0, 4), "c": (10, 3), "d": (2, 10), "e": (9, 9)}
    arestas = ("ab", "ac", "bd", "ce", "de", "ae")
    for u, v in arestas:
        (x0, y0), (x1, y1) = (n + 0.5 for n in nos[u]), (n + 0.5 for n in nos[v])
        passos = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(passos + 1):
            t = i / passos
            grade[round(y0 + (y1 - y0) * t)][round(x0 + (x1 - x0) * t)] = "+"
    for x, y in nos.values():
        for dy in (0, 1):
            for dx in (0, 1):
                grade[y + dy][x + dx] = "#"
    return ["".join(r) for r in grade]


ICONES["stomach"] = grafo_icone()


def icone(nome, x, y, bloco):
    g = ICONES[nome]
    out = []
    for ch, cor in (("o", SILVER_IND), ("+", RED_DARK), ("#", RED)):
        d = caminho_blocos(g, ch, bloco, x, y)
        if d:
            out.append(f"<path fill='{cor}' d='{d}'/>")
    return "".join(out)


def cartao(x, y, w, h, nome_icone, titulo, pasta, linhas, destaque=False):
    p = [
        f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{GRAPHITE}' "
        f"stroke='{RED if destaque else '#3A3E44'}' stroke-width='{1.5 if destaque else 1}'/>",
        icone(nome_icone, x + 22, y + 22, 4),
    ]
    t, _ = texto_blocos(titulo, x + 84, y + 26, 3.4, OFFWHITE)
    p.append(t)
    p.append(
        f"<text x='{x + 84}' y='{y + 66}' font-family=\"{MONO}\" font-size='13' fill='{RED}'>{escape(pasta)}</text>"
    )
    for i, linha in enumerate(linhas):
        p.append(
            f"<text x='{x + 22}' y='{y + 102 + i * 22}' font-family=\"{SANS}\" font-size='15' "
            f"fill='{SILVER}'>{escape(linha)}</text>"
        )
    return "".join(p)


def gerar_mapa() -> str:
    W, H = 960, 520
    p = [
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' aria-labelledby='t d'>",
        "<title id='t'>Os quatro monorepos do d-BMO</title>",
        "<desc id='d'>O Brain no centro orquestra o Heart e o Stomach e fala com o Body pela rede privada. "
        "O Stomach lê o grafo do Prometeu.</desc>",
        "<defs>",
        f"<pattern id='pontos' width='24' height='24' patternUnits='userSpaceOnUse'><circle cx='1' cy='1' r='1' fill='{GRAPHITE}'/></pattern>",
        f"<marker id='seta' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill='{SILVER_IND}'/></marker>",
        "</defs>",
        f"<rect width='{W}' height='{H}' rx='18' fill='{BLACK}'/>",
        f"<rect width='{W}' height='{H}' rx='18' fill='url(#pontos)'/>",
    ]
    # ligações
    lin = f"stroke='{SILVER_IND}' stroke-width='2' fill='none' marker-end='url(#seta)' marker-start='url(#seta)'"
    p.append(f"<path d='M262 260H340' {lin} stroke-dasharray='6 6'/>")
    p.append(f"<text x='301' y='248' text-anchor='middle' font-family=\"{MONO}\" font-size='11' fill='{SILVER_IND}'>NetBird</text>")
    p.append(f"<path d='M620 228C650 228 650 140 680 140' {lin}/>")
    p.append(f"<path d='M620 292C650 292 650 380 680 380' {lin}/>")
    p.append(f"<path d='M812 486V466' stroke='{SILVER_IND}' stroke-width='2' stroke-dasharray='3 4'/>")

    p.append(cartao(24, 150, 238, 220, "body", "BODY", "body/", [
        "Corpo físico: ESP32-S3,", "tela com o rosto, áudio", "e microfone.", "Cliente do Brain.",
    ]))
    p.append(cartao(340, 120, 280, 280, "brain", "BRAIN", "brain/", [
        "Orquestra os agentes e", "liga as partes do d-BMO.", "Sentidos: áudio, vídeo,", "Body e conectores.",
        "Aplica a política.",
    ], destaque=True))
    p.append(cartao(680, 24, 256, 230, "heart", "HEART", "heart/", [
        "Personalidade empática", "e memória pessoal.", "Dados do usuário", "sempre fora do Git.",
    ]))
    p.append(cartao(680, 266, 256, 200, "stomach", "STOMACH", "stomach/", [
        "Harness e grafo de", "conhecimento.", "Digere documentos.",
    ]))
    # Prometeu
    p.append(f"<rect x='740' y='486' width='144' height='24' rx='12' fill='none' stroke='{RED}' stroke-dasharray='4 3'/>")
    p.append(f"<text x='812' y='502' text-anchor='middle' font-family=\"{MONO}\" font-size='12' fill='{OFFWHITE}'>prometeu ↗ grafo</text>")
    p.append(f"<text x='24' y='{H - 22}' font-family=\"{MONO}\" font-size='12' fill='{SILVER_IND}'>"
             "Heart e Stomach não se falam: o Brain monta o contexto com os dois.</text>")
    p.append("</svg>")
    return "\n".join(p)


def main() -> None:
    faces = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "body/firmware/rosto/rosto_faces.h"
    if not faces.exists():
        sys.exit(f"Não achei {faces}. Rode `git submodule update --init` para baixar o body/.")
    rostos = ler_rostos(faces)
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / "readme-hero.svg").write_text(gerar_hero(rostos) + "\n")
    (SAIDA / "readme-monorepos.svg").write_text(gerar_mapa() + "\n")
    print("ok:", SAIDA / "readme-hero.svg", SAIDA / "readme-monorepos.svg")


if __name__ == "__main__":
    main()
