import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getDepartments, getDepartmentDetail, getDepartmentStats } from '@/api/departments'

export const useDepartmentStore = defineStore('departments', () => {
  // State
  const departments = ref([])
  const currentDepartment = ref(null)
  const stats = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const getDeptById = computed(() => (id) => {
    return departments.value.find(d => d.id === id)
  })

  const ceoDepartment = computed(() => {
    return departments.value.find(d => d.code === 'ceo' || d.name.toLowerCase().includes('ceo'))
  })

  // Actions
  async function fetchDepartments() {
    loading.value = true
    error.value = null
    try {
      const res = await getDepartments()
      if (res.success) {
        departments.value = res.data
      } else {
        error.value = res.error || '获取部门列表失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Departments fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchDepartmentDetail(id) {
    loading.value = true
    error.value = null
    try {
      const res = await getDepartmentDetail(id)
      if (res.success) {
        currentDepartment.value = res.data
      } else {
        error.value = res.error || '获取部门详情失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Department detail fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchDepartmentStats(id) {
    try {
      const res = await getDepartmentStats(id)
      if (res.success) {
        stats.value = res.data
      }
    } catch (e) {
      console.error('Department stats fetch error:', e)
    }
  }

  function clearCurrentDepartment() {
    currentDepartment.value = null
    stats.value = null
  }

  return {
    // State
    departments,
    currentDepartment,
    stats,
    loading,
    error,
    // Getters
    getDeptById,
    ceoDepartment,
    // Actions
    fetchDepartments,
    fetchDepartmentDetail,
    fetchDepartmentStats,
    clearCurrentDepartment
  }
})
