<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="visible" class="cyber-modal-overlay" @click.self="handleClose">
        <div 
          class="cyber-modal"
          :style="{ width: width }"
        >
          <div class="cyber-modal__header">
            <h3 class="cyber-modal__title">{{ title }}</h3>
            <button class="cyber-modal__close" @click="handleClose">
              <X :size="20" />
            </button>
          </div>
          <div class="cyber-modal__body">
            <slot />
          </div>
          <div v-if="$slots.footer" class="cyber-modal__footer">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { watch } from 'vue'
import { X } from 'lucide-vue-next'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: ''
  },
  width: {
    type: String,
    default: '500px'
  }
})

const emit = defineEmits(['close'])

function handleClose() {
  emit('close')
}

// Prevent body scroll when modal is open
watch(() => props.visible, (val) => {
  if (val) {
    document.body.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = ''
  }
})
</script>

<style scoped>
.cyber-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.cyber-modal {
  background: var(--bg-dark-secondary);
  border: 1px solid var(--primary-neon-blue);
  border-radius: var(--radius-md);
  box-shadow: 0 0 30px rgba(0, 240, 255, 0.2);
  max-width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.cyber-modal__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.cyber-modal__title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.cyber-modal__close {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: color var(--transition-fast), background var(--transition-fast);
}

.cyber-modal__close:hover {
  color: var(--primary-neon-blue);
  background: rgba(0, 240, 255, 0.1);
}

.cyber-modal__body {
  padding: 20px;
  overflow-y: auto;
  flex: 1;
}

.cyber-modal__footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* Modal Transitions */
.modal-enter-active,
.modal-leave-active {
  transition: opacity var(--transition-normal);
}

.modal-enter-active .cyber-modal,
.modal-leave-active .cyber-modal {
  transition: transform var(--transition-normal), opacity var(--transition-normal);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .cyber-modal,
.modal-leave-to .cyber-modal {
  transform: scale(0.95);
  opacity: 0;
}
</style>
