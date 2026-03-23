<template>
  <div class="theme-toggle">
    <button 
      @click="toggleTheme" 
      class="theme-btn"
      :title="isDark ? 'Modo Claro' : 'Modo Escuro'"
    >
      <span v-if="isDark" class="icon">☀️</span>
      <span v-else class="icon">🌙</span>
    </button>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'ThemeToggle',
  emits: ['theme-changed'],
  setup(props, { emit }) {
    const isDark = ref(false)

    const loadTheme = () => {
      const savedTheme = localStorage.getItem('theme')
      if (savedTheme) {
        isDark.value = savedTheme === 'dark'
      } else {
        // Check system preference
        isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches
      }
      applyTheme()
    }

    const applyTheme = () => {
      if (isDark.value) {
        document.documentElement.setAttribute('data-theme', 'dark')
      } else {
        document.documentElement.removeAttribute('data-theme')
      }
    }

    const toggleTheme = () => {
      isDark.value = !isDark.value
      const theme = isDark.value ? 'dark' : 'light'
      localStorage.setItem('theme', theme)
      applyTheme()
      emit('theme-changed', theme)
    }

    onMounted(() => {
      loadTheme()
    })

    return {
      isDark,
      toggleTheme
    }
  }
}
</script>

<style scoped>
.theme-toggle {
  display: flex;
  align-items: center;
}

.theme-btn {
  background: var(--bg-tertiary);
  border: 2px solid var(--border);
  border-radius: 50%;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 1.5rem;
}

.theme-btn:hover {
  transform: rotate(20deg) scale(1.1);
  border-color: var(--accent-primary);
  box-shadow: 0 4px 12px var(--shadow);
}

.theme-btn:active {
  transform: rotate(20deg) scale(0.95);
}

.icon {
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.3s ease;
}
</style>
