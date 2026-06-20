import type { Status } from '../types'

interface Props {
  status: Status
}

const labels: Record<Status, string> = {
  idle: 'Press and hold the mic to speak',
  recording: 'Recording... release to send',
  transcribing: 'Transcribing...',
  thinking: 'Thinking...',
  speaking: 'Speaking...',
}

const colors: Record<Status, string> = {
  idle: '#666',
  recording: '#d32f2f',
  transcribing: '#f9a825',
  thinking: '#f9a825',
  speaking: '#2b7a4b',
}

export default function StatusBar({ status }: Props) {
  return (
    <div style={{
      padding: '6px 16px',
      fontSize: '12px',
      color: colors[status],
      textAlign: 'center',
    }}>
      {status === 'recording' && (
        <span style={{ display: 'inline-block', marginRight: '6px' }}>
          ⬤
        </span>
      )}
      {labels[status]}
    </div>
  )
}
