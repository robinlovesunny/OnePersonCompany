<template>
  <div 
    class="cyber-avatar"
    :class="[`cyber-avatar--${size}`]"
    :style="{ '--avatar-color': color }"
  >
    <span class="cyber-avatar__initial">{{ initial }}</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: {
    type: String,
    default: ''
  },
  codename: {
    type: String,
    default: ''
  },
  color: {
    type: String,
    default: '#00f0ff'
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg'].includes(v)
  }
})

const initial = computed(() => {
  if (props.codename) {
    return props.codename.charAt(0).toUpperCase()
  }
  if (props.name) {
    return props.name.charAt(0).toUpperCase()
  }
  return '?'
})
</script>

<style scoped>
.cyber-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--bg-dark-secondary);
  border: 2px solid var(--avatar-color, var(--primary-neon-blue));
  box-shadow: 0 0 10px var(--avatar-color, var(--primary-neon-blue));
  font-weight: 600;
  color: var(--avatar-color, var(--primary-neon-blue));
}

.cyber-avatar--sm {
  width: 32px;
  height: 32px;
  font-size: 12px;
}

.cyber-avatar--md {
  width: 48px;
  height: 48px;
  font-size: 18px;
}

.cyber-avatar--lg {
  width: 64px;
  height: 64px;
  font-size: 24px;
}

.cyber-avatar__initial {
  text-shadow: 0 0 8px var(--avatar-color, var(--primary-neon-blue));
}
</style>
