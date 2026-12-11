"""
Convite ZAMPERS - protótipo em Pygame.

1. Primeiro contato: céu estrelado, astronauta em ASCII acenando, títulos e botão "Iniciar conexão"
2. Partida: depois do clique ele faz o gesto de "vem comigo" e gira de lado
3. Viagem: a ROLAGEM controla o percurso (desce = avança, sobe = volta, parado = pausa)
4. Chegada: ele vira de frente, acena uma vez e aparece "Nos vemos nessa missão!"
5. Convite: os caracteres voam da mão dele e montam o card; "Ver programação" vira o card
   (textos em CONVITE: troque ali data, horário, local e programação)

Controles: clique ou Enter para iniciar | rodinha do mouse ou setas para viajar
           "Pular viagem" ou End para ir direto à chegada | Esc fecha

Rodar:  py -3.13 convite.py
Se mudar o desenho do astronauta:  py -3.13 gerar_astronauta.py
"""
import math
import os
import random
import webbrowser
import pygame

# ---------------- configurações ----------------
LARGURA = 1100
ALTURA = 650
FPS = 60
COR_FUNDO = (0, 0, 0)          # preto, no formato (vermelho, verde, azul)

# cores da identidade
BRANCO = (255, 255, 255)
CINZA = (196, 204, 222)
CINZA_ESCURO = (120, 132, 158)
CIANO = (90, 220, 255)
AZUL_ZAMP = (40, 90, 255)
AZUL_ESCURO = (22, 42, 120)
AZUL_NOITE = (8, 14, 40)
AZUL_ACINZENTADO = (92, 112, 165)
DOURADO = (255, 200, 80)
LARANJA = (205, 125, 40)
TEXTO_SUAVE = (165, 176, 200)

# Passo 2: estrelas
NUM_ESTRELAS = 180

# Passo 4: grade de caracteres
TAMANHO_FONTE = 11             # célula de 6 x 11 pixels: mais detalhe no astronauta

# Passo 5: como cada região do mapa vira caractere e cor
#   rampa = caracteres do mais "vazio" ao mais "cheio"
#   base  = brilho médio da região (0 a 1)
#   cores = (luz, meio, sombra)
#   contorno = cor do contorno externo do lado da sombra (brilho de borda, como na referência)
#   borda = (caractere, cor) fixos para todas as bordas da região (visor e painel)
#   grupo = letras que contam como a "mesma superfície" ao procurar bordas
TRAJE = {"rampa": ".:-=+o0O%@", "base": 0.62, "cores": (BRANCO, CINZA, AZUL_ZAMP), "contorno": CIANO}
ESTILOS = {
    "H": TRAJE,
    "T": TRAJE,
    "A": TRAJE,
    "L": {**TRAJE, "base": 0.72},
    "O": {"rampa": ":-=o0O", "base": 0.55, "cores": (CINZA, CINZA_ESCURO, AZUL_ZAMP), "contorno": CIANO},
    "M": {"rampa": ":-=+#", "base": 0.45, "cores": (CINZA, AZUL_ACINZENTADO, AZUL_ESCURO), "contorno": AZUL_ZAMP},
    "N": {"rampa": "-=#", "base": 0.60, "cores": (CIANO, AZUL_ZAMP, AZUL_ESCURO)},
    "C": {"rampa": "-=#", "base": 0.60, "cores": (CIANO, AZUL_ZAMP, AZUL_ESCURO)},
    "V": {"rampa": "  .", "base": 0.30, "cores": (AZUL_ESCURO, AZUL_NOITE, AZUL_NOITE),
          "grupo": "VREB", "borda": ("#", AZUL_ZAMP)},
    "R": {"rampa": ".:;", "base": 0.70, "cores": (CIANO, CIANO, AZUL_ZAMP), "grupo": "VREB"},
    "E": {"rampa": "@", "base": 1.00, "cores": (CIANO, CIANO, CIANO)},
    "B": {"rampa": "@", "base": 1.00, "cores": (CIANO, CIANO, CIANO)},
    "G": {"rampa": "=#", "base": 0.90, "cores": (DOURADO, DOURADO, LARANJA)},
    "P": {"rampa": " ", "base": 0.30, "cores": (AZUL_NOITE, AZUL_NOITE, AZUL_NOITE), "borda": ("=", AZUL_ZAMP)},
}
TEXTO_PAINEL = "ZAMPERS"

# Passo 7: animação do astronauta
ASTRO_X, ASTRO_Y = 30, 24      # onde o astronauta fica na tela
CICLO_ACENO = 7.0               # a cada 7 segundos...
DURACAO_ACENO = 2.4             # ...ele acena por 2,4 segundos


# ---------------- estrelas (Passos 2 e 3) ----------------
def criar_estrela():
    """Cria UMA estrela com posição, tamanho, cor e brilho sorteados."""
    return {
        "x": random.randint(0, LARGURA - 1),
        "y": random.randint(0, ALTURA - 1),
        "tamanho": random.choice([1, 1, 1, 2]),          # a maioria pequena
        "cor": random.choices([BRANCO, CIANO, DOURADO], weights=[85, 12, 3])[0],
        "brilho": random.uniform(0.25, 1.0),             # 0 = apagada, 1 = máximo
        "fase": random.uniform(0, 2 * math.pi),          # cada uma pisca num momento diferente
        "ritmo": random.uniform(0.6, 2.0),               # e numa velocidade diferente
        "deriva": random.uniform(4, 14),                 # pixels por segundo para a esquerda
    }


def atualizar_estrelas(estrelas, dt):
    """Move as estrelas devagar para a esquerda. dt = segundos desde o último quadro."""
    for estrela in estrelas:
        estrela["x"] -= estrela["deriva"] * estrela["tamanho"] * dt   # as maiores parecem mais perto
        if estrela["x"] < 0:                                          # saiu pela esquerda?
            estrela["x"] += LARGURA                                   # volta pela direita


def desenhar_estrelas(tela, estrelas, t):
    """Desenha cada estrela da lista como um pontinho quadrado, cintilando com o tempo t."""
    for estrela in estrelas:
        r, g, b = estrela["cor"]
        pulso = 0.55 + 0.45 * math.sin(t * estrela["ritmo"] + estrela["fase"])   # vai de 0.1 a 1.0
        brilho = estrela["brilho"] * pulso
        cor_final = (int(r * brilho), int(g * brilho), int(b * brilho))
        tam = estrela["tamanho"]
        tela.fill(cor_final, (int(estrela["x"]), estrela["y"], tam, tam))


# ---------------- grade de caracteres (Passo 4) ----------------
def desenhar_caractere(superficie, coluna, linha, char, cor):
    """Desenha UM caractere na célula (coluna, linha) da grade."""
    chave = (char, cor)
    if chave not in cache_letras:                         # ainda não desenhamos essa letra nessa cor?
        cache_letras[chave] = fonte.render(char, True, cor)   # desenha uma vez e guarda
    superficie.blit(cache_letras[chave], (coluna * CEL_L, linha * CEL_A))


# ---------------- astronauta (Passos 5 e 6) ----------------
def carregar_mapas(caminho):
    """Lê o astronauta.txt e devolve um dicionário: nome do quadro -> lista de linhas."""
    mapas = {}
    nome = None
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.rstrip("\n")
            if linha.startswith("#"):                     # "# aceno_1" começa um quadro novo
                nome = linha[1:].strip()
                mapas[nome] = []
            elif nome and linha:
                mapas[nome].append(linha)
    return mapas


def escolher_caractere(mapa, lin, col):
    """Decide o caractere e a cor de UMA célula, olhando a região dela e as vizinhas."""
    letra = mapa[lin][col]
    estilo = ESTILOS[letra]
    grupo = estilo.get("grupo", letra)
    rampa = estilo["rampa"]

    def vizinha(l, c):
        """Letra da célula vizinha ('.' se estiver fora do mapa)."""
        if 0 <= l < len(mapa) and 0 <= c < len(mapa[0]):
            return mapa[l][c]
        return "."

    def mesma(l, c):
        return vizinha(l, c) in grupo

    # profundidade: a quantas células da borda ela está (1 = na borda ... 4 = bem no meio).
    # O meio das peças fica mais claro e as bordas mais escuras: isso dá VOLUME.
    profundidade = 4
    for k in range(1, 4):
        if not (mesma(lin - k, col) and mesma(lin + k, col) and mesma(lin, col - 2 * k) and mesma(lin, col + 2 * k)):
            profundidade = k
            break

    # "sorteio" fixo: sempre o mesmo número para a mesma célula, então nada fica piscando
    sorteio = random.Random(lin * 1000 + col).random()
    brilho = estilo["base"] - 0.2 + 0.4 * (profundidade - 1) / 3 + (sorteio - 0.5) * 0.2
    cor_luz, cor_meio, cor_sombra = estilo["cores"]

    borda_luz = not mesma(lin - 1, col) or not mesma(lin, col + 1)       # cima ou direita
    borda_sombra = not mesma(lin + 1, col) or not mesma(lin, col - 1)    # baixo ou esquerda

    if "borda" in estilo and (borda_luz or borda_sombra):
        return estilo["borda"]
    if borda_luz:
        brilho = 1.0
    elif borda_sombra:
        if estilo.get("contorno") and "." in (vizinha(lin + 1, col), vizinha(lin, col - 1)):
            return rampa[len(rampa) // 2], estilo["contorno"]     # contorno externo em ciano
        brilho = 0.15

    brilho = max(0.0, min(1.0, brilho))
    char = rampa[round(brilho * (len(rampa) - 1))]
    if brilho > 0.75:
        cor = cor_luz
    elif brilho > 0.4:
        cor = cor_meio
    else:
        cor = cor_sombra
    return char, cor


def criar_imagem_astronauta(mapa):
    """Transforma um mapa de letras numa imagem pronta (feita uma vez só, no início)."""
    linhas, colunas = len(mapa), len(mapa[0])
    imagem = pygame.Surface((colunas * CEL_L, linhas * CEL_A), pygame.SRCALPHA)   # fundo transparente
    painel = []
    for lin in range(linhas):
        for col in range(colunas):
            letra = mapa[lin][col]
            if letra == ".":
                continue
            if letra == "P":
                painel.append((lin, col))
            char, cor = escolher_caractere(mapa, lin, col)
            imagem.fill((0, 0, 0, 255), (col * CEL_L, lin * CEL_A, CEL_L, CEL_A))   # tampa as estrelas atrás
            desenhar_caractere(imagem, col, lin, char, cor)

    # escreve o texto no meio do painel do peito
    if painel:
        lin_meio = (min(l for l, c in painel) + max(l for l, c in painel)) // 2
        col_meio = (min(c for l, c in painel) + max(c for l, c in painel)) // 2
        inicio = col_meio - len(TEXTO_PAINEL) // 2
        for i, char in enumerate(TEXTO_PAINEL):
            desenhar_caractere(imagem, inicio + i, lin_meio, char, BRANCO)
    return imagem


# ---------------- viagem: estrelas em profundidade (Passo 9) ----------------
PONTO_DE_FUGA = (760, 300)      # de onde as estrelas parecem sair
PROFUNDIDADE = 6.0              # até onde vão as estrelas (em "unidades de distância")
DISTANCIA_VIAGEM = 36.0         # quanto a câmera anda do início ao fim da viagem
NUM_ESTRELAS_3D = 320
LENTE = 360                     # quanto maior, mais "aberto" fica o leque de estrelas
PASSO_ROLAGEM = 0.03            # quanto cada clique da rodinha avança (a viagem vai de 0 a 1)
MOVIMENTO_REDUZIDO = False      # True = pula a viagem animada (para quem prefere menos movimento)


def criar_estrela_3d():
    """Uma estrela num "túnel" de profundidade: x e y em volta do centro, z = distância."""
    angulo = random.uniform(0, 2 * math.pi)
    raio = random.uniform(0.04, 1.0) ** 0.5
    return {
        "x": math.cos(angulo) * raio * 1.7,
        "y": math.sin(angulo) * raio,
        "z0": random.uniform(0, PROFUNDIDADE),
        "cor": random.choices([BRANCO, CIANO, AZUL_ZAMP], weights=[45, 35, 20])[0],
        "fase": random.uniform(0, 2 * math.pi),
    }


def projetar(estrela, camera):
    """Perspectiva: quanto mais perto (z pequeno), mais longe do ponto de fuga a estrela aparece."""
    z = (estrela["z0"] - camera) % PROFUNDIDADE + 0.2     # % faz a estrela "dar a volta" e reaparecer longe
    x = PONTO_DE_FUGA[0] + estrela["x"] / z * LENTE
    y = PONTO_DE_FUGA[1] + estrela["y"] / z * LENTE
    return x, y, z


def cor_com_brilho(cor, brilho):
    nivel = round(max(0.0, min(1.0, brilho)) * 8) / 8    # só 9 níveis, para o cache não crescer demais
    return int(cor[0] * nivel), int(cor[1] * nivel), int(cor[2] * nivel)


def desenhar_caractere_px(superficie, x, y, char, cor):
    """Como desenhar_caractere, mas em pixels (fora da grade): usado pelas estrelas que voam."""
    chave = (char, cor)
    if chave not in cache_letras:
        cache_letras[chave] = fonte.render(char, True, cor)
    superficie.blit(cache_letras[chave], (x, y))


def desenhar_estrelas_3d(tela, estrelas_3d, camera, velocidade, intensidade, t):
    if intensidade <= 0:
        return
    rastro = max(-1.2, min(1.2, velocidade * 0.08))      # rolagem rápida = rastro longo
    for estrela in estrelas_3d:
        x, y, z = projetar(estrela, camera)
        if not (-20 < x < LARGURA + 20 and -20 < y < ALTURA + 20):
            continue
        perto = (PROFUNDIDADE - z) / PROFUNDIDADE          # 0 = longe ... 1 = perto
        piscar = 0.8 + 0.2 * math.sin(t * 2 + estrela["fase"])
        brilho = (0.25 + 0.75 * perto) * piscar * intensidade

        # rastro: uma fila de caracteres entre onde a estrela "estava" e onde ela está
        if abs(rastro) > 0.01:
            xa, ya, za = projetar(estrela, camera - rastro)
            if abs(za - z) < PROFUNDIDADE / 2:              # não emenda quando a estrela dá a volta
                n = min(int(math.hypot(x - xa, y - ya) / 7), 16)
                for k in range(1, n + 1):
                    f = k / (n + 1)
                    char = "+" if f > 0.6 else "."
                    cor = cor_com_brilho(estrela["cor"], brilho * (0.3 + 0.7 * f))
                    desenhar_caractere_px(tela, xa + (x - xa) * f, ya + (y - ya) * f, char, cor)

        cabeca = "*" if z < 1.2 else "+" if z < 3 else "."
        cor = BRANCO if z < 1.2 else estrela["cor"]
        desenhar_caractere_px(tela, x, y, cabeca, cor_com_brilho(cor, brilho))


# ---------------- o astronauta em movimento (Passos 7 e 10) ----------------
# (progresso da viagem, centro x, centro y, escala): o astronauta passa por esses pontos
TRAJETO = [
    (0.00, 303, 332, 1.00),     # saída: no mesmo lugar da tela de entrada
    (0.12, 390, 330, 0.76),     # afasta-se, indo para o espaço
    (0.35, 450, 300, 0.68),
    (0.60, 410, 350, 0.72),
    (0.85, 340, 320, 0.80),
    (1.00, 303, 332, 1.00),     # chegada: volta para perto, à esquerda
]
DURACAO_VIRADA = 0.6            # segundos para girar de uma pose para outra
DURACAO_GESTO = 1.2             # o gesto de "vem comigo" depois do clique


def suavizar(k):
    """Começa devagar, acelera e termina devagar (k vai de 0 a 1)."""
    return k * k * (3 - 2 * k)


def ponto_do_trajeto(p):
    """Interpola entre os pontos do TRAJETO para o progresso p (0 a 1)."""
    for (p0, x0, y0, e0), (p1, x1, y1, e1) in zip(TRAJETO, TRAJETO[1:]):
        if p <= p1:
            k = suavizar((p - p0) / (p1 - p0))
            return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, e0 + (e1 - e0) * k
    return TRAJETO[-1][1:]


def trocar_pose(nova, t):
    """Começa a virar para a nova pose ("frente" ou "voando")."""
    if nova != virada["para"]:
        virada["de"], virada["para"], virada["inicio"] = virada["para"], nova, t


def pose_atual(t):
    """Durante a virada, a imagem "fecha" na horizontal, troca de pose e "abre" de novo."""
    k = (t - virada["inicio"]) / DURACAO_VIRADA
    if k >= 1:
        return virada["para"], 1.0
    if k < 0.5:
        return virada["de"], 1 - k * 2 * 0.95
    return virada["para"], 0.05 + (k - 0.5) * 2 * 0.95


def quadro_do_aceno(t):
    """Qual quadro do aceno mostrar no tempo t, conforme o momento da experiência."""
    ordem = ["aceno_1", "aceno_2", "aceno_3", "aceno_2"]
    tempo = t - inicio_estado
    if estado == "intro":
        ciclo = t % CICLO_ACENO                       # acena de tempos em tempos
        if ciclo < DURACAO_ACENO:
            return ordem[int(ciclo * 6) % 4]
    elif estado == "partida":
        return ordem[int(tempo * 8) % 4]              # gesto rápido de "vem comigo"
    elif estado == "chegada":
        if INICIO_CARTAO <= tempo < INICIO_CARTAO + 1.4:
            return "aceno_3"                          # gesto de "apresentar" o convite à direita
        tempo -= DURACAO_VIRADA                       # espera terminar de virar...
        if 0 <= tempo < 2.0:
            return ordem[int(tempo * 6) % 4]          # ...e acena UMA vez
    return "aceno_2"


def desenhar_astronauta(tela, t):
    pose, achatamento = pose_atual(t)
    nome = quadro_do_aceno(t) if pose == "frente" else "voando"
    imagem = imagens_astronauta[nome]

    cx, cy, escala = ponto_do_trajeto(progresso)
    cx += 3 * math.sin(t * 0.6)                       # a flutuação continua sempre
    cy += 7 * math.sin(t * 1.1)

    if escala == 1 and achatamento == 1:
        tela.blit(imagem, (cx - imagem.get_width() / 2, cy - imagem.get_height() / 2))
        return
    largura = max(1, int(imagem.get_width() * escala * achatamento))
    altura = max(1, int(imagem.get_height() * escala))
    menor = pygame.transform.smoothscale(imagem, (largura, altura))
    tela.blit(menor, (cx - largura / 2, cy - altura / 2))


# ---------------- textos e botões (Passos 8 e 11) ----------------
def desenhar_texto(tela, texto, fonte_usada, cor, x, y, opacidade=1.0):
    imagem = fonte_usada.render(texto, True, cor)
    if opacidade < 1:
        imagem.set_alpha(int(255 * max(0.0, opacidade)))
    tela.blit(imagem, (x, y))


def desenhar_botao(tela, retangulo, texto, fonte_usada, mouse_em_cima):
    cor = CIANO if mouse_em_cima else AZUL_ZAMP
    pygame.draw.rect(tela, AZUL_NOITE if mouse_em_cima else COR_FUNDO, retangulo)   # fundo: esconde as estrelas
    pygame.draw.rect(tela, cor, retangulo, 2)
    rotulo = fonte_usada.render(texto, True, cor)
    tela.blit(rotulo, rotulo.get_rect(center=retangulo.center))


def desenhar_progresso(tela):
    """Barra vertical de caracteres à direita: mostra em que ponto da viagem estamos."""
    x, topo, base = LARGURA - 40, 170, 470
    tela.fill(COR_FUNDO, (x - 8, topo - 8, CEL_L + 16, base - topo + CEL_A + 16))   # faixa limpa
    for y in range(topo, base + 1, 12):
        passou = (y - topo) / (base - topo) <= progresso
        desenhar_caractere_px(tela, x, y, ":", CIANO if passou else AZUL_ESCURO)
    desenhar_caractere_px(tela, x, topo + (base - topo) * progresso, "@", BRANCO)


def desenhar_interface(tela, t, mouse_no_botao, mouse_no_pular, mouse_no_cartao):
    x = 600

    # os textos da entrada somem aos poucos quando a viagem começa
    if estado in ("intro", "partida"):
        opacidade = 1.0
    elif estado == "viagem":
        opacidade = 1 - progresso / 0.08
    else:
        opacidade = 0.0

    if opacidade > 0:
        saudacao = "Olá, ZAMPERS!"
        largura_letra = fonte_media.size("M")[0]
        for i, char in enumerate(saudacao):
            onda = math.sin(t * 3 - i * 0.5)
            cor = CIANO if onda > 0.6 else BRANCO
            desenhar_texto(tela, char, fonte_media, cor, x + i * largura_letra, 150, opacidade)
        desenhar_texto(tela, "Uma nova conexão", fonte_titulo, BRANCO, x, 190, opacidade)
        desenhar_texto(tela, "começa aqui.", fonte_titulo, BRANCO, x, 240, opacidade)
        desenhar_texto(tela, "----", fonte_media, DOURADO, x, 300, opacidade)
        desenhar_texto(tela, "Encontro de jovens aprendizes ZAMP", fonte_media, BRANCO, x, 332, opacidade)

        if estado == "intro":
            desenhar_botao(tela, botao, "[ INICIAR CONEXÃO ]", fonte_botao, mouse_no_botao)
            desenhar_texto(tela, "Role para explorar após iniciar", fonte_pequena, TEXTO_SUAVE, x, botao.bottom + 22)
        else:
            pulo = 6 * abs(math.sin(t * 3))
            desenhar_texto(tela, "Conexão iniciada.", fonte_media, CIANO, x, botao.top + 4, opacidade)
            desenhar_texto(tela, "Role para explorar", fonte_media, BRANCO, x, botao.top + 40, opacidade)
            desenhar_texto(tela, "↓", fonte_titulo, CIANO, x + 215, botao.top + 30 + pulo, opacidade)

    if estado in ("partida", "viagem"):
        desenhar_botao(tela, botao_pular, "Pular viagem »", fonte_pequena, mouse_no_pular)
    if estado == "viagem":
        dica = "Role para avançar  ·  Suba para voltar"
        largura = fonte_pequena.size(dica)[0]
        tela.fill(COR_FUNDO, ((LARGURA - largura) / 2 - 12, ALTURA - 50, largura + 24, 30))
        desenhar_texto(tela, dica, fonte_pequena, TEXTO_SUAVE, (LARGURA - largura) / 2, ALTURA - 44)
        desenhar_progresso(tela)

    if estado == "chegada":
        # a saudação surge depois que ele vira e some quando o convite começa a se montar
        tempo = t - inicio_estado
        aparece = min((tempo - 0.7) / 0.8, (INICIO_CARTAO + 0.5 - tempo) / 0.5)
        if aparece > 0:
            desenhar_texto(tela, "Nos vemos nessa missão!", fonte_titulo2, BRANCO, CARTAO.left + 10, 250, aparece)
            desenhar_texto(tela, "----", fonte_media, DOURADO, CARTAO.left + 10, 292, aparece)
        desenhar_cartao(tela, t, mouse_no_cartao)


# ---------------- o convite (Passo 12) ----------------
# TODOS os textos do convite ficam aqui. Troque quando as informações forem confirmadas.
CONVITE = {
    "faixa": "ENCONTRO DE JOVENS APRENDIZES",
    "titulo": ["Conexões que", "impulsionam"],
    "descricao": "Uma pausa para trocar experiências e construir novas conexões.",
    "data": "Quinta-feira, 10/12/2026",
    "horario": "Das 10h às 12h",
    "local": "Footlong",
    "local_detalhe": "Sala 12 · 13º andar",
    "presenca": ["Confirme", "sua presença"],
    "botao_frente": "Ver programação",
    "faixa_verso": "SOBRE O ENCONTRO",
    "objetivo": ("Vamos conversar sobre como vocês estão, como está o curso e quais dúvidas "
                 "e expectativas têm para a carreira. Um momento para compartilhar experiências, "
                 "ouvir uns aos outros e pensar nos próximos passos juntos."),
    "programacao": [                                   # (duração, atividade)
        ("15 min", "Boas-vindas e apresentação dos participantes"),
        ("25 min", "Aprendizados do curso e o que desejam aprender ou desenvolver na ZAMP"),
        ("15 min", "Coffee break"),
        ("20 min", "Expectativas de carreira e desenvolvimento profissional"),
        ("15 min", "Espaço para sugestões e encerramento"),
    ],
    "botao_verso": "Voltar ao convite",
    "rodape": "10/12/2026 • 10H ÀS 12H • FOOTLONG",
    "link_presenca": "https://forms.gle/VL58dgP9Dr6mRZdL7",   # para onde o QR leva
}
CARTAO = pygame.Rect(596, 40, 476, 560)      # posição e tamanho do card na tela
FUNDO_CARTAO = (5, 9, 26)                    # azul-marinho quase preto
AZUL_CLARO = (90, 140, 255)
INICIO_CARTAO = 2.8          # segundos depois da chegada em que o card começa a se montar
DURACAO_MONTAGEM = 1.2       # tempo de voo de cada caractere até o seu lugar
CONTEUDO_APARECE = 1.7       # quando o texto do card começa a surgir (contado do início da montagem)
DURACAO_FLIP = 0.5           # tempo para o card virar
MAO_DO_ASTRONAUTA = (450, 125)   # de onde os caracteres "saem" (a mão que apresenta o convite)
BOTAO_CARTAO = pygame.Rect(28, 494, 252, 50)  # posição do botão DENTRO do card
ARQUIVO_QR = "qrcode.png"                     # imagem do QR Code (na mesma pasta)
QR_CENTRO_X, QR_TOPO = 384, 374               # onde o QR fica DENTRO do card

# Letras grandes do logotipo, desenhadas com "pixels" ( # = cheio, . = vazio )
LETRAS_GRANDES = {
    "Z": ["######", "######", "...##.", "..##..", ".##...", "######", "######"],
    "A": [".####.", "##..##", "##..##", "######", "##..##", "##..##", "##..##"],
    "M": ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##"],
    "P": ["#####.", "##..##", "##..##", "#####.", "##....", "##....", "##...."],
}
LOGO_TOPO = 22               # distância do topo do card até o logotipo


def pontos_do_logo():
    """Cada "pixel" cheio das letras vira 2 caracteres '#' lado a lado (fica quadradinho)."""
    largura_total = sum(len(LETRAS_GRANDES[l][0]) * 2 + 4 for l in "ZAMP") - 4
    x0 = (CARTAO.width - largura_total * CEL_L) // 2
    pontos = []
    coluna = 0
    for letra in "ZAMP":
        desenho = LETRAS_GRANDES[letra]
        for lin, linha in enumerate(desenho):
            for col, pixel in enumerate(linha):
                if pixel == "#":
                    for metade in (0, 1):
                        x = x0 + (coluna + col * 2 + metade) * CEL_L
                        y = LOGO_TOPO + lin * CEL_A
                        cor = AZUL_CLARO if lin < 2 else AZUL_ZAMP     # topo um pouco mais claro
                        pontos.append((x, y, "#", cor))
        coluna += len(desenho[0]) * 2 + 4          # +4 = espaço entre as letras
    return pontos


def pontos_da_borda(largura, altura):
    """Lista de (x, y, caractere) ao longo da borda: é por onde os caracteres chegam voando."""
    pontos = []
    for x in range(0, largura, 10):
        pontos.append((x, 0, "-"))
        pontos.append((x, altura, "-"))
    for y in range(12, altura - 6, 12):
        pontos.append((0, y, "|"))
        pontos.append((largura, y, "|"))
    return pontos


def criar_particulas():
    """Cada caractere (da borda e do logotipo) começa perto da mão do astronauta e voa até o seu lugar."""
    alvos = [(x, y - CEL_A // 2, c, AZUL_ZAMP) for x, y, c in pontos_da_borda(CARTAO.width, CARTAO.height)]
    alvos += pontos_do_logo()
    particulas = []
    for x, y, char, cor in alvos:
        particulas.append({
            "x": CARTAO.left + x, "y": CARTAO.top + y, "char": char, "cor": cor,
            "ox": MAO_DO_ASTRONAUTA[0] + random.uniform(-40, 40),
            "oy": MAO_DO_ASTRONAUTA[1] + random.uniform(-40, 40),
            "voo": random.choice(".:+*"),               # caractere enquanto voa
            "atraso": random.uniform(0, 0.45),          # nem todos saem juntos
            "arco": random.uniform(-60, 60),            # cada um faz uma curva diferente
        })
    return particulas


def quebrar_linhas(texto, fonte_usada, largura_max):
    """Divide um texto em linhas que caibam na largura."""
    linhas, atual = [], ""
    for palavra in texto.split():
        tentativa = (atual + " " + palavra).strip()
        if fonte_usada.size(tentativa)[0] <= largura_max:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def desenhar_espacado(superficie, texto, fonte_usada, cor, centro_x, y, espaco=3, opacidade=1.0):
    """Texto com letras afastadas (como "E N C O N T R O"), centralizado em centro_x."""
    larguras = [fonte_usada.size(c)[0] + espaco for c in texto]
    x = centro_x - (sum(larguras) - espaco) / 2
    for char, largura in zip(texto, larguras):
        desenhar_texto(superficie, char, fonte_usada, cor, x, y, opacidade)
        x += largura
    return sum(larguras) - espaco


def desenhar_faixa(superficie, texto, y):
    """ ——  TEXTO  ——  centralizado, com duas linhas azuis nas laterais."""
    centro = superficie.get_width() // 2
    largura = desenhar_espacado(superficie, texto, fonte_faixa, BRANCO, centro, y)
    meio_y = y + fonte_faixa.get_height() // 2
    traco = max(0, min(54, (superficie.get_width() - largura) / 2 - 16 - 14))   # linhas encurtam se o texto for longo
    if traco >= 8:
        pygame.draw.line(superficie, AZUL_ZAMP, (centro - largura / 2 - 16 - traco, meio_y), (centro - largura / 2 - 16, meio_y), 3)
        pygame.draw.line(superficie, AZUL_ZAMP, (centro + largura / 2 + 16, meio_y), (centro + largura / 2 + 16 + traco, meio_y), 3)


def desenhar_botao_cheio(superficie, retangulo, texto, mouse_em_cima):
    """Botão azul preenchido (o principal do convite)."""
    cor = AZUL_CLARO if mouse_em_cima else AZUL_ZAMP
    pygame.draw.rect(superficie, cor, retangulo, border_radius=8)
    if mouse_em_cima:
        pygame.draw.rect(superficie, CIANO, retangulo, 2, border_radius=8)
    rotulo = fonte_botao_cartao.render(texto, True, BRANCO)
    superficie.blit(rotulo, rotulo.get_rect(center=retangulo.center))


def preparar_qr(caminho, pixels_por_modulo=3, borda_modulos=2):
    """Lê a imagem do QR, recorta a parte preta e redimensiona com um número INTEIRO de pixels
    por quadradinho (módulo). Assim o QR fica nítido e a câmera do celular consegue ler."""
    imagem = pygame.image.load(caminho).convert()
    escuro = pygame.mask.from_threshold(imagem, (0, 0, 0), (100, 100, 100, 255))
    partes = escuro.get_bounding_rects()
    area = partes[0].unionall(partes[1:])                     # retângulo de todo o desenho preto
    # o "olho" do canto superior esquerdo tem 7 módulos de largura: medimos ele para achar o módulo
    largura_olho = 0
    while escuro.get_at((area.left + largura_olho, area.top)):
        largura_olho += 1
    modulos = round(area.width / (largura_olho / 7))
    lado = modulos * pixels_por_modulo
    recorte = pygame.transform.scale(imagem.subsurface(area), (lado, lado))   # scale = sem borrar
    borda = borda_modulos * pixels_por_modulo
    final = pygame.Surface((lado + 2 * borda, lado + 2 * borda))
    final.fill(BRANCO)                                        # margem branca em volta (ajuda a leitura)
    final.blit(recorte, (borda, borda))
    return final


def desenhar_qr(superficie, centro_x, y):
    """Desenha o QR real (ou um aviso, se o arquivo não existir) e devolve o retângulo dele."""
    if imagem_qr is None:
        retangulo = pygame.Rect(0, 0, 100, 100)
        retangulo.midtop = (centro_x, y)
        pygame.draw.rect(superficie, BRANCO, retangulo, 2)
        aviso = fonte_qr.render("sem qrcode.png", True, BRANCO)
        superficie.blit(aviso, aviso.get_rect(center=retangulo.center))
        return retangulo
    retangulo = imagem_qr.get_rect(midtop=(centro_x, y))
    superficie.blit(imagem_qr, retangulo)
    dica = fonte_qr.render("escaneie ou clique", True, TEXTO_SUAVE)
    superficie.blit(dica, dica.get_rect(midtop=(centro_x, retangulo.bottom + 4)))
    return retangulo


def criar_face_cartao(lado, opacidade, mouse_em_cima):
    """Desenha a frente ou o verso numa imagem do tamanho do card."""
    face = pygame.Surface(CARTAO.size, pygame.SRCALPHA)
    face.fill(FUNDO_CARTAO)
    pygame.draw.rect(face, AZUL_ZAMP, face.get_rect(), 3)                  # borda azul sólida
    if lado == "frente":                                                   # logotipo ZAMP em ASCII
        for x, y, char, cor in pontos_do_logo():
            desenhar_caractere_px(face, x, y, char, cor)

    conteudo = pygame.Surface(CARTAO.size, pygame.SRCALPHA)
    x = 28
    largura_util = CARTAO.width - 2 * x
    if lado == "frente":
        desenhar_faixa(conteudo, CONVITE["faixa"], 116)
        for i, linha in enumerate(CONVITE["titulo"]):
            desenhar_texto(conteudo, linha, fonte_cartao_titulo, BRANCO, x, 146 + i * 50)
        for i, linha in enumerate(quebrar_linhas(CONVITE["descricao"], fonte_cartao_texto, largura_util)):
            desenhar_texto(conteudo, linha, fonte_cartao_texto, BRANCO, x, 266 + i * 24)

        for i, chave in enumerate(["data", "horario", "local"]):          # lista com "+" azul
            y = 340 + i * 34
            desenhar_texto(conteudo, "+", fonte_cartao_lista, AZUL_CLARO, x, y)
            desenhar_texto(conteudo, CONVITE[chave], fonte_cartao_lista, BRANCO, x + 26, y)
            if chave == "local" and CONVITE.get("local_detalhe"):       # segunda linha, menor
                desenhar_texto(conteudo, CONVITE["local_detalhe"], fonte_verso, TEXTO_SUAVE, x + 26, y + 25)

        pygame.draw.line(conteudo, AZUL_ZAMP, (300, 334), (300, 448), 2)  # divisória
        centro_qr = QR_CENTRO_X
        for i, linha in enumerate(CONVITE["presenca"]):
            img = fonte_cartao_texto.render(linha, True, BRANCO)
            conteudo.blit(img, img.get_rect(midtop=(centro_qr, 330 + i * 21)))
        desenhar_qr(conteudo, centro_qr, QR_TOPO)
        texto_botao = CONVITE["botao_frente"]
    else:
        desenhar_faixa(conteudo, CONVITE["faixa_verso"], 30)    # no verso não há logotipo: mais espaço

        # objetivo: texto corrido, quebrado em linhas
        y = 72
        desenhar_texto(conteudo, "+", fonte_cartao_lista, AZUL_CLARO, x, y)
        desenhar_texto(conteudo, "Objetivo", fonte_cartao_lista, CIANO, x + 26, y)
        y += 30
        for linha in quebrar_linhas(CONVITE["objetivo"], fonte_verso, largura_util):
            desenhar_texto(conteudo, linha, fonte_verso, BRANCO, x, y)
            y += 21

        # programação: duração à esquerda (ciano) e atividade à direita
        y += 22
        desenhar_texto(conteudo, "+", fonte_cartao_lista, AZUL_CLARO, x, y)
        desenhar_texto(conteudo, "Programação", fonte_cartao_lista, CIANO, x + 26, y)
        y += 32
        coluna_atividade = x + 74
        for duracao, atividade in CONVITE["programacao"]:
            desenhar_texto(conteudo, duracao, fonte_verso, CIANO, x, y)
            linhas = quebrar_linhas(atividade, fonte_verso, CARTAO.width - coluna_atividade - x)
            for i, linha in enumerate(linhas):
                desenhar_texto(conteudo, linha, fonte_verso, BRANCO, coluna_atividade, y + i * 19)
            y += len(linhas) * 20 + 12
        texto_botao = CONVITE["botao_verso"]

    desenhar_botao_cheio(conteudo, BOTAO_CARTAO, texto_botao, mouse_em_cima)
    conteudo.set_alpha(int(255 * max(0.0, min(1.0, opacidade))))
    face.blit(conteudo, (0, 0))
    return face


def cartao_pronto(t):
    """O card só aceita cliques depois de montado e quando não está no meio de uma virada."""
    tempo = t - inicio_estado - INICIO_CARTAO
    return estado == "chegada" and tempo > CONTEUDO_APARECE + 0.6 and t - cartao["inicio"] >= DURACAO_FLIP


def virar_cartao(t):
    cartao["lado"] = "verso" if cartao["lado"] == "frente" else "frente"
    cartao["inicio"] = t


def desenhar_cartao(tela, t, mouse_em_cima):
    tempo = t - inicio_estado - INICIO_CARTAO       # segundos desde o início da montagem
    if tempo <= 0:
        return

    # 1) montagem: os caracteres voam da mão do astronauta até a borda e o logotipo do card
    if tempo < CONTEUDO_APARECE + 0.3:
        for p in particulas:
            k = (tempo - p["atraso"]) / DURACAO_MONTAGEM
            if k <= 0:
                continue
            s = suavizar(min(1.0, k))
            x = p["ox"] + (p["x"] - p["ox"]) * s
            y = p["oy"] + (p["y"] - p["oy"]) * s - math.sin(s * math.pi) * p["arco"]
            if k >= 1:
                desenhar_caractere_px(tela, x, y, p["char"], p["cor"])
            else:
                desenhar_caractere_px(tela, x, y, p["voo"], CIANO)
    if tempo < CONTEUDO_APARECE:
        return

    # 2) card montado: o fundo e o texto surgem, e o card pode virar (fecha na horizontal e abre do outro lado)
    surge = min(1.0, (tempo - CONTEUDO_APARECE) / 0.3)
    opacidade = (tempo - CONTEUDO_APARECE - 0.2) / 0.6
    k = (t - cartao["inicio"]) / DURACAO_FLIP
    if k >= 1:
        lado, escala_x = cartao["lado"], 1.0
    elif k < 0.5:
        lado = "verso" if cartao["lado"] == "frente" else "frente"   # ainda mostra o lado antigo
        escala_x = max(0.03, 1 - 2 * k)
    else:
        lado, escala_x = cartao["lado"], max(0.03, 2 * k - 1)

    face = criar_face_cartao(lado, opacidade, mouse_em_cima and k >= 1)
    largura = max(1, int(face.get_width() * escala_x))
    if escala_x < 1:
        face = pygame.transform.smoothscale(face, (largura, face.get_height()))
    if surge < 1:
        face.set_alpha(int(255 * surge))
    tela.blit(face, (CARTAO.centerx - largura / 2, CARTAO.top))

    # rodapé discreto, fora do card
    tela.fill(COR_FUNDO, (CARTAO.left, CARTAO.bottom + 14, CARTAO.width, 26))
    desenhar_espacado(tela, CONVITE["rodape"], fonte_rodape, CINZA, CARTAO.centerx, CARTAO.bottom + 18,
                      espaco=3, opacidade=opacidade)


# ---------------- mudanças de momento (estado) ----------------
def mudar_estado(novo, t):
    global estado, inicio_estado
    estado, inicio_estado = novo, t
    if novo == "chegada":                      # toda chegada começa com o card de frente
        cartao["lado"], cartao["inicio"] = "frente", -10.0


def iniciar_conexao(t):
    global progresso, alvo
    if MOVIMENTO_REDUZIDO:                     # sem viagem animada: vai direto à chegada
        progresso = alvo = 1.0
        mudar_estado("chegada", t)
    else:
        mudar_estado("partida", t)


def pular_viagem(t):
    global progresso, alvo
    progresso = alvo = 1.0
    mudar_estado("chegada", t)
    trocar_pose("frente", t)


def rolar(quanto, t):
    """quanto > 0 avança, quanto < 0 volta. A rolagem só mexe no ALVO; o progresso segue suave."""
    global alvo
    if estado == "viagem":
        alvo = max(0.0, min(1.0, alvo + quanto))
    elif estado == "chegada" and quanto < 0:   # subir na chegada volta para a viagem
        alvo = max(0.0, 1.0 + quanto)
        mudar_estado("viagem", t)
        trocar_pose("voando", t)


# ---------------- preparação ----------------
pygame.init()
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Convite ZAMPERS")
relogio = pygame.time.Clock()

# fontes: a da grade (monoespaçada, pequena) e as dos textos
fonte = pygame.font.SysFont("consolas,couriernew,monospace", TAMANHO_FONTE, bold=True)
CEL_L, CEL_A = fonte.size("@")           # largura e altura de UMA célula, em pixels
cache_letras = {}                        # dicionário: (letra, cor) -> imagem pronta
fonte_logo = pygame.font.SysFont("consolas,couriernew,monospace", 30, bold=True)
fonte_titulo = pygame.font.SysFont("consolas,couriernew,monospace", 40, bold=True)
fonte_media = pygame.font.SysFont("consolas,couriernew,monospace", 20)
fonte_botao = pygame.font.SysFont("consolas,couriernew,monospace", 24, bold=True)
fonte_pequena = pygame.font.SysFont("consolas,couriernew,monospace", 16)
fonte_titulo2 = pygame.font.SysFont("consolas,couriernew,monospace", 32, bold=True)
fonte_cartao_titulo = pygame.font.SysFont("consolas,couriernew,monospace", 44, bold=True)
fonte_cartao_texto = pygame.font.SysFont("consolas,couriernew,monospace", 17)
fonte_cartao_lista = pygame.font.SysFont("consolas,couriernew,monospace", 19)
fonte_faixa = pygame.font.SysFont("consolas,couriernew,monospace", 16)
fonte_botao_cartao = pygame.font.SysFont("consolas,couriernew,monospace", 22, bold=True)
fonte_qr = pygame.font.SysFont("consolas,couriernew,monospace", 11, bold=True)
fonte_rodape = pygame.font.SysFont("consolas,couriernew,monospace", 13)
fonte_verso = pygame.font.SysFont("consolas,couriernew,monospace", 15)

# duas LISTAS de estrelas: as distantes (pontinhos) e as de profundidade (caracteres)
estrelas = []
for i in range(NUM_ESTRELAS):
    estrelas.append(criar_estrela())
estrelas_3d = [criar_estrela_3d() for i in range(NUM_ESTRELAS_3D)]

# o astronauta: lê o mapa e prepara uma imagem para cada quadro (aceno e voo)
pasta = os.path.dirname(os.path.abspath(__file__))
mapas = carregar_mapas(os.path.join(pasta, "astronauta.txt"))
imagens_astronauta = {nome: criar_imagem_astronauta(mapa) for nome, mapa in mapas.items()}

botao = pygame.Rect(600, 400, 360, 58)
botao_pular = pygame.Rect(LARGURA - 200, ALTURA - 56, 176, 36)

# estado = em que momento da experiência estamos:
#   "intro" -> (clique) -> "partida" -> (gesto) -> "viagem" -> (fim da rolagem) -> "chegada"
estado = "intro"
inicio_estado = 0.0                      # quando entramos no estado atual (segundos)
progresso = 0.0                          # onde o astronauta ESTÁ na viagem (0 a 1)
alvo = 0.0                               # para onde a rolagem mandou ir (0 a 1)
virada = {"de": "frente", "para": "frente", "inicio": -10.0}
cartao = {"lado": "frente", "inicio": -10.0}     # qual lado do card está à mostra
particulas = criar_particulas()
caminho_qr = os.path.join(pasta, ARQUIVO_QR)
imagem_qr = preparar_qr(caminho_qr) if os.path.exists(caminho_qr) else None
cursor_de_mao = False

# ---------------- loop principal ----------------
rodando = True
dt = 0                                   # segundos desde o quadro anterior
while rodando:
    t = pygame.time.get_ticks() / 1000   # segundos desde que o programa abriu
    mouse = pygame.mouse.get_pos()
    mouse_no_botao = estado == "intro" and botao.collidepoint(mouse)
    mouse_no_pular = estado in ("partida", "viagem") and botao_pular.collidepoint(mouse)
    botao_do_cartao = BOTAO_CARTAO.move(CARTAO.left, CARTAO.top)      # o botão do card, na tela
    mouse_no_cartao = cartao_pronto(t) and botao_do_cartao.collidepoint(mouse)
    qr_na_tela = pygame.Rect(0, 0, *(imagem_qr.get_size() if imagem_qr else (0, 0)))
    qr_na_tela.midtop = (CARTAO.left + QR_CENTRO_X, CARTAO.top + QR_TOPO)
    mouse_no_qr = cartao_pronto(t) and cartao["lado"] == "frente" and qr_na_tela.collidepoint(mouse)

    # 1) eventos: o que o usuário fez?
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if mouse_no_botao:
                iniciar_conexao(t)
            elif mouse_no_pular:
                pular_viagem(t)
            elif mouse_no_cartao:
                virar_cartao(t)
            elif mouse_no_qr:
                webbrowser.open(CONVITE["link_presenca"])   # abre o formulário de presença                    # "Ver detalhes" / "Voltar à frente"
        elif evento.type == pygame.MOUSEWHEEL:
            # rodinha para baixo = número negativo = avançar
            rolar(-getattr(evento, "precise_y", evento.y) * PASSO_ROLAGEM, t)
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False
            elif evento.key == pygame.K_RETURN and estado == "intro":
                iniciar_conexao(t)                 # Enter também inicia (teclado)
            elif evento.key == pygame.K_RETURN and cartao_pronto(t):
                virar_cartao(t)                    # Enter também vira o card
            elif evento.key in (pygame.K_DOWN, pygame.K_PAGEDOWN, pygame.K_SPACE):
                rolar(0.06, t)                     # setas também controlam a viagem
            elif evento.key in (pygame.K_UP, pygame.K_PAGEUP):
                rolar(-0.06, t)
            elif evento.key == pygame.K_END and estado in ("partida", "viagem"):
                pular_viagem(t)

    mao = mouse_no_botao or mouse_no_pular or mouse_no_cartao or mouse_no_qr
    if mao != cursor_de_mao:                       # só troca o cursor quando muda
        cursor_de_mao = mao
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if mao else pygame.SYSTEM_CURSOR_ARROW)
        except pygame.error:
            pass                                   # alguns sistemas não têm cursor de "mãozinha"

    # 2) atualizar: o que muda neste quadro?
    if estado == "partida" and t - inicio_estado >= DURACAO_GESTO:
        mudar_estado("viagem", t)                  # terminou o gesto: gira e começa a viagem
        trocar_pose("voando", t)

    progresso_anterior = progresso
    if estado == "viagem":
        progresso += (alvo - progresso) * min(1.0, dt * 5)   # segue o alvo com suavidade
        if alvo >= 1 and progresso > 0.995:
            progresso = 1.0
            mudar_estado("chegada", t)             # chegou: desacelera, vira de frente e acena
            trocar_pose("frente", t)
    velocidade = (progresso - progresso_anterior) * DISTANCIA_VIAGEM / dt if dt > 0 else 0
    camera = progresso * DISTANCIA_VIAGEM + t * 0.04     # + uma deriva lenta, mesmo parado

    if estado == "intro":
        intensidade = 0.0                          # na entrada, só o céu calmo
    elif estado == "partida":
        intensidade = (t - inicio_estado) / DURACAO_GESTO    # as estrelas de profundidade aparecem
    elif estado == "viagem":
        intensidade = 1.0
    else:
        intensidade = 0.45                         # na chegada, o céu fica mais calmo para o convite

    atualizar_estrelas(estrelas, dt)

    # 3) desenho: pintamos a tela do zero, de trás para a frente
    tela.fill(COR_FUNDO)
    desenhar_estrelas(tela, estrelas, t)
    desenhar_estrelas_3d(tela, estrelas_3d, camera, velocidade, intensidade, t)
    desenhar_astronauta(tela, t)
    desenhar_interface(tela, t, mouse_no_botao, mouse_no_pular, mouse_no_cartao)
    pygame.display.flip()

    # 4) ritmo: espera para dar 60 quadros por segundo e mede quanto tempo passou
    dt = relogio.tick(FPS) / 1000

pygame.quit()
