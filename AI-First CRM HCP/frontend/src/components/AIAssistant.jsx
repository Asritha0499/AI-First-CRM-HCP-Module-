import { useDispatch, useSelector } from 'react-redux'
import {
  sendChatMessage,
  setChatInput,
  addUserMessage,
} from '../store/store'
import './AIAssistant.css'

export default function AIAssistant() {
  const dispatch = useDispatch()
  const { messages, chatInput, loading, form } = useSelector((s) => s.interaction)

  const handleSubmit = (e) => {
    e.preventDefault()
    const text = chatInput.trim()
    if (!text || loading) return

    dispatch(addUserMessage(text))
    const history = messages.map((m) => ({ role: m.role, content: m.content }))
    dispatch(sendChatMessage({ message: text, history, interactionId: form.id }))
  }

  return (
    <div className="ai-assistant">
      <header className="ai-header">
        <span className="ai-icon">🤖</span>
        <div>
          <h2>AI Assistant</h2>
          <p>Log interaction details here via chat</p>
        </div>
      </header>

      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`chat-bubble ${msg.role} ${
              msg.content.includes('logged successfully') ? 'success' : ''
            }`}
          >
            {msg.content.includes('logged successfully') && <span className="check">✅ </span>}
            {msg.content.replace(/\*\*/g, '')}
          </div>
        ))}
        {loading && <div className="chat-bubble assistant loading">Thinking...</div>}
      </div>

      <form className="chat-input-area" onSubmit={handleSubmit}>
        <textarea
          placeholder="Describe interaction..."
          value={chatInput}
          onChange={(e) => dispatch(setChatInput(e.target.value))}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              handleSubmit(e)
            }
          }}
          rows={2}
        />
        <button type="submit" className="log-btn" disabled={loading || !chatInput.trim()}>
          <span className="log-icon">A</span>
          Log
        </button>
      </form>
    </div>
  )
}
