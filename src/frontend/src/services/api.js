import axios from 'axios'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * Upload an M4A file
 * @param {File} file - The file to upload
 * @returns {Promise<Object>} Upload response with file_id
 */
export const uploadFile = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  try {
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  } catch (error) {
    console.error('Upload error:', error)
    throw new Error(error.response?.data?.detail || 'Falha ao enviar arquivo')
  }
}

/**
 * Download the converted MP3 file
 * @param {string} fileId - The file ID
 */
export const downloadFile = async (fileId) => {
  try {
    const response = await api.get(`/download/${fileId}`, {
      responseType: 'blob'
    })

    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `converted_${fileId}.mp3`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('Download error:', error)
    throw new Error(error.response?.data?.detail || 'Falha ao baixar arquivo')
  }
}

/**
 * Clean up files for a given file ID
 * @param {string} fileId - The file ID
 */
export const cleanupFiles = async (fileId) => {
  try {
    const response = await api.delete(`/cleanup/${fileId}`)
    return response.data
  } catch (error) {
    console.error('Cleanup error:', error)
    throw new Error(error.response?.data?.detail || 'Falha ao limpar arquivos')
  }
}

export default api
