// Priority-aware wrapper around the browser SpeechSynthesis API.
const RANK = { critical: 0, high: 1, medium: 2, low: 3 }
let current = 9

export const speechAvailable = () => typeof window !== 'undefined' && 'speechSynthesis' in window

export function speak(text, settings, severity = 'medium') {
  if (!speechAvailable() || !settings.voice_enabled || !text) return false
  const synth = window.speechSynthesis
  const rank = RANK[severity] ?? 2
  if (synth.speaking || synth.pending) {
    if (rank === 0 || rank < current) synth.cancel() // urgent messages interrupt
    else if (synth.pending) return false // never build up a stale backlog
  }
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'en-IN'
  utterance.volume = settings.voice_volume
  utterance.rate = settings.speech_rate
  const voice = synth.getVoices().find((v) => v.name === settings.voice_name)
  if (voice) utterance.voice = voice
  current = rank
  utterance.onend = utterance.onerror = () => { current = 9 }
  synth.speak(utterance)
  return true
}

export function announce(alerts, settings) {
  const spoken = alerts.filter((a) => a.announce).slice(0, 2)
  if (!spoken.length) return null
  const text = spoken.map((a) => a.message).join(' ')
  speak(text, settings, spoken[0].severity)
  return text
}

export const stopSpeaking = () => speechAvailable() && window.speechSynthesis.cancel()
