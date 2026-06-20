import { useState } from 'react'
import { startRecording, stopRecording } from '../audio'
import type { Status } from '../types'

interface Props {
  status: Status
  onAudio: (blob: Blob) => void
  onText: (text: string) => void
  onCancel: () => void
}

export default function InputBar({ status, onAudio, onText, onCancel }: Props) {
  const [text, setText] = useState('')
  const [recording, setRecording] = useState(false)

  const handleSubmit = () => {
    if (text.trim()) {
      onText(text.trim())
      setText('')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleStart = async () => {
    try {
      await startRecording()
      setRecording(true)
    } catch (err) {
      console.error('Mic error:', err)
    }
  }

  const handleStopRecording = () => {
    if (!recording) return
    setRecording(false)
    try {
      const blob = stopRecording()
      onAudio(blob)
    } catch (err) {
      console.error('Recording error:', err)
    }
  }

  const canCancel = status === 'transcribing' || status === 'thinking' || status === 'speaking'
  const isBusy = status === 'transcribing' || status === 'thinking'

  if (canCancel) {
    return (
      <div style={{
        borderTop: '1px solid #2a2a32',
        padding: '12px 16px',
        display: 'flex',
        justifyContent: 'center',
      }}>
        <button
          onClick={onCancel}
          style={{
            padding: '10px 32px',
            borderRadius: '24px',
            border: '1px solid #d32f2f',
            background: 'transparent',
            color: '#d32f2f',
            fontSize: '14px',
            cursor: 'pointer',
          }}
        >
          ⬛ Stop
        </button>
      </div>
    )
  }

  return (
    <div style={{
      borderTop: '1px solid #2a2a32',
      padding: '12px 16px',
    }}>
      <div style={{
        display: 'flex',
        gap: '8px',
        alignItems: 'center',
      }}>
        <button
          onMouseDown={handleStart}
          onMouseUp={handleStopRecording}
          onMouseLeave={recording ? handleStopRecording : undefined}
          onTouchStart={handleStart}
          onTouchEnd={handleStopRecording}
          disabled={isBusy}
          style={{
            width: '44px',
            height: '44px',
            borderRadius: '50%',
            border: 'none',
            background: recording ? '#d32f2f' : '#2b7a4b',
            color: 'white',
            fontSize: '20px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transition: 'background 0.2s',
            flexShrink: 0,
          }}
          title={recording ? 'Release to stop' : 'Hold to record'}
        >
          {recording ? '⬤' : '🎤'}
        </button>

        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type a message..."
          style={{
            flex: 1,
            padding: '10px 14px',
            borderRadius: '20px',
            border: '1px solid #333',
            background: '#1e1e24',
            color: '#e8e8e8',
            fontSize: '14px',
            outline: 'none',
          }}
        />

        <button
          onClick={handleSubmit}
          disabled={!text.trim()}
          style={{
            width: '44px',
            height: '44px',
            borderRadius: '50%',
            border: 'none',
            background: text.trim() ? '#2b7a4b' : '#444',
            color: 'white',
            fontSize: '18px',
            cursor: text.trim() ? 'pointer' : 'not-allowed',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          ➤
        </button>
      </div>
    </div>
  )
}
