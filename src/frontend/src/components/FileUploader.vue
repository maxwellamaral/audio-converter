<template>
  <div class="file-uploader card fade-in">
    <div class="upload-area" 
         :class="{ 'drag-over': isDragOver, 'has-file': selectedFile }"
         @drop.prevent="handleDrop"
         @dragover.prevent="isDragOver = true"
         @dragleave.prevent="isDragOver = false"
         @click="triggerFileInput">
      
      <input 
        ref="fileInput"
        type="file" 
        accept=".m4a,.mp4,.ogg,.wav,audio/m4a,video/mp4,audio/ogg,audio/wav,audio/x-wav"
        @change="handleFileSelect"
        style="display: none"
      />

      <div v-if="!selectedFile" class="upload-prompt">
        <div class="upload-icon">📁</div>
        <h3>Arraste um arquivo M4A, MP4, OGG ou WAV aqui</h3>
        <p>ou clique para selecionar</p>
        <p class="file-info">Arquivos aceitos: .m4a, .mp4, .ogg e .wav</p>
      </div>

      <div v-else class="file-selected">
        <div class="file-icon">{{ isVideoFile ? '🎬' : '🎵' }}</div>
        <div class="file-details">
          <h4>{{ selectedFile.name }}</h4>
          <p>{{ formatFileSize(selectedFile.size) }}</p>
        </div>
        <button @click.stop="clearFile" class="btn-clear" title="Remover arquivo">
          ✕
        </button>
      </div>
    </div>

    <button 
      v-if="selectedFile && !uploaded"
      @click="uploadFile" 
      class="btn btn-primary mt-3"
      :disabled="uploading"
      style="width: 100%"
    >
      <span v-if="uploading" class="spinner">⏳</span>
      <span v-else>📤</span>
      {{ uploading ? 'Enviando...' : 'Enviar Arquivo' }}
    </button>

    <div v-if="error" class="error-message mt-2">
      ⚠️ {{ error }}
    </div>

    <div v-if="uploaded" class="success-message mt-2">
      ✅ Arquivo enviado com sucesso! Pronto para conversão.
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { uploadFile as apiUploadFile } from '../services/api'

export default {
  name: 'FileUploader',
  props: {
    disabled: {
      type: Boolean,
      default: false
    }
  },
  emits: ['file-uploaded'],
  setup(props, { emit }) {
    const fileInput = ref(null)
    const selectedFile = ref(null)
    const isDragOver = ref(false)
    const uploading = ref(false)
    const uploaded = ref(false)
    const error = ref(null)
    const isVideoFile = ref(false)

    const triggerFileInput = () => {
      if (!props.disabled) {
        fileInput.value.click()
      }
    }

    const handleFileSelect = (event) => {
      const file = event.target.files[0]
      if (file) {
        validateAndSetFile(file)
      }
    }

    const handleDrop = (event) => {
      isDragOver.value = false
      if (props.disabled) return

      const file = event.dataTransfer.files[0]
      if (file) {
        validateAndSetFile(file)
      }
    }

    const validateAndSetFile = (file) => {
      error.value = null
      const nameLower = file.name.toLowerCase()

      if (!nameLower.endsWith('.m4a') && !nameLower.endsWith('.mp4') && !nameLower.endsWith('.ogg') && !nameLower.endsWith('.wav')) {
        error.value = 'Apenas arquivos M4A, MP4, OGG e WAV são aceitos'
        return
      }

      isVideoFile.value = nameLower.endsWith('.mp4')
      selectedFile.value = file
      uploaded.value = false
    }

    const clearFile = () => {
      selectedFile.value = null
      isVideoFile.value = false
      uploaded.value = false
      error.value = null
      if (fileInput.value) {
        fileInput.value.value = ''
      }
    }

    const uploadFile = async () => {
      if (!selectedFile.value || uploading.value) return

      uploading.value = true
      error.value = null

      try {
        const response = await apiUploadFile(selectedFile.value)
        uploaded.value = true
        emit('file-uploaded', response.file_id)
      } catch (err) {
        error.value = err.message || 'Erro ao enviar arquivo'
        console.error('Upload error:', err)
      } finally {
        uploading.value = false
      }
    }

    const formatFileSize = (bytes) => {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
    }

    return {
      fileInput,
      selectedFile,
      isDragOver,
      uploading,
      uploaded,
      error,
      isVideoFile,
      triggerFileInput,
      handleFileSelect,
      handleDrop,
      clearFile,
      uploadFile,
      formatFileSize
    }
  }
}
</script>

<style scoped>
.file-uploader {
  margin-bottom: 2rem;
}

.upload-area {
  border: 3px dashed var(--border);
  border-radius: 1rem;
  padding: 3rem 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: var(--bg-primary);
}

.upload-area:hover {
  border-color: var(--accent-primary);
  background: var(--bg-tertiary);
}

.upload-area.drag-over {
  border-color: var(--accent-primary);
  background: var(--bg-tertiary);
  transform: scale(1.02);
}

.upload-area.has-file {
  border-style: solid;
  border-color: var(--success);
}

.upload-prompt .upload-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.upload-prompt h3 {
  font-size: 1.5rem;
  margin-bottom: 0.5rem;
  color: var(--text-primary);
}

.upload-prompt p {
  color: var(--text-secondary);
  margin-bottom: 0.25rem;
}

.file-info {
  font-size: 0.875rem;
  color: var(--text-tertiary);
  margin-top: 1rem;
}

.file-selected {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: var(--bg-secondary);
  border-radius: 0.75rem;
}

.file-icon {
  font-size: 3rem;
}

.file-details {
  flex: 1;
  text-align: left;
}

.file-details h4 {
  font-size: 1.125rem;
  margin-bottom: 0.25rem;
  color: var(--text-primary);
  word-break: break-all;
}

.file-details p {
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.btn-clear {
  background: var(--error);
  color: white;
  border: none;
  border-radius: 50%;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 1.25rem;
  transition: all 0.3s ease;
}

.btn-clear:hover {
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.error-message {
  padding: 1rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid var(--error);
  border-radius: 0.5rem;
  color: var(--error);
  text-align: center;
}

.success-message {
  padding: 1rem;
  background: rgba(16, 185, 129, 0.1);
  border: 1px solid var(--success);
  border-radius: 0.5rem;
  color: var(--success);
  text-align: center;
}

@media (max-width: 768px) {
  .upload-area {
    padding: 2rem 1rem;
  }

  .upload-prompt .upload-icon {
    font-size: 3rem;
  }

  .upload-prompt h3 {
    font-size: 1.25rem;
  }
}
</style>
