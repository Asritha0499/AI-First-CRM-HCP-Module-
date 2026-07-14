import { configureStore, createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { api } from '../services/api'

const today = new Date()
const defaultDate = today.toISOString().split('T')[0]
const defaultTime = `${String(today.getHours()).padStart(2, '0')}:${String(today.getMinutes()).padStart(2, '0')}`

const initialForm = {
  id: null,
  hcp_id: null,
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_date: defaultDate,
  interaction_time: defaultTime,
  attendees: '',
  topics_discussed: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: 'Neutral',
  outcomes: '',
  follow_up_actions: '',
}

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChat',
  async ({ message, history, interactionId }, { rejectWithValue }) => {
    try {
      return await api.chat(message, history, interactionId)
    } catch (err) {
      return rejectWithValue(err.message)
    }
  },
)

export const saveInteraction = createAsyncThunk(
  'interaction/save',
  async (form, { rejectWithValue }) => {
    try {
      if (!form.hcp_name?.trim()) {
        throw new Error('Please enter an HCP name before saving.')
      }

      let hcpId = form.hcp_id
      if (!hcpId) {
        const hcps = await api.getHcps(form.hcp_name.trim())
        const match = hcps.find((h) => h.name.toLowerCase() === form.hcp_name.trim().toLowerCase())
        if (match) {
          hcpId = match.id
        } else {
          const created = await api.createHcp({ name: form.hcp_name.trim() })
          hcpId = created.id
        }
      }

      const payload = {
        hcp_id: hcpId,
        interaction_type: form.interaction_type,
        interaction_date: form.interaction_date,
        interaction_time: form.interaction_time ? `${form.interaction_time}:00` : null,
        attendees: form.attendees || null,
        topics_discussed: form.topics_discussed || null,
        materials_shared: form.materials_shared || null,
        samples_distributed: form.samples_distributed || null,
        sentiment: form.sentiment,
        outcomes: form.outcomes || null,
        follow_up_actions: form.follow_up_actions || null,
      }
      if (form.id) {
        return await api.updateInteraction(form.id, payload)
      }
      return await api.createInteraction(payload)
    } catch (err) {
      return rejectWithValue(err.message)
    }
  },
)

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    form: initialForm,
    messages: [
      {
        role: 'assistant',
        content:
          "Log interaction details here (e.g., 'Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure') or ask for help.",
      },
    ],
    chatInput: '',
    loading: false,
    saving: false,
    saveMessage: null,
    error: null,
    hcps: [],
  },
  reducers: {
    updateField: (state, action) => {
      state.form = { ...state.form, ...action.payload }
    },
    setChatInput: (state, action) => {
      state.chatInput = action.payload
    },
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload })
    },
    resetForm: (state) => {
      state.form = { ...initialForm }
    },
    setHcps: (state, action) => {
      state.hcps = action.payload
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false
        state.messages.push({ role: 'assistant', content: action.payload.reply })
        state.chatInput = ''

        if (action.payload.interaction) {
          const i = action.payload.interaction
          state.form = {
            id: i.id,
            hcp_id: i.hcp_id,
            hcp_name: i.hcp_name || '',
            interaction_type: i.interaction_type || 'Meeting',
            interaction_date: i.interaction_date || defaultDate,
            interaction_time: i.interaction_time
              ? i.interaction_time.slice(0, 5)
              : defaultTime,
            attendees: i.attendees || '',
            topics_discussed: i.topics_discussed || '',
            materials_shared: i.materials_shared || '',
            samples_distributed: i.samples_distributed || '',
            sentiment: i.sentiment || 'Neutral',
            outcomes: i.outcomes || '',
            follow_up_actions: i.follow_up_actions || '',
          }
        }
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
        state.messages.push({
          role: 'assistant',
          content: `Sorry, something went wrong: ${action.payload}`,
        })
      })
      .addCase(saveInteraction.pending, (state) => {
        state.saving = true
        state.saveMessage = null
      })
      .addCase(saveInteraction.fulfilled, (state, action) => {
        state.saving = false
        const wasUpdate = Boolean(action.meta.arg.id)
        state.form.id = action.payload.id
        state.form.hcp_id = action.payload.hcp_id
        state.saveMessage = wasUpdate
          ? 'Interaction updated successfully!'
          : 'Interaction saved successfully!'
      })
      .addCase(saveInteraction.rejected, (state, action) => {
        state.saving = false
        state.saveMessage = action.payload
      })
  },
})

export const { updateField, setChatInput, addUserMessage, resetForm, setHcps } = interactionSlice.actions

export const store = configureStore({
  reducer: {
    interaction: interactionSlice.reducer,
  },
})
