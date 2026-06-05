<template>
  <div class="app-container">
    <header class="header">
      <div class="header-content">
        <h1 class="logo">
          <span class="icon">🎵</span>
          Audio Converter
        </h1>
        <ThemeToggle @theme-changed="handleThemeChange" />
      </div>
    </header>

    <main class="main-content">
      <div class="container">
        <div class="intro mb-4">
          <h2>Converta M4A, MP4, OGG ou WAV para MP3</h2>
          <p class="text-secondary">Conversão rápida e fácil preservando a qualidade original</p>
        </div>

        <FileUploader 
          @file-uploaded="handleFileUploaded"
          :disabled="isConverting"
        />

        <ConversionProgress
          v-if="fileId"
          :file-id="fileId"
          :client-id="clientId"
          @conversion-complete="handleConversionComplete"
          @conversion-started="isConverting = true"
          @conversion-ended="isConverting = false"
        />
      </div>
    </main>

    <footer class="footer">
      <p>&copy; 2026 Audio Converter. Desenvolvido com Vue.js e Python.</p>
    </footer>
  </div>
</template>

<script>
import { ref } from 'vue'
import FileUploader from './components/FileUploader.vue'
import ConversionProgress from './components/ConversionProgress.vue'
import ThemeToggle from './components/ThemeToggle.vue'

export default {
  name: 'App',
  components: {
    FileUploader,
    ConversionProgress,
    ThemeToggle
  },
  setup() {
    const fileId = ref(null)
    const clientId = ref(`client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`)
    const isConverting = ref(false)

    const handleFileUploaded = (uploadedFileId) => {
      fileId.value = uploadedFileId
    }

    const handleConversionComplete = () => {
      // Conversion complete, user can download
      console.log('Conversion complete!')
    }

    const handleThemeChange = (theme) => {
      console.log('Theme changed to:', theme)
    }

    return {
      fileId,
      clientId,
      isConverting,
      handleFileUploaded,
      handleConversionComplete,
      handleThemeChange
    }
  }
}
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border);
  padding: 1.5rem 0;
  box-shadow: 0 2px 10px var(--shadow);
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.75rem;
  font-weight: 700;
  background: var(--accent-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.icon {
  font-size: 2rem;
  filter: drop-shadow(0 2px 4px var(--shadow));
}

.main-content {
  flex: 1;
  padding: 3rem 2rem;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.intro h2 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  text-align: center;
}

.intro p {
  text-align: center;
  font-size: 1.1rem;
}

.text-secondary {
  color: var(--text-secondary);
}

.footer {
  background: var(--bg-secondary);
  border-top: 1px solid var(--border);
  padding: 2rem;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .header-content {
    padding: 0 1rem;
  }

  .logo {
    font-size: 1.5rem;
  }

  .main-content {
    padding: 2rem 1rem;
  }

  .intro h2 {
    font-size: 1.5rem;
  }
}
</style>
