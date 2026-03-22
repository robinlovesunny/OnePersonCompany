<template>
  <Teleport to="body">
    <div class="cyber-toast-container">
      <TransitionGroup name="toast-slide">
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="cyber-toast"
          :class="[`cyber-toast--${toast.type}`]"
        >
          <component :is="getIcon(toast.type)" :size="18" class="cyber-toast__icon" />
          <span class="cyber-toast__message">{{ toast.message }}</span>
          <button class="cyber-toast__close" @click="removeToast(toast.id)">
            <X :size="16" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import { useToast } from '@/composables/useToast'
import { CheckCircle, AlertCircle, AlertTriangle, Info, X } from 'lucide-vue-next'

const { toasts, removeToast } = useToast()

function getIcon(type) {
  const icons = {
    success: CheckCircle,
    error: AlertCircle,
    warning: AlertTriangle,
    info: Info
  }
  return icons[type] || Info
}
</script>

<style scoped>
.cyber-toast-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-width: 400px;
}

.cyber-toast {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--bg-dark-secondary);
  border-radius: var(--radius-sm);
  border: 1px solid;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.cyber-toast--success {
  border-color: var(--status-success);
  box-shadow: 0 0 15px rgba(10, 255, 10, 0.2);
}

.cyber-toast--success .cyber-toast__icon {
  color: var(--status-success);
}

.cyber-toast--error {
  border-color: var(--status-error);
  box-shadow: 0 0 15px rgba(255, 0, 60, 0.2);
}

.cyber-toast--error .cyber-toast__icon {
  color: var(--status-error);
}

.cyber-toast--warning {
  border-color: var(--status-warning);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
}

.cyber-toast--warning .cyber-toast__icon {
  color: var(--status-warning);
}

.cyber-toast--info {
  border-color: var(--status-info);
  box-shadow: 0 0 15px rgba(0, 240, 255, 0.2);
}

.cyber-toast--info .cyber-toast__icon {
  color: var(--status-info);
}

.cyber-toast__icon {
  flex-shrink: 0;
}

.cyber-toast__message {
  flex: 1;
  font-size: 14px;
  color: var(--text-primary);
}

.cyber-toast__close {
  flex-shrink: 0;
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 2px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color var(--transition-fast);
}

.cyber-toast__close:hover {
  color: var(--text-primary);
}

/* Toast Slide Animation */
.toast-slide-enter-active {
  transition: all var(--transition-normal);
}

.toast-slide-leave-active {
  transition: all var(--transition-fast);
}

.toast-slide-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.toast-slide-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

.toast-slide-move {
  transition: transform var(--transition-normal);
}
</style>
