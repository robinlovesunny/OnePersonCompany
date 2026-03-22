import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getDashboardOverview } from '@/api/dashboard'

export const useDashboardStore = defineStore('dashboard', () => {
  // State
  const overview = ref(null)
  const loading = ref(false)
  const error = ref(null)
  let pollTimer = null

  // Getters
  const departmentList = computed(() => overview.value?.departments || [])
  
  const summary = computed(() => overview.value?.summary || {
    total_tasks: 0,
    pending_tasks: 0,
    today_tasks: 0,
    unread_messages: 0
  })

  const company = computed(() => overview.value?.company || { name: '一人公司', industry: null })

  // Actions
  async function fetchOverview() {
    loading.value = true
    error.value = null
    try {
      const res = await getDashboardOverview()
      if (res.success) {
        overview.value = res.data
      } else {
        error.value = res.error || '获取数据失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Dashboard fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  function startPolling(interval = 30000) {
    stopPolling()
    fetchOverview()
    pollTimer = setInterval(fetchOverview, interval)
  }

  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  return {
    // State
    overview,
    loading,
    error,
    // Getters
    departmentList,
    summary,
    company,
    // Actions
    fetchOverview,
    startPolling,
    stopPolling
  }
})
