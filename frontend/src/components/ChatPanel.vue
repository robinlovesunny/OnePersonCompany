<template>
  <div class="chat-panel" :style="{ height }">
    <!-- Agent Header (非全局模式下显示) -->
    <div v-if="showHeader && agentInfo && !globalMode" class="chat-panel__agent-header">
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
    
    <!-- Global Mode Header -->
    <div v-if="showHeader && globalMode" class="chat-panel__global-header">
      <div class="chat-panel__global-title">
        <span>全公司消息</span>
        <CyberBadge status="info" label="全局" />
      </div>
      <p class="chat-panel__global-hint">输入 @ 选择代理发送消息</p>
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
        <p class="chat-panel__empty-text">{{ globalMode ? '输入 @ 选择代理发送消息' : '发送消息与 AI 代理互动' }}</p>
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
            :name="getAgentInfoForMessage(message)?.name || 'AI'"
            :codename="getAgentInfoForMessage(message)?.codename || 'BOT'"
            :color="getDepartmentColor(message.department_name || message.department_id)"
            size="sm"
            class="chat-panel__message-avatar"
          />

          <!-- Message Content -->
          <div class="chat-panel__message-bubble">
            <!-- 全局模式下显示部门标签 -->
            <span 
              v-if="globalMode && message.sender_type === 'agent' && message.department_name"
              class="chat-panel__dept-badge"
              :style="{ '--badge-color': getDepartmentColor(message.department_name) }"
            >
              {{ message.department_name }}
            </span>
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
          v-if="agentInfo && !globalMode"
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

    <!-- @ Mention Popup -->
    <div v-if="showMentionPopup && globalMode" class="chat-panel__mention-popup">
      <div class="chat-panel__mention-header">@ 选择代理</div>
      <div class="chat-panel__mention-list">
        <button
          v-for="agent in filteredAgents"
          :key="agent.id"
          class="chat-panel__mention-item"
          :style="{ '--agent-color': agent.color }"
          @click="selectMention(agent)"
        >
          <CyberAvatar 
            :name="agent.name" 
            :codename="agent.codename" 
            :color="agent.color"
            size="xs"
          />
          <div class="chat-panel__mention-info">
            <span class="chat-panel__mention-name">{{ agent.codename }}</span>
            <span class="chat-panel__mention-dept">{{ agent.departmentName }}</span>
          </div>
        </button>
        <div v-if="filteredAgents.length === 0" class="chat-panel__mention-empty">
          未找到匹配的代理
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
          :placeholder="globalMode ? '输入 @ 选择代理...' : '输入消息...'"
          rows="1"
          :disabled="chatStore.sending || (!globalMode && !currentAgentId)"
          @keydown="handleKeydown"
          @input="handleInput"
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
        {{ globalMode ? '按 Enter 发送 | @ + 名称选择代理' : '按 Enter 发送，Shift + Enter 换行' }}
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { Bot, Send, Loader2 } from 'lucide-vue-next'
import { CyberAvatar, CyberBadge, CyberButton } from '@/components/cyber'
import { useChatStore } from '@/stores/chat'
import { useDepartmentStore } from '@/stores/departments'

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
  },
  globalMode: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['message-sent'])

const chatStore = useChatStore()
const departmentStore = useDepartmentStore()

// Refs
const messagesContainer = ref(null)
const inputRef = ref(null)
const inputMessage = ref('')
const showMentionPopup = ref(false)
const mentionFilter = ref('')
const mentionStartIndex = ref(-1)

// 部门颜色映射
const departmentColors = {
  'CEO 办公室': '#00f0ff',
  'CEO办公室': '#00f0ff',
  'ceo': '#00f0ff',
  '财务部': '#ffd700',
  'finance': '#ffd700',
  '研发部': '#ff00ff',
  'rd': '#ff00ff'
}

// 所有Agent列表（用于@提及）
const allAgents = computed(() => {
  const agents = []
  const depts = departmentStore.departments
  
  // 使用store中的部门数据，如果没有则使用fallback
  const departmentsData = depts.length > 0 ? depts : [
    { 
      id: '00000000-0000-0000-0000-000000000010',
      name: 'CEO 办公室', 
      code: 'ceo',
      agents: [{
        id: '00000000-0000-0000-0000-000000000100',
        name: 'CEO Assistant',
        codename: 'ATLAS',
        avatar_config: { color: '#00f0ff' }
      }]
    },
    { 
      id: '00000000-0000-0000-0000-000000000011',
      name: '财务部', 
      code: 'finance',
      agents: [{
        id: '00000000-0000-0000-0000-000000000101',
        name: 'CFO Agent',
        codename: 'LEDGER',
        avatar_config: { color: '#ffd700' }
      }]
    },
    { 
      id: '00000000-0000-0000-0000-000000000012',
      name: '研发部', 
      code: 'rd',
      agents: [{
        id: '00000000-0000-0000-0000-000000000102',
        name: 'CTO Agent',
        codename: 'NEXUS',
        avatar_config: { color: '#bc13fe' }
      }]
    }
  ]
  
  for (const dept of departmentsData) {
    const deptAgents = dept.agents || (dept.agent ? [dept.agent] : [])
    for (const agent of deptAgents) {
      agents.push({
        id: agent.id,
        name: agent.name,
        codename: agent.codename,
        color: agent.avatar_config?.color || getDepartmentColor(dept.name),
        departmentId: dept.id,
        departmentName: dept.name,
        departmentCode: dept.code
      })
    }
  }
  return agents
})

// 过滤后的Agent列表
const filteredAgents = computed(() => {
  if (!mentionFilter.value) return allAgents.value
  const filter = mentionFilter.value.toLowerCase()
  return allAgents.value.filter(agent => 
    agent.codename.toLowerCase().includes(filter) ||
    agent.name.toLowerCase().includes(filter)
  )
})

// CEO部门信息（默认发送目标）
const ceoDepartment = computed(() => {
  const ceo = allAgents.value.find(a => a.codename === 'ATLAS' || a.departmentCode === 'ceo')
  return ceo ? { departmentId: ceo.departmentId, agentId: ceo.id } : null
})

// Computed
const currentAgentId = computed(() => props.agentId || chatStore.currentAgentId)

const sortedMessages = computed(() => chatStore.sortedMessages)

const canSend = computed(() => {
  if (props.globalMode) {
    return inputMessage.value.trim() && !chatStore.sending
  }
  return inputMessage.value.trim() && currentAgentId.value && !chatStore.sending
})

const agentColor = computed(() => {
  return props.agentInfo?.avatar_config?.color || '#00f0ff'
})

// 获取部门颜色
function getDepartmentColor(deptNameOrId) {
  if (!deptNameOrId) return '#00f0ff'
  
  // 先尝试直接匹配名称
  if (departmentColors[deptNameOrId]) {
    return departmentColors[deptNameOrId]
  }
  
  // 尝试模糊匹配
  const lowerName = deptNameOrId.toLowerCase()
  if (lowerName.includes('ceo')) return '#00f0ff'
  if (lowerName.includes('财务') || lowerName.includes('finance')) return '#ffd700'
  if (lowerName.includes('研发') || lowerName.includes('rd')) return '#ff00ff'
  
  return '#00f0ff'
}

// 获取消息对应的Agent信息
function getAgentInfoForMessage(message) {
  if (!props.globalMode) return props.agentInfo
  
  const agent = allAgents.value.find(a => a.id === message.agent_id)
  if (agent) {
    return { name: agent.name, codename: agent.codename }
  }
  return { name: 'AI', codename: 'BOT' }
}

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

// 处理输入事件，检测@提及
function handleInput(e) {
  adjustTextareaHeight()
  
  if (!props.globalMode) return
  
  const value = inputMessage.value
  const cursorPos = inputRef.value?.selectionStart || 0
  
  // 查找光标前最近的@符号
  const textBeforeCursor = value.substring(0, cursorPos)
  const lastAtIndex = textBeforeCursor.lastIndexOf('@')
  
  if (lastAtIndex !== -1) {
    // 检查@后面是否有空格（表示已经选择完成）
    const textAfterAt = textBeforeCursor.substring(lastAtIndex + 1)
    if (!textAfterAt.includes(' ')) {
      showMentionPopup.value = true
      mentionStartIndex.value = lastAtIndex
      mentionFilter.value = textAfterAt
    } else {
      showMentionPopup.value = false
    }
  } else {
    showMentionPopup.value = false
  }
}

// 选择提及的Agent
function selectMention(agent) {
  const beforeAt = inputMessage.value.substring(0, mentionStartIndex.value)
  const afterCursor = inputMessage.value.substring(inputRef.value?.selectionStart || mentionStartIndex.value + 1 + mentionFilter.value.length)
  
  inputMessage.value = `${beforeAt}@${agent.codename} ${afterCursor}`
  showMentionPopup.value = false
  mentionFilter.value = ''
  
  // 聚焦回输入框
  nextTick(() => {
    inputRef.value?.focus()
  })
}

function handleKeydown(e) {
  // 如果提及弹窗打开，处理上下键和回车
  if (showMentionPopup.value && props.globalMode) {
    if (e.key === 'Escape') {
      e.preventDefault()
      showMentionPopup.value = false
      return
    }
    if (e.key === 'Enter' && filteredAgents.value.length > 0) {
      e.preventDefault()
      selectMention(filteredAgents.value[0])
      return
    }
  }
  
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

// 解析消息中的@提及
function parseMention(content) {
  const mentionRegex = /@(\w+)/
  const match = content.match(mentionRegex)
  
  if (match) {
    const codename = match[1].toUpperCase()
    const agent = allAgents.value.find(a => a.codename.toUpperCase() === codename)
    if (agent) {
      return {
        agentId: agent.id,
        departmentId: agent.departmentId,
        codename: agent.codename
      }
    }
  }
  
  return null
}

async function sendMessage() {
  if (!canSend.value) return
  
  const content = inputMessage.value.trim()
  inputMessage.value = ''
  adjustTextareaHeight()
  showMentionPopup.value = false
  
  let result = null
  
  if (props.globalMode) {
    // 全局模式：解析@提及
    const mention = parseMention(content)
    
    if (mention) {
      // 有@提及，发送到指定部门
      result = await chatStore.sendGlobalMessage(content, mention.departmentId, mention.agentId)
    } else {
      // 没有@提及，默认发送给CEO
      if (ceoDepartment.value) {
        result = await chatStore.sendGlobalMessage(content, ceoDepartment.value.departmentId, ceoDepartment.value.agentId)
      }
    }
  } else {
    // 部门模式：使用原有逻辑
    result = await chatStore.sendMessage(content)
  }
  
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
  () => [props.departmentId, props.agentId, props.agentInfo, props.globalMode],
  ([deptId, agentId, agentInfo, isGlobal]) => {
    if (isGlobal) {
      chatStore.setGlobalMode()
    } else if (deptId || agentId) {
      chatStore.setCurrentDepartment(deptId, agentId, agentInfo)
    }
  },
  { immediate: true }
)

onMounted(() => {
  scrollToBottom()
  // 确保部门数据已加载
  if (departmentStore.departments.length === 0) {
    departmentStore.fetchDepartments()
  }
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

/* Global Mode Header */
.chat-panel__global-header {
  padding: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.chat-panel__global-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 600;
  color: var(--primary-neon-blue);
}

.chat-panel__global-hint {
  margin: 8px 0 0 0;
  font-size: 12px;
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

/* 部门标签 */
.chat-panel__dept-badge {
  display: inline-block;
  padding: 2px 8px;
  margin-bottom: 6px;
  font-size: 10px;
  font-family: var(--font-mono);
  font-weight: 600;
  color: var(--badge-color, #00f0ff);
  background: rgba(0, 0, 0, 0.4);
  border: 1px solid var(--badge-color, #00f0ff);
  border-radius: 4px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  box-shadow: 0 0 8px rgba(var(--badge-color), 0.3);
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

/* @ Mention Popup */
.chat-panel__mention-popup {
  position: absolute;
  bottom: 100%;
  left: 16px;
  right: 16px;
  margin-bottom: 8px;
  background: rgba(10, 10, 15, 0.95);
  border: 1px solid rgba(0, 240, 255, 0.4);
  border-radius: var(--radius-md);
  box-shadow: 0 0 20px rgba(0, 240, 255, 0.2), 0 8px 32px rgba(0, 0, 0, 0.5);
  z-index: 100;
  max-height: 200px;
  overflow-y: auto;
}

.chat-panel__mention-header {
  padding: 10px 12px;
  font-size: 11px;
  font-weight: 600;
  color: var(--primary-neon-blue);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.chat-panel__mention-list {
  padding: 8px;
}

.chat-panel__mention-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px 12px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  text-align: left;
}

.chat-panel__mention-item:hover {
  background: rgba(0, 240, 255, 0.1);
  border-color: var(--agent-color, var(--primary-neon-blue));
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
}

.chat-panel__mention-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.chat-panel__mention-name {
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-mono);
  color: var(--agent-color, var(--text-primary));
}

.chat-panel__mention-dept {
  font-size: 11px;
  color: var(--text-muted);
}

.chat-panel__mention-empty {
  padding: 16px;
  text-align: center;
  font-size: 12px;
  color: var(--text-muted);
}

/* Input Area - relative positioning for popup */
.chat-panel__input-area {
  position: relative;
  padding: 12px 16px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}
</style>
