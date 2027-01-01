import * as hmUI from '@zos/ui'
import { px } from '@zos/utils'
import { SONS, ler, gravar, toca, hh } from '../utils/config'
import { agendar, rotuloProximo, testar15s } from '../utils/agenda'
import { tocar, vibrar, soltar } from '../utils/audio'

const BRANCO = 0xffffff
const CINZA = 0xa8a8a8
const AMBAR = 0xffb000
const CARTAO = 0x1c1c1c
const BOTAO = 0x3a3a3a
const TOQUE = 0x606060

let c
let atualizar = []

function texto(o) {
  return hmUI.createWidget(hmUI.widget.TEXT, Object.assign({
    x: px(60), w: px(360), h: px(40), color: BRANCO, text_size: px(28),
    align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V
  }, o))
}

function botao(o) {
  return hmUI.createWidget(hmUI.widget.BUTTON, Object.assign({
    radius: px(28), normal_color: BOTAO, press_color: TOQUE, color: BRANCO, text_size: px(28)
  }, o))
}

function cartao(y, h) {
  hmUI.createWidget(hmUI.widget.FILL_RECT, { x: px(40), y: px(y), w: px(400), h: px(h), radius: px(30), color: CARTAO })
}

function mudou() {
  gravar(c)
  mostrar()
}

// Abrir o app so mostra e reagenda: nao grava nada
function mostrar() {
  agendar(c)
  atualizar.forEach((f) => f())
}

// Linha com menos e mais nas pontas e o valor no meio
function ajuste(y, titulo, valor, passo) {
  cartao(y, 124)
  texto({ y: px(y + 10), h: px(34), color: CINZA, text_size: px(24), text: titulo })
  botao({ x: px(56), y: px(y + 44), w: px(80), h: px(68), text: '-', text_size: px(40), click_func: () => { passo(-1); mudou() } })
  botao({ x: px(344), y: px(y + 44), w: px(80), h: px(68), text: '+', text_size: px(40), click_func: () => { passo(1); mudou() } })
  const w = texto({ x: px(140), y: px(y + 44), w: px(200), h: px(68), text_size: px(32), text: valor() })
  atualizar.push(() => w.setProperty(hmUI.prop.TEXT, valor()))
}

function chave(y, titulo, campo) {
  const rot = () => titulo + ': ' + (c[campo] ? 'sim' : 'não')
  const b = botao({
    x: px(40), y: px(y), w: px(400), h: px(84), radius: px(30), normal_color: CARTAO, text: rot(),
    click_func: () => { c[campo] = !c[campo]; if (campo === 'vibrar' && c.vibrar) vibrar(); mudou() }
  })
  atualizar.push(() => b.setProperty(hmUI.prop.TEXT, rot()))
}

function resumo() {
  if (!c.ligado) return 'Bipe desligado'
  if (!c.silencio || c.de === c.ate) return 'Toca o dia todo'
  let ultima = (c.de + 23) % 24
  while (!toca(c, ultima)) ultima = (ultima + 23) % 24
  return 'Toca das ' + hh(c.ate) + ' às ' + hh(ultima)
}

Page({
  build() {
    c = ler()
    atualizar = []
    texto({ y: px(44), h: px(44), text_size: px(34), text: 'Bipe de hora' })
    const prox = texto({ y: px(90), h: px(38), color: AMBAR, text_size: px(28), text: '' })
    atualizar.push(() => prox.setProperty(hmUI.prop.TEXT, 'Próximo: ' + rotuloProximo(c)))

    const rotLigado = () => (c.ligado ? 'LIGADO' : 'DESLIGADO')
    const lig = botao({
      x: px(100), y: px(142), w: px(280), h: px(84), radius: px(42), text: rotLigado(), text_size: px(32),
      click_func: () => { c.ligado = !c.ligado; mudou() }
    })
    atualizar.push(() => lig.setProperty(hmUI.prop.TEXT, rotLigado()))

    // Som
    cartao(246, 206)
    texto({ y: px(256), h: px(34), color: CINZA, text_size: px(24), text: 'Som' })
    const nome = texto({ x: px(60), y: px(290), h: px(56), text_size: px(32), text: '' })
    atualizar.push(() => nome.setProperty(hmUI.prop.TEXT, (c.som + 1) + '. ' + SONS[c.som].nome))
    const trocar = (d) => { c.som = (c.som + d + SONS.length) % SONS.length; mudou(); tocar(c.som, c.volume) }
    botao({ x: px(56), y: px(360), w: px(90), h: px(76), text: '<', text_size: px(38), click_func: () => trocar(-1) })
    botao({ x: px(156), y: px(360), w: px(168), h: px(76), text: 'Ouvir', click_func: () => tocar(c.som, c.volume) })
    botao({ x: px(334), y: px(360), w: px(90), h: px(76), text: '>', text_size: px(38), click_func: () => trocar(1) })

    ajuste(468, 'Volume', () => c.volume + '%', (d) => {
      c.volume = Math.max(10, Math.min(100, c.volume + d * 10))
      tocar(c.som, c.volume)
    })

    // Periodo sem tocar
    chave(608, 'Período sem tocar', 'silencio')
    ajuste(708, 'Silêncio a partir de', () => hh(c.de), (d) => { c.de = (c.de + d + 24) % 24 })
    ajuste(848, 'Volta a tocar às', () => hh(c.ate), (d) => { c.ate = (c.ate + d + 24) % 24 })
    const res = texto({ y: px(980), h: px(44), color: AMBAR, text_size: px(26), text: '' })
    atualizar.push(() => res.setProperty(hmUI.prop.TEXT, resumo()))

    chave(1036, 'Vibrar junto', 'vibrar')
    chave(1136, 'Mudo no Não perturbe', 'naoPerturbe')

    const teste = botao({
      x: px(60), y: px(1244), w: px(360), h: px(84), radius: px(42), text: 'Testar em 15 s',
      click_func: () => teste.setProperty(hmUI.prop.TEXT, testar15s() ? 'Feche o app e aguarde' : 'Falhou ao agendar')
    })
    texto({ y: px(1336), h: px(70), color: CINZA, text_size: px(22), text_style: hmUI.text_style.WRAP, text: 'O teste toca com o app fechado e a tela apagada.' })
    hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 0, y: px(1406), w: px(480), h: px(90), color: 0x000000 })
    mostrar()
  },
  onDestroy() { soltar() }
})
