<template>
  <div v-if="fileId" class="conversion-progress card fade-in">
    <h3 class="mb-3">Progresso da Conversão</h3>

    <!-- Metadata Display -->
    <div v-if="metadata" class="metadata mb-3">
      <div class="metadata-item">
        <span class="label">Canais:</span>
        <span class="value">{{ metadata.channels }}</span>
      </div>
      <div class="metadata-item">
        <span class="label">Frequência:</span>
        <span class="value">{{ metadata.sample_rate }} Hz</span>
      </div>
      <div class="metadata-item">
        <span class="label">Duração:</span>
        <span class="value">{{ formatDuration(metadata.duration) }}</span>
      </div>
    </div>

    <!-- Progress Bar -->
    <div class="progress-section mb-3">
      <div class="progress-header mb-2">
        <span class="progress-text">{{ currentMessage }}</span>
        <span class="progress-percentage">{{ progress.toFixed(1) }}%</span>
      </div>
      <div class="progress-container">
        <div class="progress-bar" :style="{ width: progress + '%' }"></div>
      </div>
    </div>

    <!-- Time Information -->
    <div v-if="elapsedTime > 0" class="time-info mb-3">
      <div class="time-item">
        <span class="time-label">Tempo decorrido:</span>
        <span class="time-value">{{ formatTime(elapsedTime) }}</span>
      </div>
      <div v-if="estimatedRemaining !== null" class="time-item">
        <span class="time-label">Tempo restante:</span>
        <span class="time-value">{{ formatTime(estimatedRemaining) }}</span>
      </div>
    </div>

    <!-- Logs -->
    <div class="logs-section mb-3">
      <h4 class="logs-title mb-2">Logs de Execução</h4>
      <div class="logs-container" ref="logsContainer">
        <div v-for="(log, index) in logs" :key="index" class="log-entry">
          <span class="log-time">[{{ log.time }}]</span>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </div>
    </div>

    <!-- Action Buttons -->
    <div class="actions">
      <button 
        v-if="status === 'pending'"
        @click="startConversion" 
        class="btn btn-primary"
        :disabled="converting"
        style="width: 100%"
      >
        <span v-if="converting" class="spinner">⏳</span>
        <span v-else>🔄</span>
        {{ converting ? 'Convertendo...' : 'Iniciar Conversão' }}
      </button>

      <button 
        v-if="status === 'completed'"
        @click="downloadFile" 
        class="btn btn-primary"
        style="width: 100%"
      >
        <span>⬇️</span>
        Baixar MP3
      </button>

      <div v-if="status === 'failed'" class="error-message">
        ❌ {{ currentMessage }}
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { downloadFile as apiDownloadFile } from '../services/api'
import { connectWebSocket, disconnectWebSocket } from '../services/websocket'

export default {
  name: 'ConversionProgress',
  props: {
    fileId: {
      type: String,
      required: true
    },
    clientId: {
      type: String,
      required: true
    }
  },
  emits: ['conversion-complete', 'conversion-started', 'conversion-ended'],
  setup(props, { emit }) {
    const status = ref('pending')
    const progress = ref(0)
    const currentMessage = ref('Pronto para converter')
    const elapsedTime = ref(0)
    const estimatedRemaining = ref(null)
    const metadata = ref(null)
    const logs = ref([])
    const converting = ref(false)
    const logsContainer = ref(null)
    let ws = null

    const addLog = (message) => {
      const now = new Date()
      const time = now.toLocaleTimeString('pt-BR')
      logs.value.push({ time, message })
      
      // Auto-scroll to bottom
      nextTick(() => {
        if (logsContainer.value) {
          logsContainer.value.scrollTop = logsContainer.value.scrollHeight
        }
      })
    }

    const handleWebSocketMessage = (data) => {
      console.log('WebSocket message:', data)
      
      status.value = data.status
      progress.value = data.progress || 0
      currentMessage.value = data.message || ''
      elapsedTime.value = data.elapsed_time || 0
      estimatedRemaining.value = data.estimated_remaining

      if (data.metadata) {
        metadata.value = data.metadata
      }

      addLog(data.message)

      if (data.status === 'completed') {
        converting.value = false
        emit('conversion-complete')
        emit('conversion-ended')
      } else if (data.status === 'failed') {
        converting.value = false
        emit('conversion-ended')
      }
    }

    const startConversion = async () => {
      if (converting.value) return

      converting.value = true
      status.value = 'processing'
      progress.value = 0
      logs.value = []
      
      emit('conversion-started')
      addLog('Iniciando conversão...')

      // Connect WebSocket
      ws = connectWebSocket(props.clientId, handleWebSocketMessage)

      // Wait for connection to open
      ws.addEventListener('open', () => {
        // Send conversion request via WebSocket
        ws.send(JSON.stringify({
          action: 'convert',
          file_id: props.fileId
        }))
      })
    }

    const downloadFile = async () => {
      try {
        addLog('Iniciando download...')
        await apiDownloadFile(props.fileId)
        addLog('Download concluído!')
      } catch (error) {
        addLog(`Erro no download: ${error.message}`)
        console.error('Download error:', error)
      }
    }

    const formatTime = (seconds) => {
      if (seconds === null || seconds === undefined) return '--:--'
      const mins = Math.floor(seconds / 60)
      const secs = Math.floor(seconds % 60)
      return `${mins}:${secs.toString().padStart(2, '0')}`
    }

    const formatDuration = (seconds) => {
      if (!seconds) return '--:--'
      const mins = Math.floor(seconds / 60)
      const secs = Math.floor(seconds % 60)
      return `${mins}:${secs.toString().padStart(2, '0')}`
    }

    onMounted(() => {
      addLog('Arquivo carregado. Pronto para conversão.')
    })

    onUnmounted(() => {
      if (ws) {
        disconnectWebSocket(ws)
      }
    })

    return {
      status,
      progress,
      currentMessage,
      elapsedTime,
      estimatedRemaining,
      metadata,
      logs,
      converting,
      logsContainer,
      startConversion,
      downloadFile,
      formatTime,
      formatDuration
    }
  }
}
</script>

<style scoped>
.conversion-progress h3 {
  font-size: 1.5rem;
  color: var(--text-primary);
}

.metadata {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  padding: 1rem;
  background: var(--bg-tertiary);
  border-radius: 0.75rem;
}

.metadata-item {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.metadata-item .label {
  font-size: 0.875rem;
  color: var(--text-secondary);
  font-weight: 500;
}

.metadata-item .value {
  font-size: 1.125rem;
  color: var(--text-primary);
  font-weight: 600;
}

.progress-section {
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-text {
  font-weight: 500;
  color: var(--text-primary);
}

.progress-percentage {
  font-weight: 700;
  font-size: 1.25rem;
  color: var(--accent-primary);
}

.time-info {
  display: flex;
  justify-content: space-around;
  padding: 1rem;
  background: var(--bg-tertiary);
  border-radius: 0.75rem;
}

.time-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}

.time-label {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.time-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--accent-primary);
  font-family: 'Courier New', monospace;
}

.logs-section {
}

.logs-title {
  font-size: 1rem;
  color: var(--text-primary);
  font-weight: 600;
}

.log-entry {
  display: flex;
  gap: 0.5rem;
  padding: 0.5rem 0;
}

.log-time {
  color: var(--text-tertiary);
  font-size: 0.8rem;
  white-space: nowrap;
}

.log-message {
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.actions {
  margin-top: 1rem;
}

@media (max-width: 768px) {
  .metadata {
    grid-template-columns: 1fr;
  }

  .time-info {
    flex-direction: column;
    gap: 1rem;
  }
}
</style>
