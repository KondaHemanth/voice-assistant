let audioContext: AudioContext | null = null
let source: MediaStreamAudioSourceNode | null = null
let processor: ScriptProcessorNode | null = null
let stream: MediaStream | null = null
let chunks: Float32Array[] = []
let sampleRate = 16000

export async function startRecording(): Promise<void> {
  chunks = []
  stream = await navigator.mediaDevices.getUserMedia({ audio: true })

  audioContext = new AudioContext({ sampleRate: 16000 })
  sampleRate = audioContext.sampleRate
  source = audioContext.createMediaStreamSource(stream)

  processor = audioContext.createScriptProcessor(4096, 1, 1)
  processor.onaudioprocess = (e) => {
    chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)))
  }

  source.connect(processor)
  processor.connect(audioContext.destination)
}

export function stopRecording(): Blob {
  if (source) source.disconnect()
  if (processor) processor.disconnect()
  if (stream) stream.getTracks().forEach((t) => t.stop())
  if (audioContext) audioContext.close()

  const totalLen = chunks.reduce((s, c) => s + c.length, 0)
  const all = new Float32Array(totalLen)
  let offset = 0
  for (const c of chunks) {
    all.set(c, offset)
    offset += c.length
  }

  const wav = encodeWAV(all, sampleRate)

  audioContext = null
  source = null
  processor = null
  stream = null
  chunks = []

  return wav
}

function encodeWAV(samples: Float32Array, rate: number): Blob {
  const bitsPerSample = 16
  const numChannels = 1
  const byteRate = rate * numChannels * (bitsPerSample / 8)
  const blockAlign = numChannels * (bitsPerSample / 8)
  const dataSize = samples.length * (bitsPerSample / 8)

  const buf = new ArrayBuffer(44 + dataSize)
  const v = new DataView(buf)

  const w = (offset: number, s: string) => {
    for (let i = 0; i < s.length; i++) v.setUint8(offset + i, s.charCodeAt(i))
  }

  w(0, 'RIFF')
  v.setUint32(4, 36 + dataSize, true)
  w(8, 'WAVE')
  w(12, 'fmt ')
  v.setUint32(16, 16, true)
  v.setUint16(20, 1, true)
  v.setUint16(22, numChannels, true)
  v.setUint32(24, rate, true)
  v.setUint32(28, byteRate, true)
  v.setUint16(32, blockAlign, true)
  v.setUint16(34, bitsPerSample, true)
  w(36, 'data')
  v.setUint32(40, dataSize, true)

  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]))
    v.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true)
  }

  return new Blob([buf], { type: 'audio/wav' })
}
