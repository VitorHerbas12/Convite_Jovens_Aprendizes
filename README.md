# Convite · Encontro de jovens aprendizes ZAMP

Convite interativo em ASCII art: um astronauta viaja pelo espaço conforme a página é rolada e chega ao convite do encontro.

- **Data:** quinta-feira, 10/12/2026 · das 10h às 12h
- **Local:** Footlong · Sala 12, 13º andar

🔗 **Ver online:** https://convite-zamp.vercel.app

## Da ideia em Python à página web

O convite nasceu como um protótipo em **Python + Pygame**, na pasta [`prototipo-python/`](prototipo-python):

| Arquivo | Função |
|---|---|
| `gerar_astronauta.py` | Desenha o astronauta com formas geométricas (elipses, cápsulas, retângulos) e salva um mapa de regiões em `astronauta.txt` |
| `astronauta.txt` | O mapa: cada letra marca uma parte do corpo (capacete, visor, traje, luvas…) nos quadros de aceno e de voo |
| `convite.py` | Transforma o mapa em caracteres ASCII com luz, sombra e volume, e roda a experiência: céu estrelado, viagem controlada pela rolagem e o card do convite montado por caracteres voando |

Depois, a mesma lógica foi portada para JavaScript + Canvas (`app.js` e `astronauta.js`) para funcionar no navegador.

Para rodar o protótipo (precisa de Python 3 e Pygame):

```bash
pip install pygame
cd prototipo-python
python convite.py
```

## Segurança e privacidade
- Página estática: sem servidor, sem banco de dados e sem campos de digitação. **Nenhum dado é coletado aqui.**
- A confirmação de presença acontece no formulário oficial (botão "Confirmar presença").
- Nada é carregado de sites de terceiros (Content-Security-Policy no `index.html`).

## Como editar
Textos, data, horário, local e link do formulário ficam no bloco `CONVITE`, no começo do `app.js`.
Veja também o `LEIA-ME.txt`.
