// Agenda de alarme persistente, no mesmo metodo do Retro Hourly Chime (MIT, (c) 2026 Pietr)
import { set, cancel, getAllAlarms, REPEAT_HOUR, REPEAT_ONCE } from '@zos/alarm'
import { Time } from '@zos/sensor'
import { getSystemMode } from '@zos/settings'
import { ler, lerUltimo, gravarUltimo, toca, hh } from './config'
import { tocar, vibrar } from './audio'

const SERVICO = 'service/bipe'

function limpar() {
  try {
    ;(getAllAlarms() || []).forEach((id) => {
      try { cancel(id) } catch (e) {}
    })
  } catch (e) {}
}

function proxima(c, hora) {
  for (let i = 1; i <= 24; i++) if (toca(c, (hora + i) % 24)) return i
  return 0
}

// Um so alarme, direto na proxima hora que deve tocar. "adiantado": acordou nos ultimos segundos da hora anterior
export function agendar(c, adiantado) {
  limpar()
  const t = new Time()
  const m = t.getMinutes()
  const s = t.getSeconds()
  const hora = adiantado ? (t.getHours() + 1) % 24 : t.getHours()
  const n = proxima(c, hora)
  if (!c.ligado || !n) return 0
  const falta = (59 - m) * 60 + (60 - s) + (n - 1) * 3600 + (adiantado ? 3600 : 0)
  return set({
    url: SERVICO,
    time: Math.floor(t.getTime() / 1000) + falta,
    repeat_type: REPEAT_HOUR,
    repeat_period: 1,
    repeat_duration: 1,
    store: true,
    param: 'hora'
  })
}

export function rotuloProximo(c) {
  const h = new Time().getHours()
  const n = c.ligado ? proxima(c, h) : 0
  return n ? hh((h + n) % 24) : '--:--'
}

export function testar15s() {
  return set({ url: SERVICO, delay: 15, repeat_type: REPEAT_ONCE, store: false, param: 'teste' })
}

function mudo(c) {
  if (!c.naoPerturbe) return false
  try {
    const m = getSystemMode() || {}
    return Boolean(m.DND || m.sleep || m.theater)
  } catch (e) {
    return false
  }
}

let ultimoTeste = 0
let ultimaHora = ''
export function acordou(param) {
  if (param !== 'hora' && param !== 'teste') return
  const c = ler()
  if (param === 'teste') {
    // o sistema pode chamar onInit e onEvent para o mesmo alarme
    if (Date.now() - ultimoTeste < 3000) return
    ultimoTeste = Date.now()
    disparar(c)
    return
  }
  const t = new Time()
  const m = t.getMinutes()
  const adiantado = m === 59 && t.getSeconds() >= 50
  if (!adiantado && m > 2) {
    agendar(c, false)
    return
  }
  const h = adiantado ? (t.getHours() + 1) % 24 : t.getHours()
  if (!toca(c, (h + 1) % 24)) agendar(c, adiantado) // pula de uma vez o periodo de silencio
  const chave = `${t.getMonth()}-${t.getDate()}-${h}`
  if (!toca(c, h) || ultimaHora === chave || lerUltimo() === chave) return
  ultimaHora = chave
  gravarUltimo(chave)
  if (!mudo(c)) disparar(c)
}

function disparar(c) {
  if (c.vibrar) vibrar()
  tocar(c.som, c.volume)
}
