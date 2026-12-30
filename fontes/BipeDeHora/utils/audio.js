import { create, id } from '@zos/media'
import { Vibrator } from '@zos/sensor'
import { SONS } from './config'

let player = null
let volumeAntes = null
let volume = 60
let motor = null

function restaurar() {
  if (player && volumeAntes !== null) {
    try { player.setVolume(volumeAntes) } catch (e) {}
  }
  volumeAntes = null
}

function criar() {
  if (player) return player
  player = create(id.PLAYER)
  player.addEventListener(player.event.PREPARE, (ok) => {
    if (!ok) return
    try {
      if (volumeAntes === null) {
        const v = player.getVolume()
        if (typeof v === 'number') volumeAntes = v
      }
      player.setVolume(volume)
    } catch (e) {}
    player.start()
  })
  player.addEventListener(player.event.COMPLETE, () => {
    try { player.stop() } catch (e) {}
    restaurar()
  })
  return player
}

export function tocar(som, vol) {
  volume = vol
  try {
    const p = criar()
    try { p.stop() } catch (e) {}
    p.setSource(p.source.FILE, { file: 'raw/' + SONS[som].id + '.mp3' })
    p.prepare()
    return true
  } catch (e) {
    console.log('falha ao tocar', e)
    return false
  }
}

export function vibrar() {
  try {
    if (!motor) motor = new Vibrator()
    const t = motor.getType()
    motor.start([{ type: t.STRONG_SHORT }, { type: t.PAUSE, duration: 130 }, { type: t.STRONG_SHORT }])
  } catch (e) {}
}

export function soltar() {
  if (!player) return
  try { player.stop() } catch (e) {}
  restaurar()
  try { player.release() } catch (e) {}
  player = null
}
