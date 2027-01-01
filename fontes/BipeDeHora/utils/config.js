import { readFileSync, writeFileSync } from '@zos/fs'

export const SONS = [
  { id: 'meu_bipe', nome: 'Meu bipe' },
  { id: 'casio_classico', nome: 'Casio clássico' },
  { id: 'casio_robusto', nome: 'Casio robusto' },
  { id: 'casio_antigo', nome: 'Casio antigo' },
  { id: 'aqualand_duplo', nome: 'Aqualand duplo' },
  { id: 'aqualand_mergulho', nome: 'Aqualand mergulho' },
  { id: 'citizen_grilo', nome: 'Citizen grilo' },
  { id: 'citizen_grilo_rapido', nome: 'Grilo rápido' },
  { id: 'citizen_grilo_grave', nome: 'Grilo grave' },
  { id: 'citizen_trinado', nome: 'Citizen trinado' },
  { id: 'casio_alarme', nome: 'Casio alarme' },
  { id: 'seiko_duplo', nome: 'Seiko duplo' },
  { id: 'timex_triplo', nome: 'Timex triplo' },
  { id: 'citizen_grilo_2x', nome: 'Citizen grilo 2x' }
]

const PADRAO = {
  ligado: true,
  som: 0,
  volume: 60,
  vibrar: false,
  silencio: true,
  de: 22,
  ate: 6,
  naoPerturbe: true
}

// Ajustes em duas copias alternadas. So a tela grava, e so quando o usuario muda algo.
// O servico de hora em hora nunca escreve aqui: anota a ultima hora em outro arquivo.
const COPIAS = ['ajustes_a.json', 'ajustes_b.json']
const ANTIGO = 'config.json'
const ULTIMO = 'ultimo.txt'
const utf8 = { encoding: 'utf8' }

function ajustar(s, n) {
  while (s.length < n) s += ' '
  return s
}

// Tamanho fixo: nunca sobra pedaco de uma gravacao anterior mais longa
function escrever(path, s, n) {
  try {
    writeFileSync({ path, data: ajustar(s, n), options: utf8 })
    return true
  } catch (e) {
    return false
  }
}

function lerJson(path) {
  for (let i = 0; i < 3; i++) {
    try {
      const t = readFileSync({ path, options: utf8 })
      if (t) {
        const g = JSON.parse(String(t).replace(/[\0\s]+$/, ''))
        if (g && typeof g.som === 'number' && g.som >= 0 && g.som < SONS.length) return g
      }
    } catch (e) {}
  }
  return null
}

// Devolve tambem "seq", o numero da gravacao. A copia mais nova vale
export function ler() {
  const a = lerJson(COPIAS[0])
  const b = lerJson(COPIAS[1])
  let g = a && b ? ((a.seq || 0) >= (b.seq || 0) ? a : b) : a || b
  if (!g) g = lerJson(ANTIGO)
  const c = Object.assign({}, PADRAO)
  if (g) {
    Object.keys(PADRAO).forEach((k) => {
      if (typeof g[k] === typeof PADRAO[k]) c[k] = g[k]
    })
  }
  c.seq = (g && g.seq) || 0
  return c
}

export function gravar(c) {
  c.seq = (c.seq || 0) + 1
  const o = { seq: c.seq }
  Object.keys(PADRAO).forEach((k) => { o[k] = c[k] })
  const s = JSON.stringify(o)
  const i = c.seq % 2
  // confere a copia nova antes de atualizar a outra: sempre resta uma boa
  escrever(COPIAS[i], s, 256)
  const r = lerJson(COPIAS[i])
  if (r && r.seq === c.seq) escrever(COPIAS[1 - i], s, 256)
}

export function lerUltimo() {
  try {
    return String(readFileSync({ path: ULTIMO, options: utf8 }) || '').replace(/[\0\s]+$/, '')
  } catch (e) {
    return ''
  }
}

export function gravarUltimo(s) {
  escrever(ULTIMO, s, 16)
}

// Silencio vai da hora "de" (inclusive) ate a hora "ate" (exclusive): 22 a 6 cala 22h..5h e volta a tocar as 6h
export function toca(c, h) {
  if (!c.ligado) return false
  if (!c.silencio || c.de === c.ate) return true
  const calado = c.de < c.ate ? h >= c.de && h < c.ate : h >= c.de || h < c.ate
  return !calado
}

export const hh = (h) => (h < 10 ? '0' : '') + h + ':00'
