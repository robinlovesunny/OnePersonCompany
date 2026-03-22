import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as settingsApi from '@/api/settings'

export const useSettingsStore = defineStore('settings', () => {
  // State
  const globalConfig = ref(null)
  const departmentConfigs = ref({})
  const modelGroups = ref([])
  const loading = ref(false)
  const error = ref(null)
  const saving = ref(false)

  // Actions
  async function fetchGlobalConfig() {
    loading.value = true
    error.value = null
    try {
      const res = await settingsApi.getLLMConfig()
      if (res.success) {
        globalConfig.value = res.data
      } else {
        error.value = res.error || '获取全局配置失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Global config fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function updateGlobalConfig(data) {
    saving.value = true
    error.value = null
    try {
      const res = await settingsApi.updateLLMConfig(data)
      if (res.success) {
        globalConfig.value = res.data
        return true
      } else {
        error.value = res.error || '更新全局配置失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Global config update error:', e)
    } finally {
      saving.value = false
    }
    return false
  }

  async function fetchDepartmentConfig(deptId) {
    loading.value = true
    error.value = null
    try {
      const res = await settingsApi.getDepartmentLLMConfig(deptId)
      if (res.success) {
        departmentConfigs.value[deptId] = res.data
      } else {
        error.value = res.error || '获取部门配置失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Department config fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function updateDepartmentConfig(deptId, data) {
    saving.value = true
    error.value = null
    try {
      const res = await settingsApi.updateDepartmentLLMConfig(deptId, data)
      if (res.success) {
        departmentConfigs.value[deptId] = res.data
        return true
      } else {
        error.value = res.error || '更新部门配置失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Department config update error:', e)
    } finally {
      saving.value = false
    }
    return false
  }

  function getDepartmentConfig(deptId) {
    return departmentConfigs.value[deptId] || null
  }

  async function fetchAvailableModels() {
    try {
      const res = await settingsApi.getAvailableModels()
      if (res.success && res.data?.groups) {
        modelGroups.value = res.data.groups
      }
    } catch (e) {
      console.error('Fetch available models error:', e)
    }
  }

  return {
    // State
    globalConfig,
    departmentConfigs,
    modelGroups,
    loading,
    error,
    saving,
    // Actions
    fetchGlobalConfig,
    updateGlobalConfig,
    fetchDepartmentConfig,
    updateDepartmentConfig,
    getDepartmentConfig,
    fetchAvailableModels
  }
})
