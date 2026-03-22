import { ref } from 'vue'

const toasts = ref([])
let toastId = 0

export function useToast() {
  function showToast({ message, type = 'info', duration = 3000 }) {
    const id = ++toastId
    toasts.value.push({ id, message, type })
    
    if (duration > 0) {
      setTimeout(() => {
        removeToast(id)
      }, duration)
    }
    
    return id
  }

  function removeToast(id) {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
      toasts.value.splice(index, 1)
    }
  }

  function success(message, duration) {
    return showToast({ message, type: 'success', duration })
  }

  function error(message, duration) {
    return showToast({ message, type: 'error', duration })
  }

  function warning(message, duration) {
    return showToast({ message, type: 'warning', duration })
  }

  function info(message, duration) {
    return showToast({ message, type: 'info', duration })
  }

  return {
    toasts,
    showToast,
    removeToast,
    success,
    error,
    warning,
    info
  }
}
