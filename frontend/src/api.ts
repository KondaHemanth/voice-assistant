import type { ProcessAudioResponse, ProcessTextResponse } from './types'

export async function processAudio(blob: Blob): Promise<ProcessAudioResponse> {
  const formData = new FormData()
  formData.append('file', blob, 'recording.wav')
  const res = await fetch('/api/process-audio', {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.error || 'Audio processing failed')
  }
  return res.json()
}

export async function processText(text: string): Promise<ProcessTextResponse> {
  const formData = new FormData()
  formData.append('text', text)
  const res = await fetch('/api/process-text', {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.error || 'Text processing failed')
  }
  return res.json()
}
