import { useRef, useEffect } from 'react'
import type { Message } from '../types'

interface Props {
  message: Message
  onAudioElement?: (el: HTMLAudioElement | null) => void
  onPlayEnd?: () => void
}

export default function ChatMessage({ message, onAudioElement, onPlayEnd }: Props) {
  const audioRef = useRef<HTMLAudioElement>(null)

  useEffect(() => {
    if (message.role === 'assistant' && message.audioUrl) {
      const el = audioRef.current
      if (el) {
        el.src = message.audioUrl
        el.play()
        onAudioElement?.(el)
      }
    }
    return () => {
      if (message.audioUrl) onAudioElement?.(null)
    }
  }, [message.audioUrl, message.role, onAudioElement])

  const isUser = message.role === 'user'

  return (
    <div style={{
      display: 'flex',
      justifyContent: isUser ? 'flex-end' : 'flex-start',
      marginBottom: '12px',
    }}>
      <div style={{
        maxWidth: '75%',
        padding: '10px 16px',
        borderRadius: isUser ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
        background: isUser ? '#2b7a4b' : '#2a2a32',
        color: '#e8e8e8',
        fontSize: '14px',
        lineHeight: '1.5',
        wordBreak: 'break-word',
      }}>
        {message.text}
        {message.audioUrl && (
          <audio
            ref={audioRef}
            onEnded={onPlayEnd}
          />
        )}
      </div>
    </div>
  )
}
