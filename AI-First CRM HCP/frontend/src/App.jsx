import InteractionForm from './components/InteractionForm'
import AIAssistant from './components/AIAssistant'
import './App.css'

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">💊</span>
          <span>AI-First CRM</span>
          <span className="badge">HCP Module</span>
        </div>
      </header>

      <main className="main-layout">
        <div className="panel form-panel">
          <InteractionForm />
        </div>
        <div className="panel chat-panel">
          <AIAssistant />
        </div>
      </main>
    </div>
  )
}

export default App
