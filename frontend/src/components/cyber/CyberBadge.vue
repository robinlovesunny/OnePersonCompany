<template>
  <span 
    class="cyber-badge"
    :class="[
      `cyber-badge--${status}`,
      { 'cyber-badge--pulse': pulse }
    ]"
  >
    <span class="cyber-badge__dot"></span>
    <span v-if="label" class="cyber-badge__label">{{ label }}</span>
  </span>
</template>

<script setup>
defineProps({
  status: {
    type: String,
    default: 'info',
    validator: (v) => ['success', 'warning', 'danger', 'info'].includes(v)
  },
  pulse: {
    type: Boolean,
    default: false
  },
  label: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.cyber-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.cyber-badge__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.cyber-badge__label {
  font-size: 12px;
  font-weight: 500;
}

/* Status Colors */
.cyber-badge--success .cyber-badge__dot {
  background: var(--status-success);
  box-shadow: 0 0 6px var(--status-success);
}

.cyber-badge--success .cyber-badge__label {
  color: var(--status-success);
}

.cyber-badge--warning .cyber-badge__dot {
  background: var(--status-warning);
  box-shadow: 0 0 6px var(--status-warning);
}

.cyber-badge--warning .cyber-badge__label {
  color: var(--status-warning);
}

.cyber-badge--danger .cyber-badge__dot {
  background: var(--status-error);
  box-shadow: 0 0 6px var(--status-error);
}

.cyber-badge--danger .cyber-badge__label {
  color: var(--status-error);
}

.cyber-badge--info .cyber-badge__dot {
  background: var(--status-info);
  box-shadow: 0 0 6px var(--status-info);
}

.cyber-badge--info .cyber-badge__label {
  color: var(--status-info);
}

/* Pulse Animation */
.cyber-badge--pulse .cyber-badge__dot {
  animation: badge-pulse 2s ease-in-out infinite;
}

@keyframes badge-pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.6;
    transform: scale(1.2);
  }
}
</style>
