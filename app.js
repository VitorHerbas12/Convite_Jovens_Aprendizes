'use strict';
/* =====================================================================
   Convite · Encontro de jovens aprendizes ZAMP — versão web
   Porta do protótipo em Python (convite.py) para o navegador.
   Esta página NÃO coleta dados: a confirmação de presença acontece no
   formulário oficial definido em CONVITE.linkPresenca.
   ===================================================================== */

// ================= CONFIGURAÇÃO (troque os textos e o link aqui) =================
const CONVITE = {
  descricao: 'Uma pausa para trocar experiências e construir novas conexões.',
  data: 'Quinta-feira, 10/12/2026',
  horario: 'Das 10h às 12h',
  local: 'Footlong',
  localDetalhe: 'Sala 12 · 13º andar',
  objetivo: 'Vamos conversar sobre como vocês estão, como está o curso e quais dúvidas e expectativas têm para a carreira. Um momento para compartilhar experiências, ouvir uns aos outros e pensar nos próximos passos juntos.',
  programacao: [
    ['15 min', 'Boas-vindas e apresentação dos participantes'],
    ['25 min', 'Aprendizados do curso e o que desejam aprender ou desenvolver na ZAMP'],
    ['15 min', 'Coffee break'],
    ['20 min', 'Expectativas de carreira e desenvolvimento profissional'],
    ['15 min', 'Espaço para sugestões e encerramento'],
  ],
  rodape: '10/12/2026 • 10H ÀS 12H • FOOTLONG',
  // Formulário oficial de confirmação de presença (Google Forms ou Microsoft Forms da empresa)
  linkPresenca: 'https://forms.gle/VL58dgP9Dr6mRZdL7',
};
// Só aceitamos links de formulários conhecidos e com https (evita trocar por um link falso sem querer)
const HOSTS_PERMITIDOS = ['forms.gle', 'docs.google.com', 'forms.office.com', 'forms.microsoft.com'];

// ================= CORES =================
const BRANCO = '#ffffff', CINZA = '#c4ccde', CINZA_ESCURO = '#78849e', CIANO = '#5adcff', AZUL_ZAMP = '#285aff',
  AZUL_ESCURO = '#162a78', AZUL_NOITE = '#080e28', AZUL_ACINZENTADO = '#5c70a5', DOURADO = '#ffc850', LARANJA = '#cd7d28';

const $ = s => document.querySelector(s);
const reduzido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ================= 1. TEXTOS DO CONVITE (sempre como texto, nunca como HTML) =================
function preencherTextos() {
  document.querySelectorAll('[data-texto]').forEach(el => { el.textContent = CONVITE[el.dataset.texto] || ''; });
  const corpo = $('#programacao');
  for (const [duracao, atividade] of CONVITE.programacao) {
    const tr = document.createElement('tr');
    const a = document.createElement('td'); a.textContent = duracao;
    const b = document.createElement('td'); b.textContent = atividade;
    tr.append(a, b); corpo.append(tr);
  }
  let link = null;
  try {
    const u = new URL(CONVITE.linkPresenca);
    if (u.protocol === 'https:' && HOSTS_PERMITIDOS.includes(u.hostname)) link = u.href;
  } catch (e) { /* link inválido: os botões ficam desativados */ }
  document.querySelectorAll('[data-link-presenca]').forEach(a => {
    if (link) a.href = link;
    else { a.removeAttribute('href'); a.setAttribute('aria-disabled', 'true'); a.title = 'Link de confirmação ainda não definido'; }
  });
  // saudação: cada letra vira um <span> para a onda ciano
  const s = $('#saudacao-onda');
  const letras = [...s.textContent];
  s.textContent = '';
  letras.forEach(c => { const sp = document.createElement('span'); sp.textContent = c; s.append(sp); });
  // logotipo ZAMP em letras grandes de "#"
  const LETRAS = {
    Z: ['######', '######', '...##.', '..##..', '.##...', '######', '######'],
    A: ['.####.', '##..##', '##..##', '######', '##..##', '##..##', '##..##'],
    M: ['##...##', '###.###', '#######', '##.#.##', '##...##', '##...##', '##...##'],
    P: ['#####.', '##..##', '##..##', '#####.', '##....', '##....', '##....'],
  };
  const logo = $('#logo-ascii');
  for (let lin = 0; lin < 7; lin++) {
    const linha = [...'ZAMP'].map(l => LETRAS[l][lin].replace(/#/g, '##').replace(/\./g, '  ')).join('    ');
    const el = document.createElement(lin < 2 ? 'b' : 'span');
    el.textContent = linha + '\n';
    logo.append(el);
  }
}

// ================= 2. ASTRONAUTA EM ASCII (mesmas regras do convite.py) =================
const TRAJE = { rampa: '.:-=+o0O%@', base: 0.62, cores: [BRANCO, CINZA, AZUL_ZAMP], contorno: CIANO };
const ESTILOS = {
  H: TRAJE, T: TRAJE, A: TRAJE, L: { ...TRAJE, base: 0.72 },
  O: { rampa: ':-=o0O', base: 0.55, cores: [CINZA, CINZA_ESCURO, AZUL_ZAMP], contorno: CIANO },
  M: { rampa: ':-=+#', base: 0.45, cores: [CINZA, AZUL_ACINZENTADO, AZUL_ESCURO], contorno: AZUL_ZAMP },
  N: { rampa: '-=#', base: 0.60, cores: [CIANO, AZUL_ZAMP, AZUL_ESCURO] },
  C: { rampa: '-=#', base: 0.60, cores: [CIANO, AZUL_ZAMP, AZUL_ESCURO] },
  V: { rampa: '  .', base: 0.30, cores: [AZUL_ESCURO, AZUL_NOITE, AZUL_NOITE], grupo: 'VREB', borda: ['#', AZUL_ZAMP] },
  R: { rampa: '.:;', base: 0.70, cores: [CIANO, CIANO, AZUL_ZAMP], grupo: 'VREB' },
  E: { rampa: '@', base: 1, cores: [CIANO, CIANO, CIANO] },
  B: { rampa: '@', base: 1, cores: [CIANO, CIANO, CIANO] },
  G: { rampa: '=#', base: 0.90, cores: [DOURADO, DOURADO, LARANJA] },
  P: { rampa: ' ', base: 0.30, cores: [AZUL_NOITE, AZUL_NOITE, AZUL_NOITE], borda: ['=', AZUL_ZAMP] },
};
const TEXTO_PAINEL = 'ZAMPERS';

function sorteioFixo(lin, col) {                 // sempre o mesmo número para a mesma célula
  let x = (lin * 1000 + col) | 0;
  x = Math.imul(x ^ (x >>> 16), 0x45d9f3b); x = Math.imul(x ^ (x >>> 16), 0x45d9f3b); x ^= x >>> 16;
  return (x >>> 0) / 4294967296;
}

function escolherCaractere(mapa, lin, col) {
  const letra = mapa[lin][col], estilo = ESTILOS[letra], grupo = estilo.grupo || letra, rampa = estilo.rampa;
  const vizinha = (l, c) => (l >= 0 && l < mapa.length && c >= 0 && c < mapa[0].length) ? mapa[l][c] : '.';
  const mesma = (l, c) => grupo.includes(vizinha(l, c));
  let prof = 4;
  for (let k = 1; k < 4; k++) {
    if (!(mesma(lin - k, col) && mesma(lin + k, col) && mesma(lin, col - 2 * k) && mesma(lin, col + 2 * k))) { prof = k; break; }
  }
  let brilho = estilo.base - 0.2 + 0.4 * (prof - 1) / 3 + (sorteioFixo(lin, col) - 0.5) * 0.2;
  const luz = !mesma(lin - 1, col) || !mesma(lin, col + 1);
  const sombra = !mesma(lin + 1, col) || !mesma(lin, col - 1);
  if (estilo.borda && (luz || sombra)) return estilo.borda;
  if (luz) brilho = 1;
  else if (sombra) {
    if (estilo.contorno && (vizinha(lin + 1, col) === '.' || vizinha(lin, col - 1) === '.')) return [rampa[Math.floor(rampa.length / 2)], estilo.contorno];
    brilho = 0.15;
  }
  brilho = Math.max(0, Math.min(1, brilho));
  const c = rampa[Math.round(brilho * (rampa.length - 1))];
  const [cl, cm, cs] = estilo.cores;
  return [c, brilho > 0.75 ? cl : brilho > 0.4 ? cm : cs];
}

const FONTE_MONO = 'Consolas, "Cascadia Mono", "Courier New", monospace';
function criarImagem(mapa, escala) {        // desenha o astronauta uma vez numa imagem
  const tam = 11 * escala;
  const tmp = document.createElement('canvas').getContext('2d');
  tmp.font = `bold ${tam}px ${FONTE_MONO}`;
  const cw = Math.ceil(tmp.measureText('@').width), ch = tam;
  const cv = document.createElement('canvas');
  cv.width = mapa[0].length * cw; cv.height = mapa.length * ch;
  const g = cv.getContext('2d');
  g.font = tmp.font; g.textBaseline = 'top';
  const painel = [];
  for (let lin = 0; lin < mapa.length; lin++) {
    for (let col = 0; col < mapa[0].length; col++) {
      const letra = mapa[lin][col];
      if (letra === '.') continue;
      if (letra === 'P') painel.push([lin, col]);
      const [c, cor] = escolherCaractere(mapa, lin, col);
      g.fillStyle = '#000'; g.fillRect(col * cw, lin * ch, cw, ch);      // tampa as estrelas atrás
      g.fillStyle = cor; g.fillText(c, col * cw, lin * ch);
    }
  }
  if (painel.length) {
    const ls = painel.map(p => p[0]), cs = painel.map(p => p[1]);
    const linMeio = Math.floor((Math.min(...ls) + Math.max(...ls)) / 2);
    const inicio = Math.floor((Math.min(...cs) + Math.max(...cs)) / 2) - Math.floor(TEXTO_PAINEL.length / 2);
    g.fillStyle = BRANCO;
    [...TEXTO_PAINEL].forEach((c, i) => g.fillText(c, (inicio + i) * cw, linMeio * ch));
  }
  return cv;
}

// ================= 3. CENA: estado, estrelas, trajeto =================
const tela = $('#ceu'), ctx = tela.getContext('2d');
let W = 0, H = 0, DPR = 1, estreito = false;
let imagens = {};
let iniciado = false, inicioPartida = -10, tChegada = -10, naChegada = false, revelado = false;
const virada = { de: 'frente', para: 'frente', inicio: -10 };
let progresso = 0, progressoAnterior = 0, particulas = [];
let progressoForcado = null;   // só para testes (?p=)

function redimensionar() {
  DPR = Math.min(2, window.devicePixelRatio || 1);
  W = window.innerWidth; H = window.innerHeight; estreito = W < 760;
  tela.width = Math.round(W * DPR); tela.height = Math.round(H * DPR);
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  criarEstrelas();
}

let estrelas = [], estrelas3d = [];
function criarEstrelas() {
  const n = Math.round(W * H / 6500);
  estrelas = Array.from({ length: n }, () => ({
    x: Math.random() * W, y: Math.random() * H, tam: Math.random() < 0.25 ? 2 : 1,
    cor: Math.random() < 0.85 ? '255,255,255' : Math.random() < 0.8 ? '90,220,255' : '255,200,80',
    brilho: 0.25 + Math.random() * 0.75, fase: Math.random() * 6.28, ritmo: 0.6 + Math.random() * 1.4, deriva: 4 + Math.random() * 10,
  }));
  const n3 = estreito ? 170 : 320;
  estrelas3d = Array.from({ length: n3 }, () => {
    const ang = Math.random() * 6.283, raio = Math.sqrt(0.04 + Math.random() * 0.96);
    const r = Math.random();
    return { x: Math.cos(ang) * raio * 1.7, y: Math.sin(ang) * raio, z0: Math.random() * 6,
      cor: r < 0.45 ? [255, 255, 255] : r < 0.8 ? [90, 220, 255] : [40, 90, 255], fase: Math.random() * 6.28 };
  });
}

function pontoDeFuga() { return estreito ? [W * 0.5, H * 0.3] : [W * 0.72, H * 0.46]; }
function projetar(e, camera) {
  const z = ((e.z0 - camera) % 6 + 6) % 6 + 0.2;
  const [px, py] = pontoDeFuga(), lente = Math.min(W, H) * 0.55;
  return [px + e.x / z * lente, py + e.y / z * lente, z];
}

// posição do astronauta (centro x, centro y, altura) ao longo da viagem: 0 = início, 1 = chegada
function trajeto(p) {
  const pontos = estreito
    ? [[0, .5, .23, .40], [.15, .38, .42, .34], [.4, .55, .36, .30], [.65, .45, .5, .32], [.88, .5, .32, .34], [1, .5, .18, .32]]
    : [[0, .27, .5, .9], [.15, .36, .5, .62], [.4, .42, .44, .55], [.65, .38, .55, .58], [.88, .32, .48, .7], [1, .27, .5, .9]];
  for (let i = 0; i < pontos.length - 1; i++) {
    const [p0, x0, y0, s0] = pontos[i], [p1, x1, y1, s1] = pontos[i + 1];
    if (p <= p1) {
      let k = Math.max(0, (p - p0) / (p1 - p0)); k = k * k * (3 - 2 * k);
      return [W * (x0 + (x1 - x0) * k), H * (y0 + (y1 - y0) * k), H * (s0 + (s1 - s0) * k)];
    }
  }
  const u = pontos[pontos.length - 1]; return [W * u[1], H * u[2], H * u[3]];
}

function trocarPose(nova, t) { if (nova !== virada.para) { virada.de = virada.para; virada.para = nova; virada.inicio = t; } }
function poseAtual(t) {
  const k = (t - virada.inicio) / 0.6;
  if (reduzido || progressoForcado !== null || k >= 1) return [virada.para, 1];
  return k < 0.5 ? [virada.de, 1 - k * 1.9] : [virada.para, 0.05 + (k - 0.5) * 1.9];
}
function quadroDoAceno(t) {
  const ordem = ['aceno_1', 'aceno_2', 'aceno_3', 'aceno_2'];
  if (reduzido) return 'aceno_2';
  if (naChegada) {
    const r = t - tChegada - 0.6;
    if (r >= 0 && r < 2) return ordem[Math.floor(r * 6) % 4];        // acena UMA vez na chegada
    if (r >= 2.8 && r < 4.2) return 'aceno_3';                        // gesto de apresentar o convite
    return 'aceno_2';
  }
  if (iniciado && t - inicioPartida < 1.2) return ordem[Math.floor((t - inicioPartida) * 8) % 4];   // "vem comigo"
  if (!iniciado) { const c = t % 7; if (c < 2.4) return ordem[Math.floor(c * 6) % 4]; }
  return 'aceno_2';
}

// ================= 4. CONVITE: chegada e montagem do card =================
function chegar(t) {
  naChegada = true; tChegada = t;
  $('#chegada').classList.add('chegou');
  if (revelado) return;
  revelado = true;
  const cartao = $('#cartao');
  if (reduzido) { cartao.classList.add('revelado'); return; }
  // caracteres saem da mão do astronauta e voam até a borda do card
  const r = cartao.getBoundingClientRect();
  const [cx, cy, alt] = trajeto(1), larg = alt * 546 / 616;
  const mao = [cx - larg / 2 + larg * 0.82, cy - alt / 2 + alt * 0.2];
  const alvos = [];
  for (let x = r.left; x <= r.right; x += 12) { alvos.push([x, r.top]); alvos.push([x, r.bottom]); }
  for (let y = r.top; y <= r.bottom; y += 14) { alvos.push([r.left, y]); alvos.push([r.right, y]); }
  particulas = alvos.map(([x, y]) => ({ x, y, ox: mao[0] + (Math.random() - .5) * 60, oy: mao[1] + (Math.random() - .5) * 60,
    c: '.:+*'[Math.floor(Math.random() * 4)], atraso: Math.random() * 0.4, arco: (Math.random() - .5) * 120, t0: t + 2.8 }));
  setTimeout(() => cartao.classList.add('revelado'), 4200);
}

function virarCartao() {
  const cartao = $('#cartao'), virado = cartao.classList.toggle('virado');
  const frente = $('#face-frente'), verso = $('#face-verso');
  frente.inert = virado; verso.inert = !virado;
  frente.setAttribute('aria-hidden', String(virado)); verso.setAttribute('aria-hidden', String(!virado));
  setTimeout(() => (virado ? verso : frente).querySelector('button, a[href]')?.focus(), reduzido ? 0 : 350);
}

function iniciar(t) {
  if (iniciado) return;
  iniciado = true; inicioPartida = t;
  document.body.classList.remove('bloqueado');
  $('#iniciar').hidden = true; $('#dica-intro').hidden = true; $('#apos-inicio').hidden = false;
  if (reduzido) irParaConvite();
}
function irParaConvite() {
  if (!iniciado) { iniciado = true; inicioPartida = -10; document.body.classList.remove('bloqueado'); $('#iniciar').hidden = true; $('#dica-intro').hidden = true; $('#apos-inicio').hidden = false; }
  $('#chegada').scrollIntoView({ behavior: reduzido ? 'auto' : 'smooth' });
}

// ================= 5. DESENHO (um quadro) =================
function desenharCaractere(c, x, y, rgb, a) {
  ctx.fillStyle = `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${a})`; ctx.fillText(c, x, y);
}

function quadro(ms) {
  const t = ms / 1000;
  const chegada = $('#chegada');
  const fim = Math.max(1, chegada.offsetTop);
  progresso = progressoForcado ?? (iniciado ? Math.max(0, Math.min(1, window.scrollY / fim)) : 0);
  const velocidade = (progresso - progressoAnterior) * 36 * 60; progressoAnterior = progresso;

  // pose desejada: de frente na entrada e na chegada; de lado voando durante a viagem
  const partindo = iniciado && t - inicioPartida < 1.2;
  const desejada = (!iniciado || partindo || progresso >= 0.985) ? 'frente' : 'voando';
  trocarPose(desejada, t);
  if (progresso >= 0.985 && !naChegada) chegar(t);
  if (progresso < 0.95 && naChegada) { naChegada = false; chegada.classList.remove('chegou'); }
  document.body.classList.toggle('viajando', iniciado && progresso > 0.02 && progresso < 0.985);
  $('#progresso-marca').style.top = `calc(${progresso * 100}% - 6px)`;

  ctx.clearRect(0, 0, W, H);
  // estrelas distantes (pontinhos)
  const dt = 1 / 60;
  for (const e of estrelas) {
    if (!reduzido) { e.x -= e.deriva * e.tam * dt; if (e.x < 0) e.x += W; }
    const pulso = reduzido ? 0.8 : 0.55 + 0.45 * Math.sin(t * e.ritmo + e.fase);
    ctx.fillStyle = `rgba(${e.cor},${(e.brilho * pulso).toFixed(2)})`;
    ctx.fillRect(e.x, e.y, e.tam, e.tam);
  }

  // estrelas de profundidade com rastros de caracteres
  let intensidade = !iniciado ? 0 : partindo ? (t - inicioPartida) / 1.2 : progresso >= 0.985 ? 0.45 : 1;
  if (reduzido) intensidade *= 0.5;
  if (intensidade > 0) {
    ctx.font = `bold ${estreito ? 10 : 11}px ${FONTE_MONO}`; ctx.textBaseline = 'top';
    const camera = progresso * 36 + (reduzido ? 0 : t * 0.04);
    const rastro = reduzido ? 0 : Math.max(-1.2, Math.min(1.2, velocidade * 0.08));
    for (const e of estrelas3d) {
      const [x, y, z] = projetar(e, camera);
      if (x < -20 || x > W + 20 || y < -20 || y > H + 20) continue;
      const perto = (6 - z) / 6, a = (0.25 + 0.75 * perto) * (0.8 + 0.2 * Math.sin(t * 2 + e.fase)) * intensidade;
      if (Math.abs(rastro) > 0.01) {
        const [xa, ya, za] = projetar(e, camera - rastro);
        if (Math.abs(za - z) < 3) {
          const n = Math.min(Math.floor(Math.hypot(x - xa, y - ya) / 7), 16);
          for (let k = 1; k <= n; k++) {
            const f = k / (n + 1);
            desenharCaractere(f > 0.6 ? '+' : '.', xa + (x - xa) * f, ya + (y - ya) * f, e.cor, a * (0.3 + 0.7 * f));
          }
        }
      }
      desenharCaractere(z < 1.2 ? '*' : z < 3 ? '+' : '.', x, y, z < 1.2 ? [255, 255, 255] : e.cor, a);
    }
  }

  // astronauta
  const [pose, achata] = poseAtual(t);
  const img = imagens[pose === 'frente' ? quadroDoAceno(t) : 'voando'];
  let [cx, cy, alt] = trajeto(progresso);
  if (!reduzido) { cx += 3 * Math.sin(t * 0.6); cy += 7 * Math.sin(t * 1.1) * (alt / H); }
  const larg = alt * img.width / img.height;
  ctx.drawImage(img, cx - larg * achata / 2, cy - alt / 2, larg * achata, alt);

  // caracteres voando até o card
  if (particulas.length) {
    ctx.font = `bold 11px ${FONTE_MONO}`;
    let vivos = 0;
    for (const p of particulas) {
      const k = (t - p.t0 - p.atraso) / 1.2;
      if (k <= 0) { vivos++; continue; }
      if (k >= 1.25) continue;
      vivos++;
      let s = Math.min(1, k); s = s * s * (3 - 2 * s);
      const x = p.ox + (p.x - p.ox) * s, y = p.oy + (p.y - p.oy) * s - Math.sin(s * Math.PI) * p.arco;
      desenharCaractere(k >= 1 ? '#' : p.c, x, y, k >= 1 ? [40, 90, 255] : [90, 220, 255], 1);
    }
    if (!vivos) particulas = [];
  }

  // onda ciano na saudação
  document.querySelectorAll('#saudacao-onda span').forEach((sp, i) => sp.classList.toggle('onda', !reduzido && Math.sin(t * 3 - i * 0.5) > 0.6));

  requestAnimationFrame(quadro);
}

// ================= 6. INÍCIO =================
function iniciarPagina() {
  preencherTextos();
  redimensionar();
  const escala = Math.min(2, window.devicePixelRatio || 1) >= 1.5 ? 2 : 1.5;
  for (const [nome, mapa] of Object.entries(window.ASTRONAUTA)) imagens[nome] = criarImagem(mapa, escala);
  $('#face-verso').inert = true; $('#face-verso').setAttribute('aria-hidden', 'true');

  $('#iniciar').addEventListener('click', () => iniciar(performance.now() / 1000));
  document.querySelectorAll('[data-pular]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); irParaConvite(); }));
  document.querySelectorAll('[data-virar]').forEach(b => b.addEventListener('click', virarCartao));
  window.addEventListener('resize', redimensionar);

  // atalho para testes: ?p=0.4 (viagem) ou ?p=1 (chegada)
  const p = parseFloat(new URLSearchParams(location.search).get('p'));
  if (!Number.isNaN(p)) {
    iniciado = true; inicioPartida = -10; document.body.classList.remove('bloqueado');
    $('#iniciar').hidden = true; $('#dica-intro').hidden = true; $('#apos-inicio').hidden = false;
    progressoForcado = Math.max(0, Math.min(1, p));
    document.body.classList.add(p >= 1 ? 'teste-chegada' : 'teste-viagem');
  }
  requestAnimationFrame(quadro);
}
iniciarPagina();
