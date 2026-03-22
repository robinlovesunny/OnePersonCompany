import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatWithAgent } from '@/api/agents'
import { getDepartmentMessages } from '@/api/departments'
import { getMessages } from '@/api/messages'

export const useChatStore = defineStore('chat', () => {
  // State
  const messages = ref([])
  const currentDepartmentId = ref(null)
  const currentAgentId = ref(null)
  const currentAgentInfo = ref(null)
  const globalMode = ref(false) // 全局聊天模式
  const sending = ref(false)
  const loading = ref(false)
  const error = ref(null)
  const pagination = ref({
    page: 1,
    page_size: 50,
    total: 0,
    hasMore: false
  })

  // Getters
  const sortedMessages = computed(() => {
    return [...messages.value].sort((a, b) => 
      new Date(a.created_at) - new Date(b.created_at)
    )
  })

  // Actions
  async function fetchMessages(departmentId, page = 1) {
    if (!departmentId) return
    
    loading.value = true
    error.value = null
    try {
      const res = await getDepartmentMessages(departmentId, { 
        page, 
        page_size: pagination.value.page_size 
      })
      if (res.success) {
        if (page === 1) {
          messages.value = res.data.items
        } else {
          // Prepend older messages
          messages.value = [...res.data.items, ...messages.value]
        }
        pagination.value.total = res.data.total
        pagination.value.page = res.data.page
        pagination.value.hasMore = res.data.items.length === pagination.value.page_size
      } else {
        error.value = res.error || '获取消息失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Messages fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function loadMoreMessages() {
    if (loading.value || !pagination.value.hasMore) return
    if (globalMode.value) {
      await fetchGlobalMessages(pagination.value.page + 1)
    } else if (currentDepartmentId.value) {
      await fetchMessages(currentDepartmentId.value, pagination.value.page + 1)
    }
  }

  // 获取全公司消息（全局聊天模式）
  async function fetchGlobalMessages(page = 1) {
    loading.value = true
    error.value = null
    try {
      const res = await getMessages({ 
        page, 
        page_size: pagination.value.page_size 
      })
      if (res.success) {
        if (page === 1) {
          messages.value = res.data.items
        } else {
          // Prepend older messages
          messages.value = [...res.data.items, ...messages.value]
        }
        pagination.value.total = res.data.total
        pagination.value.page = res.data.page
        pagination.value.hasMore = res.data.items.length === pagination.value.page_size
      } else {
        error.value = res.error || '获取消息失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Global messages fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  // 设置全局模式
  function setGlobalMode() {
    if (!globalMode.value) {
      globalMode.value = true
      currentDepartmentId.value = null
      currentAgentId.value = null
      currentAgentInfo.value = null
      messages.value = []
      pagination.value.page = 1
      pagination.value.hasMore = false
      fetchGlobalMessages()
    }
  }

  // 发送全局消息（根据@提及发送到指定部门）
  async function sendGlobalMessage(content, targetDepartmentId, targetAgentId) {
    if (!targetDepartmentId || !content.trim() || sending.value) return null
    
    sending.value = true
    error.value = null
    
    // Optimistic update - add user message immediately
    const tempId = `temp-${Date.now()}`
    const userMessage = {
      id: tempId,
      sender_type: 'user',
      content: content.trim(),
      message_type: 'text',
      created_at: new Date().toISOString(),
      is_pending: true,
      department_id: targetDepartmentId
    }
    messages.value.push(userMessage)
    
    try {
      const res = await chatWithAgent(targetAgentId, { 
        content: content.trim(),
        context: { department_id: targetDepartmentId }
      })
      
      if (res.success) {
        // Remove temp message and mark as sent
        const idx = messages.value.findIndex(m => m.id === tempId)
        if (idx !== -1) {
          messages.value[idx] = {
            ...userMessage,
            id: res.data.message_id + '-user',
            is_pending: false
          }
        }
        
        // Add agent response
        const agentMessage = {
          id: res.data.message_id,
          sender_type: 'agent',
          agent_id: res.data.agent_id,
          content: res.data.content,
          message_type: 'text',
          created_at: res.data.timestamp,
          department_id: targetDepartmentId,
          metadata: res.data.metadata
        }
        messages.value.push(agentMessage)
        
        // 刷新全局消息列表以获取最新的 department_name 等字段
        if (globalMode.value) {
          await fetchGlobalMessages()
        }
        
        return agentMessage
      } else {
        // Mark message as failed
        const idx = messages.value.findIndex(m => m.id === tempId)
        if (idx !== -1) {
          messages.value[idx] = {
            ...userMessage,
            is_failed: true,
            is_pending: false
          }
        }
        error.value = res.error || '发送消息失败'
      }
    } catch (e) {
      // Mark message as failed
      const idx = messages.value.findIndex(m => m.id === tempId)
      if (idx !== -1) {
        messages.value[idx] = {
          ...userMessage,
          is_failed: true,
          is_pending: false
        }
      }
      error.value = e.message || '网络请求失败'
      console.error('Send global message error:', e)
    } finally {
      sending.value = false
    }
    
    return null
  }

  async function sendMessage(content) {
    if (!currentAgentId.value || !content.trim() || sending.value) return null
    
    sending.value = true
    error.value = null
    
    // Optimistic update - add user message immediately
    const tempId = `temp-${Date.now()}`
    const userMessage = {
      id: tempId,
      sender_type: 'user',
      content: content.trim(),
      message_type: 'text',
      created_at: new Date().toISOString(),
      is_pending: true,
      department_id: currentDepartmentId.value
    }
    messages.value.push(userMessage)
    
    try {
      const res = await chatWithAgent(currentAgentId.value, { 
        content: content.trim(),
        context: currentDepartmentId.value ? { department_id: currentDepartmentId.value } : null
      })
      
      if (res.success) {
        // Remove temp message and mark as sent
        const idx = messages.value.findIndex(m => m.id === tempId)
        if (idx !== -1) {
          messages.value[idx] = {
            ...userMessage,
            id: res.data.message_id + '-user',
            is_pending: false
          }
        }
        
        // Add agent response
        const agentMessage = {
          id: res.data.message_id,
          sender_type: 'agent',
          agent_id: res.data.agent_id,
          content: res.data.content,
          message_type: 'text',
          created_at: res.data.timestamp,
          department_id: currentDepartmentId.value,
          metadata: res.data.metadata
        }
        messages.value.push(agentMessage)
        
        return agentMessage
      } else {
        // Mark message as failed
        const idx = messages.value.findIndex(m => m.id === tempId)
        if (idx !== -1) {
          messages.value[idx] = {
            ...userMessage,
            is_failed: true,
            is_pending: false
          }
        }
        error.value = res.error || '发送消息失败'
      }
    } catch (e) {
      // Mark message as failed
      const idx = messages.value.findIndex(m => m.id === tempId)
      if (idx !== -1) {
        messages.value[idx] = {
          ...userMessage,
          is_failed: true,
          is_pending: false
        }
      }
      error.value = e.message || '网络请求失败'
      console.error('Send message error:', e)
    } finally {
      sending.value = false
    }
    
    return null
  }

  function setCurrentDepartment(departmentId, agentId, agentInfo = null) {
    // 切换回部门模式
    globalMode.value = false
    
    // Only reset messages if department changes
    if (currentDepartmentId.value !== departmentId) {
      messages.value = []
      pagination.value.page = 1
      pagination.value.hasMore = false
    }
    currentDepartmentId.value = departmentId
    currentAgentId.value = agentId
    currentAgentInfo.value = agentInfo
    
    // Fetch messages for the new department
    if (departmentId) {
      fetchMessages(departmentId)
    }
  }

  function retryMessage(messageId) {
    const msg = messages.value.find(m => m.id === messageId)
    if (msg && msg.is_failed) {
      // Remove failed message
      messages.value = messages.value.filter(m => m.id !== messageId)
      // Retry sending
      sendMessage(msg.content)
    }
  }

  function clearMessages() {
    messages.value = []
    currentDepartmentId.value = null
    currentAgentId.value = null
    currentAgentInfo.value = null
    globalMode.value = false
    pagination.value.page = 1
    pagination.value.hasMore = false
  }

  return {
    // State
    messages,
    currentDepartmentId,
    currentAgentId,
    currentAgentInfo,
    globalMode,
    sending,
    loading,
    error,
    pagination,
    // Getters
    sortedMessages,
    // Actions
    fetchMessages,
    fetchGlobalMessages,
    loadMoreMessages,
    sendMessage,
    sendGlobalMessage,
    setCurrentDepartment,
    setGlobalMode,
    retryMessage,
    clearMessages
  }
})
