<template>
  <div class="cyber-input" :class="{ 'cyber-input--focused': isFocused }">
    <div v-if="icon" class="cyber-input__icon">
      <component :is="icon" :size="18" />
    </div>
    
    <textarea
      v-if="type === 'textarea'"
      ref="inputRef"
      class="cyber-input__field cyber-input__textarea"
      :value="modelValue"
      :placeholder="placeholder"
      :disabled="disabled"
      @input="handleInput"
      @focus="isFocused = true"
      @blur="isFocused = false"
    />
    
    <input
      v-else
      ref="inputRef"
      class="cyber-input__field"
      :type="showPassword ? 'text' : type"
      :value="modelValue"
      :placeholder="placeholder"
      :disabled="disabled"
      @input="handleInput"
      @focus="isFocused = true"
      @blur="isFocused = false"
    />
    
    <button
      v-if="type === 'password'"
      type="button"
      class="cyber-input__toggle"
      @click="showPassword = !showPassword"
    >
      <Eye v-if="!showPassword" :size="18" />
      <EyeOff v-else :size="18" />
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Eye, EyeOff } from 'lucide-vue-next'

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  },
  type: {
    type: String,
    default: 'text',
    validator: (v) => ['text', 'password', 'textarea'].includes(v)
  },
  icon: {
    type: [Object, null],
    default: null
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

const inputRef = ref(null)
const isFocused = ref(false)
const showPassword = ref(false)

function handleInput(e) {
  emit('update:modelValue', e.target.value)
}

function focus() {
  inputRef.value?.focus()
}

defineExpose({ focus })
</script>

<style scoped>
.cyber-input {
  position: relative;
  display: flex;
  align-items: center;
  background: var(--bg-dark-secondary);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.cyber-input--focused {
  border-color: var(--primary-neon-blue);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
}

.cyber-input__icon {
  padding-left: 12px;
  color: var(--text-muted);
  display: flex;
  align-items: center;
}

.cyber-input__field {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  padding: 10px 12px;
  font-size: 14px;
  color: var(--text-primary);
  font-family: inherit;
}

.cyber-input__field::placeholder {
  color: var(--text-muted);
}

.cyber-input__field:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.cyber-input__textarea {
  min-height: 100px;
  resize: vertical;
}

.cyber-input__toggle {
  padding: 8px 12px;
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  transition: color var(--transition-fast);
}

.cyber-input__toggle:hover {
  color: var(--primary-neon-blue);
}
</style>
