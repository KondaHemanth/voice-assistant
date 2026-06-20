export interface Message {
  id: string
  role: 'user' | 'assistant'
  text: string
  audioUrl?: string
}

export type Status =
  | 'idle'
  | 'recording'
  | 'transcribing'
  | 'thinking'
  | 'speaking'

export interface ProcessAudioResponse {
  user_text: string
  response_text: string
  audio_url: string
  cancelled?: boolean
}

export interface ProcessTextResponse {
  response_text: string
  audio_url: string
  cancelled?: boolean
}
