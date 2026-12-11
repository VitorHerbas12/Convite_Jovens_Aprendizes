"""
Gera o MAPA DE REGIÕES do astronauta (astronauta.txt) a partir de formas simples.

Cada letra do mapa diz qual parte do corpo ocupa aquela célula da grade:
    .  vazio              H  capacete           V  visor
    R  reflexo do visor   E  olhos              B  boca (sorriso)
    O  laterais do capacete                     G  detalhes dourados
    N  gola               T  traje (tronco)     A  braços
    C  punhos             L  luvas              M  mochila
    P  painel do peito

O convite.py lê esse arquivo e transforma cada letra em caractere + cor.
Você pode abrir o astronauta.txt e editar à mão, se quiser.

Rodar:  py -3.13 gerar_astronauta.py      (cria/atualiza astronauta.txt)
"""
import math
import os

CEL_L, CEL_A = 6, 11             # tamanho de uma célula em pixels (igual ao convite.py com fonte 11)
COLUNAS, LINHAS = 91, 56        # tamanho do mapa em células (546 x 616 pixels)

# ângulo do antebraço em cada quadro do aceno (graus)
QUADROS = {"aceno_1": -16, "aceno_2": 0, "aceno_3": 16}

# pose de voo: corpo inteiro, de lado, inclinado para a direita
INCLINACAO_VOO = 55             # graus
ESCALA_VOO = 0.92
ROSTO_NO_VOO = False            # False = visor liso na pose de voo (sem os "@" dos olhos e sorriso)


# ---------------- formas básicas: cada uma responde "o ponto (x, y) está dentro?" ----------------
def elipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def retangulo(x, y, x0, y0, x1, y1, raio=0):
    """Retângulo com cantos arredondados."""
    dx = max(x0 + raio - x, 0, x - (x1 - raio))
    dy = max(y0 + raio - y, 0, y - (y1 - raio))
    return dx * dx + dy * dy <= raio * raio


def capsula(x, y, ax, ay, bx, by, raio):
    """Um "tubo" de ponta redonda indo de (ax, ay) até (bx, by). Ótimo para braços e dedos."""
    vx, vy = bx - ax, by - ay
    k = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
    px, py = ax + k * vx, ay + k * vy
    return (x - px) ** 2 + (y - py) ** 2 <= raio * raio


def faixa(x, y, ax, ay, bx, by, raio, k0, k1):
    """Uma "fatia" de cápsula: só o trecho entre k0 e k1 do caminho (0 = início, 1 = fim). Vira o punho."""
    vx, vy = bx - ax, by - ay
    k = ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)
    if not k0 <= k <= k1:
        return False
    px, py = ax + k * vx, ay + k * vy
    return (x - px) ** 2 + (y - py) ** 2 <= raio * raio


def anel(x, y, cx, cy, rx, ry, dentro=0.35, fora=1.3):
    """A "casca" de uma elipse: usada para desenhar os olhos ^ ^ e o sorriso."""
    q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    return dentro <= q <= fora


def girar(dx, dy, graus):
    a = math.radians(graus)
    return dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)


def somar(p, d):
    return p[0] + d[0], p[1] + d[1]


# ---------------- o astronauta de frente (corpo inteiro) ----------------
INCLINACAO_FRENTE = -6          # graus: uma leve inclinação de quem está flutuando


def corpo_de_frente(x, y, aceno):
    """Astronauta de corpo inteiro, de frente, flutuando e acenando com o braço direito."""
    letra = "."

    # mochila, atrás de tudo
    if retangulo(x, y, 132, 200, 372, 400, 30):
        letra = "M"

    # braço esquerdo (da tela): dobrado, com a mão na altura da cintura
    if capsula(x, y, 170, 278, 102, 334, 31):
        letra = "A"
    if capsula(x, y, 102, 334, 110, 396, 28):
        letra = "A"
    if faixa(x, y, 102, 334, 110, 396, 31, 0.72, 0.97):
        letra = "C"
    if elipse(x, y, 112, 420, 33, 28):
        letra = "L"

    # braço direito (da tela): levantado, acenando. O antebraço gira em volta do cotovelo.
    cotovelo = (400, 228)
    if capsula(x, y, 330, 272, *cotovelo, 30):
        letra = "A"
    pulso = somar(cotovelo, girar(14, -92, aceno))
    if capsula(x, y, *cotovelo, *pulso, 27):
        letra = "A"
    if faixa(x, y, *cotovelo, *pulso, 30, 0.74, 0.98):
        letra = "C"
    palma = somar(pulso, girar(2, -30, aceno))
    if elipse(x, y, *palma, 35, 28):
        letra = "L"
    for base_x, tamanho, abre in [(-27, 30, -9), (-9, 40, -3), (9, 38, 3), (27, 28, 9)]:
        base = somar(palma, girar(base_x, -16, aceno))
        ponta = somar(base, girar(abre, -tamanho, aceno))
        if capsula(x, y, *base, *ponta, 6.5):
            letra = "L"
    polegar_a = somar(palma, girar(-28, 6, aceno))
    polegar_b = somar(palma, girar(-52, -14, aceno))
    if capsula(x, y, *polegar_a, *polegar_b, 8):
        letra = "L"

    # pernas: a esquerda dobrada para a frente, a direita mais esticada
    if capsula(x, y, 208, 396, 158, 470, 39) or capsula(x, y, 158, 470, 196, 552, 35):
        letra = "A"
    if capsula(x, y, 296, 396, 340, 478, 39) or capsula(x, y, 340, 478, 322, 554, 35):
        letra = "A"
    if faixa(x, y, 158, 470, 196, 552, 38, 0.78, 1.0) or faixa(x, y, 340, 478, 322, 554, 38, 0.78, 1.0):
        letra = "C"
    if elipse(x, y, 196, 578, 42, 26) or elipse(x, y, 326, 582, 42, 26):      # botas
        letra = "L"

    # tronco, ombros e cinto
    if retangulo(x, y, 166, 230, 338, 398, 36) or elipse(x, y, 178, 266, 48, 40) or elipse(x, y, 326, 266, 48, 40):
        letra = "T"
    if retangulo(x, y, 168, 384, 336, 404, 6):
        letra = "C"

    # gola, capacete e laterais
    if elipse(x, y, 252, 232, 96, 20):
        letra = "N"
    if elipse(x, y, 252, 130, 102, 96):
        letra = "H"
    if retangulo(x, y, 140, 104, 160, 166, 6) or retangulo(x, y, 344, 104, 364, 166, 6):
        letra = "O"
    if retangulo(x, y, 144, 118, 156, 146, 3):
        letra = "G"

    # visor, reflexo e rosto
    if elipse(x, y, 254, 138, 76, 62):
        letra = "V"
        if elipse(x, y, 246, 130, 64, 50) and not elipse(x, y, 250, 136, 56, 44) and x < 240 and y < 128:
            letra = "R"
        for olho_x in (226, 284):
            if anel(x, y, olho_x, 134, 16, 14, 0.5, 1.25) and y <= 136:
                letra = "E"
        if anel(x, y, 255, 148, 24, 16, 0.55, 1.25) and y >= 154:
            letra = "B"

    # painel do peito e botões dourados
    if retangulo(x, y, 198, 296, 306, 346, 6):
        letra = "P"
    if retangulo(x, y, 214, 354, 290, 366, 3):
        letra = "G"

    return letra


def regiao(x, y, aceno):
    """Leva o ponto da tela para o corpo "reto" (desfaz a inclinação) e pergunta a letra."""
    cx, cy = COLUNAS * CEL_L / 2, LINHAS * CEL_A / 2
    lx, ly = girar(x - cx, y - cy, -INCLINACAO_FRENTE)
    return corpo_de_frente(lx + cx, ly + cy, aceno)


def gerar_mapa(aceno):
    return gerar_mapa_de(lambda x, y: regiao(x, y, aceno))


def gerar_mapa_de(funcao):
    """Passa por todas as células perguntando à 'funcao' qual letra fica ali."""
    linhas = []
    for lin in range(LINHAS):
        y = (lin + 0.5) * CEL_A                     # centro da célula, em pixels
        linha = "".join(funcao((col + 0.5) * CEL_L, y) for col in range(COLUNAS))
        linhas.append(linha)
    return linhas


# ---------------- pose de voo (corpo inteiro, de lado) ----------------
def corpo_de_lado(x, y):
    """Astronauta em pé, visto meio de lado e olhando para a direita. (0, 0) = centro do corpo."""
    letra = "."
    if retangulo(x, y, -98, -175, -22, 40, 22):                 # mochila (nas costas, à esquerda)
        letra = "M"
    if capsula(x, y, -48, -78, -112, -8, 26):                   # braço de trás
        letra = "A"
    if elipse(x, y, -120, 6, 27, 23):
        letra = "L"
    if capsula(x, y, -28, 60, -40, 196, 31):                    # pernas
        letra = "A"
    if capsula(x, y, 30, 60, 46, 186, 31):
        letra = "A"
    if faixa(x, y, -28, 60, -40, 196, 33, 0.80, 0.92) or faixa(x, y, 30, 60, 46, 186, 33, 0.80, 0.92):
        letra = "C"
    if elipse(x, y, -44, 214, 38, 26) or elipse(x, y, 52, 204, 38, 26):   # botas
        letra = "L"
    if retangulo(x, y, -66, -112, 72, 64, 34):                  # tronco
        letra = "T"
    if retangulo(x, y, -64, 46, 70, 64, 6):                     # cinto
        letra = "C"
    if capsula(x, y, 48, -82, 142, -122, 26):                   # braço da frente, esticado
        letra = "A"
    if faixa(x, y, 48, -82, 142, -122, 29, 0.78, 0.95):
        letra = "C"
    if elipse(x, y, 164, -130, 30, 25):
        letra = "L"
    if elipse(x, y, 4, -112, 72, 17):                           # gola
        letra = "N"
    if elipse(x, y, 10, -192, 84, 80):                          # capacete
        letra = "H"
    if retangulo(x, y, -84, -220, -64, -160, 6):                # lateral do capacete
        letra = "O"
    if retangulo(x, y, -80, -205, -68, -180, 3):
        letra = "G"
    if elipse(x, y, 38, -186, 54, 52):                          # visor virado para a frente
        letra = "V"
        if elipse(x, y, 30, -192, 44, 42) and not elipse(x, y, 34, -188, 38, 36) and x < 26 and y < -196:
            letra = "R"
        if ROSTO_NO_VOO:
            for olho_x in (24, 60):
                if anel(x, y, olho_x, -190, 12, 11, 0.5, 1.3) and y <= -188:
                    letra = "E"
            if anel(x, y, 43, -176, 18, 12, 0.55, 1.3) and y >= -172:
                letra = "B"
    if retangulo(x, y, -4, -78, 62, -26, 6):                    # painel do peito
        letra = "P"
    if retangulo(x, y, 6, -16, 50, -6, 2):
        letra = "G"
    return letra


def regiao_voando(x, y):
    """Leva o ponto da tela para o corpo "em pé": desfaz a inclinação e a escala."""
    lx, ly = girar(x - COLUNAS * CEL_L / 2, y - LINHAS * CEL_A / 2, -INCLINACAO_VOO)
    return corpo_de_lado(lx / ESCALA_VOO, ly / ESCALA_VOO)


if __name__ == "__main__":
    pasta = os.path.dirname(os.path.abspath(__file__))
    caminho = os.path.join(pasta, "astronauta.txt")
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for nome, angulo in QUADROS.items():
            arquivo.write(f"# {nome}\n")
            for linha in gerar_mapa(angulo):
                arquivo.write(linha + "\n")
        arquivo.write("# voando\n")
        for linha in gerar_mapa_de(regiao_voando):
            arquivo.write(linha + "\n")
    print("Mapa salvo em", caminho)
