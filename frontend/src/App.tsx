import { useState, useCallback, useRef } from 'react'
import type { Message, Status } from './types'
import { processAudio, processText } from './api'
import ChatMessages from './components/ChatMessages'
import InputBar from './components/InputBar'
import StatusBar from './components/StatusBar'

let nextId = 1

export default function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [status, setStatus] = useState<Status>('idle')
  const cancelledRef = useRef(false)
  const lastAudioRef = useRef<HTMLAudioElement | null>(null)

  const addMessage = useCallback((role: 'user' | 'assistant', text: string, audioUrl?: string) => {
    const msg: Message = { id: String(nextId++), role, text, audioUrl }
    setMessages((prev) => [...prev, msg])
  }, [])

  const handleStop = useCallback(() => {
    cancelledRef.current = true
    lastAudioRef.current?.pause()
    lastAudioRef.current = null
    fetch('/api/cancel', { method: 'POST' }).catch(() => {})
    setStatus('idle')
  }, [])

  const handleAudio = useCallback(async (blob: Blob) => {
    cancelledRef.current = false
    setStatus('transcribing')
    try {
      const result = await processAudio(blob)
      if (cancelledRef.current) return
      if (!result.user_text) {
        setStatus('idle')
        return
      }

      addMessage('user', result.user_text)
      if (result.cancelled) {
        setStatus('idle')
        return
      }

      setStatus('speaking')
      addMessage('assistant', result.response_text, result.audio_url)
    } catch (err) {
      if (cancelledRef.current) return
      console.error(err)
      setStatus('idle')
    }
  }, [addMessage])

  const handleText = useCallback(async (text: string) => {
    cancelledRef.current = false
    addMessage('user', text)
    setStatus('thinking')
    try {
      const result = await processText(text)
      if (cancelledRef.current) return
      if (result.cancelled) {
        setStatus('idle')
        return
      }

      setStatus('speaking')
      addMessage('assistant', result.response_text, result.audio_url)
    } catch (err) {
      if (cancelledRef.current) return
      console.error(err)
      setStatus('idle')
    }
  }, [addMessage])

  const handleAudioElement = useCallback((el: HTMLAudioElement | null) => {
    lastAudioRef.current = el
    if (el) {
      el.onended = () => {
        if (cancelledRef.current) return
        setStatus('idle')
      }
    }
  }, [])

  const handlePlayEnd = useCallback(() => {
    setStatus('idle')
  }, [])

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      height: '100vh',
      maxWidth: '720px',
      margin: '0 auto',
      background: '#14141a',
      color: '#e8e8e8',
    }}>
      <header style={{
        padding: '16px',
        borderBottom: '1px solid #2a2a32',
        textAlign: 'center',
      }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 600 }}>
          🎙 Voice AI
        </h1>
      </header>

      <ChatMessages
        messages={messages}
        onAudioElement={handleAudioElement}
        onPlayEnd={handlePlayEnd}
      />

      <StatusBar status={status} />
      <InputBar
        status={status}
        onAudio={handleAudio}
        onText={handleText}
        onCancel={handleStop}
      />
    </div>
  )
}
