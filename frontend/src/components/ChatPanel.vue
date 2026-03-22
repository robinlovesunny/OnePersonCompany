<template>
  <div class="chat-panel" :style="{ height }">
    <!-- Agent Header -->
    <div v-if="showHeader && agentInfo" class="chat-panel__agent-header">
      <CyberAvatar 
        :name="agentInfo.name" 
        :codename="agentInfo.codename" 
        :color="agentColor"
        size="sm"
      />
      <div class="chat-panel__agent-info">
        <span class="chat-panel__agent-name">{{ agentInfo.name }}</span>
        <span class="chat-panel__agent-codename">{{ agentInfo.codename }}</span>
      </div>
      <CyberBadge status="success" label="在线" pulse />
    </div>

    <!-- Messages Area -->
    <div 
      ref="messagesContainer" 
      class="chat-panel__messages"
      @scroll="handleScroll"
    >
      <!-- Load More Indicator -->
      <div v-if="chatStore.loading && chatStore.pagination.page > 1" class="chat-panel__load-more">
        <Loader2 :size="20" class="animate-spin" />
        <span>加载更多消息...</span>
      </div>

      <!-- Empty State -->
      <div v-if="!chatStore.loading && sortedMessages.length === 0" class="chat-panel__empty">
        <Bot :size="48" class="chat-panel__empty-icon" />
        <p class="chat-panel__empty-title">开始对话</p>
        <p class="chat-panel__empty-text">发送消息与 AI 代理互动</p>
      </div>

      <!-- Messages List -->
      <TransitionGroup name="message-slide" tag="div" class="chat-panel__messages-list">
        <div 
          v-for="message in sortedMessages" 
          :key="message.id"
          class="chat-panel__message"
          :class="{
            'chat-panel__message--user': message.sender_type === 'user',
            'chat-panel__message--agent': message.sender_type === 'agent',
            'chat-panel__message--system': message.sender_type === 'system',
            'chat-panel__message--pending': message.is_pending,
            'chat-panel__message--failed': message.is_failed
          }"
        >
          <!-- Agent Avatar -->
          <CyberAvatar 
            v-if="message.sender_type === 'agent'"
            :name="agentInfo?.name || 'AI'"
            :codename="agentInfo?.codename || 'BOT'"
            :color="agentColor"
            size="sm"
            class="chat-panel__message-avatar"
          />

          <!-- Message Content -->
          <div class="chat-panel__message-bubble">
            <p class="chat-panel__message-content">{{ message.content }}</p>
            <div class="chat-panel__message-meta">
              <span class="chat-panel__message-time">{{ formatTime(message.created_at) }}</span>
              <span v-if="message.is_pending" class="chat-panel__message-status">
                <Loader2 :size="12" class="animate-spin" />
              </span>
              <span v-if="message.is_failed" class="chat-panel__message-status chat-panel__message-status--failed">
                发送失败
                <button @click="retryMessage(message.id)" class="chat-panel__retry-btn">
                  重试
                </button>
              </span>
            </div>
          </div>
        </div>
      </TransitionGroup>

      <!-- Typing Indicator -->
      <div v-if="chatStore.sending" class="chat-panel__typing">
        <CyberAvatar 
          v-if="agentInfo"
          :name="agentInfo.name"
          :codename="agentInfo.codename"
          :color="agentColor"
          size="sm"
        />
        <div class="chat-panel__typing-bubble">
          <span class="chat-panel__typing-dot"></span>
          <span class="chat-panel__typing-dot"></span>
          <span class="chat-panel__typing-dot"></span>
          <span class="chat-panel__typing-text">思考中...</span>
        </div>
      </div>
    </div>

    <!-- Input Area -->
    <div class="chat-panel__input-area">
      <div class="chat-panel__input-wrapper">
        <textarea
          ref="inputRef"
          v-model="inputMessage"
          class="chat-panel__input"
          placeholder="输入消息..."
          rows="1"
          :disabled="chatStore.sending || !currentAgentId"
          @keydown="handleKeydown"
          @input="adjustTextareaHeight"
        ></textarea>
        <CyberButton 
          variant="primary"
          size="sm"
          :loading="chatStore.sending"
          :disabled="!canSend"
          @click="sendMessage"
        >
          <Send :size="16" />
        </CyberButton>
      </div>
      <p class="chat-panel__input-hint">
        按 Enter 发送，Shift + Enter 换行
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { Bot, Send, Loader2 } from 'lucide-vue-next'
import { CyberAvatar, CyberBadge, CyberButton } from '@/components/cyber'
import { useChatStore } from '@/stores/chat'

const props = defineProps({
  departmentId: {
    type: String,
    default: null
  },
  agentId: {
    type: String,
    default: null
  },
  agentInfo: {
    type: Object,
    default: null
  },
  height: {
    type: String,
    default: '100%'
  },
  showHeader: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['message-sent'])

const chatStore = useChatStore()

// Refs
const messagesContainer = ref(null)
const inputRef = ref(null)
const inputMessage = ref('')

// Computed
const currentAgentId = computed(() => props.agentId || chatStore.currentAgentId)

const sortedMessages = computed(() => chatStore.sortedMessages)

const canSend = computed(() => {
  return inputMessage.value.trim() && currentAgentId.value && !chatStore.sending
})

const agentColor = computed(() => {
  return props.agentInfo?.avatar_config?.color || '#00f0ff'
})

// Methods
function formatTime(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const isToday = date.toDateString() === now.toDateString()
  
  if (isToday) {
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function adjustTextareaHeight() {
  if (inputRef.value) {
    inputRef.value.style.height = 'auto'
    inputRef.value.style.height = Math.min(inputRef.value.scrollHeight, 120) + 'px'
  }
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

async function sendMessage() {
  if (!canSend.value) return
  
  const content = inputMessage.value.trim()
  inputMessage.value = ''
  adjustTextareaHeight()
  
  const result = await chatStore.sendMessage(content)
  if (result) {
    emit('message-sent', result)
  }
  
  await nextTick()
  scrollToBottom()
}

function retryMessage(messageId) {
  chatStore.retryMessage(messageId)
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

function handleScroll() {
  if (messagesContainer.value) {
    const { scrollTop } = messagesContainer.value
    // Load more when scrolled to top
    if (scrollTop < 50 && chatStore.pagination.hasMore && !chatStore.loading) {
      chatStore.loadMoreMessages()
    }
  }
}

// Watch for new messages and scroll to bottom
watch(() => sortedMessages.value.length, () => {
  nextTick(() => {
    scrollToBottom()
  })
})

// Watch for props changes to update chat store
watch(
  () => [props.departmentId, props.agentId, props.agentInfo],
  ([deptId, agentId, agentInfo]) => {
    if (deptId || agentId) {
      chatStore.setCurrentDepartment(deptId, agentId, agentInfo)
    }
  },
  { immediate: true }
)

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.chat-panel {
  display: flex;
  flex-direction: column;
  background: var(--bg-dark-secondary);
  overflow: hidden;
}

/* Agent Header */
.chat-panel__agent-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.chat-panel__agent-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.chat-panel__agent-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.chat-panel__agent-codename {
  font-size: 12px;
  font-family: var(--font-mono);
  color: var(--text-muted);
}

/* Messages Area */
.chat-panel__messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
}

.chat-panel__messages-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chat-panel__load-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  color: var(--text-muted);
  font-size: 12px;
}

/* Empty State */
.chat-panel__empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 40px 20px;
}

.chat-panel__empty-icon {
  color: var(--primary-neon-purple);
  margin-bottom: 16px;
  opacity: 0.5;
}

.chat-panel__empty-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: var(--text-primary);
}

.chat-panel__empty-text {
  margin: 0;
  font-size: 13px;
  color: var(--text-muted);
}

/* Message Bubble */
.chat-panel__message {
  display: flex;
  gap: 10px;
  max-width: 85%;
}

.chat-panel__message--user {
  margin-left: auto;
  flex-direction: row-reverse;
}

.chat-panel__message--agent {
  margin-right: auto;
}

.chat-panel__message--system {
  margin: 0 auto;
  max-width: 100%;
}

.chat-panel__message-avatar {
  flex-shrink: 0;
}

.chat-panel__message-bubble {
  padding: 10px 14px;
  border-radius: var(--radius-md);
  position: relative;
}

.chat-panel__message--user .chat-panel__message-bubble {
  background: rgba(0, 240, 255, 0.15);
  border: 1px solid rgba(0, 240, 255, 0.3);
}

.chat-panel__message--agent .chat-panel__message-bubble {
  background: var(--bg-card);
  border: 1px solid rgba(188, 19, 254, 0.3);
}

.chat-panel__message--system .chat-panel__message-bubble {
  background: transparent;
  text-align: center;
}

.chat-panel__message--pending .chat-panel__message-bubble {
  opacity: 0.7;
}

.chat-panel__message--failed .chat-panel__message-bubble {
  border-color: var(--status-error);
}

.chat-panel__message-content {
  margin: 0;
  font-size: 14px;
  line-height: 1.5;
  color: var(--text-primary);
  word-wrap: break-word;
  white-space: pre-wrap;
}

.chat-panel__message--system .chat-panel__message-content {
  color: var(--text-muted);
  font-size: 12px;
}

.chat-panel__message-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
}

.chat-panel__message-time {
  font-size: 11px;
  color: var(--text-muted);
}

.chat-panel__message-status {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: var(--text-muted);
}

.chat-panel__message-status--failed {
  color: var(--status-error);
}

.chat-panel__retry-btn {
  background: transparent;
  border: none;
  color: var(--primary-neon-blue);
  cursor: pointer;
  font-size: 11px;
  text-decoration: underline;
  padding: 0;
}

.chat-panel__retry-btn:hover {
  color: var(--primary-neon-purple);
}

/* Typing Indicator */
.chat-panel__typing {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding-top: 16px;
}

.chat-panel__typing-bubble {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 10px 14px;
  background: var(--bg-card);
  border: 1px solid rgba(188, 19, 254, 0.3);
  border-radius: var(--radius-md);
}

.chat-panel__typing-dot {
  width: 6px;
  height: 6px;
  background: var(--primary-neon-blue);
  border-radius: 50%;
  animation: typing-bounce 1.4s ease-in-out infinite;
}

.chat-panel__typing-dot:nth-child(2) {
  animation-delay: 0.2s;
}

.chat-panel__typing-dot:nth-child(3) {
  animation-delay: 0.4s;
}

.chat-panel__typing-text {
  margin-left: 8px;
  font-size: 12px;
  color: var(--text-muted);
}

@keyframes typing-bounce {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-6px);
  }
}

/* Input Area */
.chat-panel__input-area {
  padding: 12px 16px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.chat-panel__input-wrapper {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  background: var(--bg-dark-primary);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-md);
  padding: 8px 12px;
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.chat-panel__input-wrapper:focus-within {
  border-color: var(--primary-neon-blue);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
}

.chat-panel__input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
  resize: none;
  min-height: 24px;
  max-height: 120px;
  line-height: 1.5;
}

.chat-panel__input::placeholder {
  color: var(--text-muted);
}

.chat-panel__input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.chat-panel__input-hint {
  margin: 8px 0 0 0;
  font-size: 11px;
  color: var(--text-muted);
  text-align: center;
}

/* Message Transition */
.message-slide-enter-active {
  transition: all var(--transition-normal);
}

.message-slide-leave-active {
  transition: all var(--transition-fast);
}

.message-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.message-slide-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>
