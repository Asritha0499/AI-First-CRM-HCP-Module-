import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { updateField, setHcps, saveInteraction } from '../store/store'
import { api } from '../services/api'
import './InteractionForm.css'

const SENTIMENTS = ['Positive', 'Neutral', 'Negative']

export default function InteractionForm() {
  const dispatch = useDispatch()
  const form = useSelector((s) => s.interaction.form)
  const hcps = useSelector((s) => s.interaction.hcps)
  const saving = useSelector((s) => s.interaction.saving)
  const saveMessage = useSelector((s) => s.interaction.saveMessage)

  useEffect(() => {
    api.getHcps().then((data) => dispatch(setHcps(data))).catch(console.error)
  }, [dispatch])

  const handleChange = (field, value) => {
    dispatch(updateField({ [field]: value }))
    if (field === 'hcp_name') {
      const match = hcps.find((h) => h.name.toLowerCase() === value.toLowerCase())
      if (match) dispatch(updateField({ hcp_id: match.id }))
    }
  }

  const handleSave = () => {
    dispatch(saveInteraction(form))
  }

  return (
    <div className="interaction-form">
      <h1 className="form-title">Log HCP Interaction</h1>

      <section className="form-section">
        <h2 className="section-title">Interaction Details</h2>
        <div className="form-grid">
          <div className="field">
            <label htmlFor="hcp_name">HCP Name</label>
            <input
              id="hcp_name"
              list="hcp-list"
              placeholder="Search or select HCP..."
              value={form.hcp_name}
              onChange={(e) => handleChange('hcp_name', e.target.value)}
            />
            <datalist id="hcp-list">
              {hcps.map((h) => (
                <option key={h.id} value={h.name} />
              ))}
            </datalist>
          </div>

          <div className="field">
            <label htmlFor="interaction_type">Interaction Type</label>
            <select
              id="interaction_type"
              value={form.interaction_type}
              onChange={(e) => handleChange('interaction_type', e.target.value)}
            >
              <option>Meeting</option>
              <option>Call</option>
              <option>Email</option>
              <option>Conference</option>
              <option>Virtual Visit</option>
            </select>
          </div>

          <div className="field">
            <label htmlFor="interaction_date">Date</label>
            <input
              id="interaction_date"
              type="date"
              value={form.interaction_date}
              onChange={(e) => handleChange('interaction_date', e.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="interaction_time">Time</label>
            <input
              id="interaction_time"
              type="time"
              value={form.interaction_time?.slice(0, 5) || ''}
              onChange={(e) => handleChange('interaction_time', e.target.value)}
            />
          </div>
        </div>
      </section>

      <section className="form-section">
        <h2 className="section-title">Attendees</h2>
        <input
          className="full-width"
          placeholder="Enter names or search..."
          value={form.attendees}
          onChange={(e) => handleChange('attendees', e.target.value)}
        />
      </section>

      <section className="form-section">
        <h2 className="section-title">Topics Discussed</h2>
        <textarea
          className="full-width"
          rows={4}
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={(e) => handleChange('topics_discussed', e.target.value)}
        />
        <button type="button" className="voice-link">
          🎤 Summarize from Voice Note (Requires Consent)
        </button>
      </section>

      <section className="form-section">
        <h2 className="section-title">Materials Shared / Samples Distributed</h2>
        <div className="materials-row">
          <div className="field flex-grow">
            <label>Materials Shared</label>
            <input
              placeholder="No materials added."
              value={form.materials_shared}
              onChange={(e) => handleChange('materials_shared', e.target.value)}
            />
          </div>
          <button type="button" className="search-add-btn">🔍 Search/Add</button>
        </div>
        <div className="materials-row">
          <div className="field flex-grow">
            <label>Samples Distributed</label>
            <input
              placeholder="No samples added"
              value={form.samples_distributed}
              onChange={(e) => handleChange('samples_distributed', e.target.value)}
            />
          </div>
          <button type="button" className="search-add-btn outline">+ Add Sample</button>
        </div>
      </section>

      <section className="form-section">
        <h2 className="section-title">Observed/Inferred HCP Sentiment</h2>
        <div className="sentiment-group">
          {SENTIMENTS.map((s) => (
            <label key={s} className={`sentiment-option ${form.sentiment === s ? 'selected' : ''}`}>
              <input
                type="radio"
                name="sentiment"
                value={s}
                checked={form.sentiment === s}
                onChange={() => handleChange('sentiment', s)}
              />
              <span className="sentiment-emoji">
                {s === 'Positive' ? '😊' : s === 'Negative' ? '😟' : '😐'}
              </span>
              {s}
            </label>
          ))}
        </div>
      </section>

      <section className="form-section">
        <h2 className="section-title">Outcomes</h2>
        <textarea
          className="full-width"
          rows={3}
          placeholder="Key outcomes or agreements..."
          value={form.outcomes}
          onChange={(e) => handleChange('outcomes', e.target.value)}
        />
      </section>

      <section className="form-section">
        <h2 className="section-title">Follow-up Actions</h2>
        <textarea
          className="full-width"
          rows={3}
          placeholder="Planned follow-up actions..."
          value={form.follow_up_actions}
          onChange={(e) => handleChange('follow_up_actions', e.target.value)}
        />
      </section>

      <div className="form-actions">
        {saveMessage && (
          <p className={`save-message ${saveMessage.includes('success') ? 'success' : 'error'}`}>
            {saveMessage}
          </p>
        )}
        <button
          type="button"
          className="save-btn"
          onClick={handleSave}
          disabled={saving || !form.hcp_name?.trim()}
        >
          {saving ? 'Saving...' : form.id ? 'Update Interaction' : 'Save Interaction'}
        </button>
      </div>
    </div>
  )
}
