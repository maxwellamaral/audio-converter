/**
 * WebSocket service for real-time conversion progress updates
 */

/**
 * Connect to WebSocket for progress updates
 * @param {string} clientId - Unique client identifier
 * @param {Function} onMessage - Callback for incoming messages
 * @returns {WebSocket} WebSocket instance
 */
export const connectWebSocket = (clientId, onMessage) => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.hostname
  const port = import.meta.env.DEV ? '8000' : window.location.port
  const wsUrl = `${protocol}//${host}:${port}/ws/${clientId}`

  console.log('Connecting to WebSocket:', wsUrl)

  const ws = new WebSocket(wsUrl)

  ws.addEventListener('open', () => {
    console.log('WebSocket connected')
  })

  ws.addEventListener('message', (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error)
    }
  })

  ws.addEventListener('error', (error) => {
    console.error('WebSocket error:', error)
  })

  ws.addEventListener('close', () => {
    console.log('WebSocket disconnected')
  })

  return ws
}

/**
 * Disconnect WebSocket
 * @param {WebSocket} ws - WebSocket instance to close
 */
export const disconnectWebSocket = (ws) => {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.close()
  }
}

/**
 * Send message via WebSocket
 * @param {WebSocket} ws - WebSocket instance
 * @param {Object} message - Message to send
 */
export const sendMessage = (ws, message) => {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(message))
  } else {
    console.error('WebSocket is not connected')
  }
}
