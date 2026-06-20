import { useEffect, useRef } from 'react'
import type { Message } from '../types'
import ChatMessage from './ChatMessage'

interface Props {
  messages: Message[]
  onAudioElement?: (el: HTMLAudioElement | null) => void
  onPlayEnd?: () => void
}

export default function ChatMessages({ messages, onAudioElement, onPlayEnd }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (messages.length === 0) {
    return (
      <div style={{
        flex: 1,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#555',
        fontSize: '14px',
      }}>
        Press the mic button and speak
      </div>
    )
  }

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '16px' }}>
      {messages.map((m) => (
        <ChatMessage
          key={m.id}
          message={m}
          onAudioElement={onAudioElement}
          onPlayEnd={onPlayEnd}
        />
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
