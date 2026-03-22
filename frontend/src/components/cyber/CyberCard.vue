<template>
  <div 
    class="cyber-card"
    :class="[
      `cyber-card--${variant}`,
      { 'cyber-card--hoverable': hoverable },
      { 'cyber-card--glowing': glowing }
    ]"
  >
    <div v-if="$slots.header" class="cyber-card__header">
      <slot name="header" />
    </div>
    <div class="cyber-card__body">
      <slot />
    </div>
    <div v-if="$slots.footer" class="cyber-card__footer">
      <slot name="footer" />
    </div>
  </div>
</template>

<script setup>
defineProps({
  variant: {
    type: String,
    default: 'default',
    validator: (v) => ['default', 'success', 'warning', 'danger'].includes(v)
  },
  hoverable: {
    type: Boolean,
    default: false
  },
  glowing: {
    type: Boolean,
    default: false
  }
})
</script>

<style scoped>
.cyber-card {
  background: var(--bg-card);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-radius: var(--radius-md);
  border: 1px solid rgba(0, 240, 255, 0.2);
  transition: transform var(--transition-normal), box-shadow var(--transition-normal);
}

/* Variants */
.cyber-card--default {
  border-color: rgba(0, 240, 255, 0.2);
}

.cyber-card--success {
  border-color: rgba(10, 255, 10, 0.3);
}

.cyber-card--warning {
  border-color: rgba(255, 215, 0, 0.3);
}

.cyber-card--danger {
  border-color: rgba(255, 0, 60, 0.3);
}

/* Hoverable */
.cyber-card--hoverable {
  cursor: pointer;
}

.cyber-card--hoverable:hover {
  transform: translateY(-2px);
}

.cyber-card--default.cyber-card--hoverable:hover {
  box-shadow: 0 4px 20px rgba(0, 240, 255, 0.2), 0 0 30px rgba(0, 240, 255, 0.1);
  border-color: rgba(0, 240, 255, 0.4);
}

.cyber-card--success.cyber-card--hoverable:hover {
  box-shadow: 0 4px 20px rgba(10, 255, 10, 0.2), 0 0 30px rgba(10, 255, 10, 0.1);
  border-color: rgba(10, 255, 10, 0.5);
}

.cyber-card--warning.cyber-card--hoverable:hover {
  box-shadow: 0 4px 20px rgba(255, 215, 0, 0.2), 0 0 30px rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

.cyber-card--danger.cyber-card--hoverable:hover {
  box-shadow: 0 4px 20px rgba(255, 0, 60, 0.2), 0 0 30px rgba(255, 0, 60, 0.1);
  border-color: rgba(255, 0, 60, 0.5);
}

/* Glowing */
.cyber-card--glowing.cyber-card--default {
  box-shadow: 0 0 15px rgba(0, 240, 255, 0.15), inset 0 0 20px rgba(0, 240, 255, 0.03);
  border-color: rgba(0, 240, 255, 0.3);
}

.cyber-card--glowing.cyber-card--success {
  box-shadow: 0 0 15px rgba(10, 255, 10, 0.15), inset 0 0 20px rgba(10, 255, 10, 0.03);
  border-color: rgba(10, 255, 10, 0.4);
}

.cyber-card--glowing.cyber-card--warning {
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.15), inset 0 0 20px rgba(255, 215, 0, 0.03);
  border-color: rgba(255, 215, 0, 0.4);
}

.cyber-card--glowing.cyber-card--danger {
  box-shadow: 0 0 15px rgba(255, 0, 60, 0.15), inset 0 0 20px rgba(255, 0, 60, 0.03);
  border-color: rgba(255, 0, 60, 0.4);
}

/* Sections */
.cyber-card__header {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  font-weight: 600;
  color: var(--text-primary);
}

.cyber-card__body {
  padding: 20px;
}

.cyber-card__footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}
</style>
