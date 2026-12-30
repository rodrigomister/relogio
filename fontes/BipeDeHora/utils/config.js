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
  naoPerturbe: true,
  ultimo: ''
}
const ARQUIVO = 'config.json'

export function ler() {
  const c = Object.assign({}, PADRAO)
  try {
    const t = readFileSync({ path: ARQUIVO, options: { encoding: 'utf8' } })
    if (t) {
      const g = JSON.parse(String(t).replace(/\0+$/, ''))
      Object.keys(PADRAO).forEach((k) => {
        if (typeof g[k] === typeof PADRAO[k]) c[k] = g[k]
      })
    }
  } catch (e) {}
  if (c.som < 0 || c.som >= SONS.length) c.som = 0
  return c
}

export function gravar(c) {
  try {
    writeFileSync({ path: ARQUIVO, data: JSON.stringify(c), options: { encoding: 'utf8' } })
  } catch (e) {}
}

// Silencio vai da hora "de" (inclusive) ate a hora "ate" (exclusive): 22 a 6 cala 22h..5h e volta a tocar as 6h
export function toca(c, h) {
  if (!c.ligado) return false
  if (!c.silencio || c.de === c.ate) return true
  const calado = c.de < c.ate ? h >= c.de && h < c.ate : h >= c.de || h < c.ate
  return !calado
}

export const hh = (h) => (h < 10 ? '0' : '') + h + ':00'
