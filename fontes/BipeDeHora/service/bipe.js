import { acordou } from '../utils/agenda'

// Acordado so pelo alarme. Nao interrompe o som ao encerrar: quem termina e o proprio player.
AppService({
  onInit(p) { acordou(p) },
  onEvent(p) { acordou(p) },
  onDestroy() {}
})
