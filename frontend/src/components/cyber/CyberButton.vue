<template>
  <button
    class="cyber-button"
    :class="[
      `cyber-button--${variant}`,
      `cyber-button--${size}`,
      { 'cyber-button--loading': loading },
      { 'cyber-button--disabled': disabled }
    ]"
    :disabled="disabled || loading"
    @click="handleClick"
  >
    <span v-if="loading" class="cyber-button__spinner">
      <svg class="animate-spin" width="16" height="16" viewBox="0 0 24 24" fill="none">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-dasharray="31.4 31.4" />
      </svg>
    </span>
    <span class="cyber-button__content" :class="{ 'opacity-0': loading }">
      <slot />
    </span>
    <span class="cyber-button__ripple" ref="rippleRef"></span>
  </button>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  variant: {
    type: String,
    default: 'primary',
    validator: (v) => ['primary', 'secondary', 'danger', 'ghost'].includes(v)
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg'].includes(v)
  },
  loading: {
    type: Boolean,
    default: false
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['click'])
const rippleRef = ref(null)

function handleClick(e) {
  if (rippleRef.value) {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    rippleRef.value.style.left = `${x}px`
    rippleRef.value.style.top = `${y}px`
    rippleRef.value.classList.remove('active')
    void rippleRef.value.offsetWidth
    rippleRef.value.classList.add('active')
  }
  emit('click', e)
}
</script>

<style scoped>
.cyber-button {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: var(--radius-sm);
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  overflow: hidden;
  border: 1px solid transparent;
  background: transparent;
}

/* Sizes */
.cyber-button--sm {
  padding: 6px 12px;
  font-size: 12px;
  min-height: 28px;
}

.cyber-button--md {
  padding: 8px 16px;
  font-size: 14px;
  min-height: 36px;
}

.cyber-button--lg {
  padding: 12px 24px;
  font-size: 16px;
  min-height: 44px;
}

/* Primary Variant */
.cyber-button--primary {
  border-color: var(--primary-neon-blue);
  color: var(--primary-neon-blue);
  background: rgba(0, 240, 255, 0.1);
}

.cyber-button--primary:hover:not(:disabled) {
  background: rgba(0, 240, 255, 0.2);
  box-shadow: 0 0 20px rgba(0, 240, 255, 0.3), inset 0 0 10px rgba(0, 240, 255, 0.1);
}

/* Secondary Variant */
.cyber-button--secondary {
  border-color: var(--primary-neon-purple);
  color: var(--primary-neon-purple);
  background: rgba(188, 19, 254, 0.1);
}

.cyber-button--secondary:hover:not(:disabled) {
  background: rgba(188, 19, 254, 0.2);
  box-shadow: 0 0 20px rgba(188, 19, 254, 0.3), inset 0 0 10px rgba(188, 19, 254, 0.1);
}

/* Danger Variant */
.cyber-button--danger {
  border-color: var(--status-error);
  color: var(--status-error);
  background: rgba(255, 0, 60, 0.1);
}

.cyber-button--danger:hover:not(:disabled) {
  background: rgba(255, 0, 60, 0.2);
  box-shadow: 0 0 20px rgba(255, 0, 60, 0.3), inset 0 0 10px rgba(255, 0, 60, 0.1);
}

/* Ghost Variant */
.cyber-button--ghost {
  border-color: transparent;
  color: var(--text-secondary);
  background: transparent;
}

.cyber-button--ghost:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-primary);
}

/* Disabled State */
.cyber-button--disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Loading State */
.cyber-button--loading {
  cursor: wait;
}

.cyber-button__spinner {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
  color: currentColor;
}

.cyber-button__content {
  display: flex;
  align-items: center;
  gap: 6px;
  transition: opacity var(--transition-fast);
}

/* Ripple Effect */
.cyber-button__ripple {
  position: absolute;
  width: 4px;
  height: 4px;
  background: currentColor;
  border-radius: 50%;
  transform: scale(0);
  opacity: 0.4;
  pointer-events: none;
}

.cyber-button__ripple.active {
  animation: ripple 0.6s ease-out;
}

@keyframes ripple {
  to {
    transform: scale(100);
    opacity: 0;
  }
}
</style>
