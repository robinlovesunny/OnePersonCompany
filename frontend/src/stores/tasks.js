import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as tasksApi from '@/api/tasks'

export const useTaskStore = defineStore('tasks', () => {
  // State
  const tasks = ref([])
  const currentTask = ref(null)
  const filters = ref({
    status: null,
    priority: null,
    assignee_id: null,
    assignee_type: null
  })
  const pagination = ref({
    page: 1,
    page_size: 20,
    total: 0
  })
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const filteredTasks = computed(() => {
    return tasks.value
  })

  const tasksByStatus = computed(() => {
    const grouped = {
      pending: [],
      in_progress: [],
      review: [],
      completed: [],
      cancelled: []
    }
    tasks.value.forEach(task => {
      if (grouped[task.status]) {
        grouped[task.status].push(task)
      }
    })
    return grouped
  })

  const totalPages = computed(() => {
    return Math.ceil(pagination.value.total / pagination.value.page_size)
  })

  // Actions
  async function fetchTasks(params = {}) {
    loading.value = true
    error.value = null
    try {
      const queryParams = {
        page: pagination.value.page,
        page_size: pagination.value.page_size,
        ...filters.value,
        ...params
      }
      // Remove null/undefined values
      Object.keys(queryParams).forEach(key => {
        if (queryParams[key] === null || queryParams[key] === undefined || queryParams[key] === '') {
          delete queryParams[key]
        }
      })
      
      const res = await tasksApi.getTasks(queryParams)
      if (res.success) {
        tasks.value = res.data.items
        pagination.value.total = res.data.total
        pagination.value.page = res.data.page
      } else {
        error.value = res.error || '获取任务列表失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Tasks fetch error:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchTask(id) {
    loading.value = true
    error.value = null
    try {
      const res = await tasksApi.getTask(id)
      if (res.success) {
        currentTask.value = res.data
        return res.data
      } else {
        error.value = res.error || '获取任务详情失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Task fetch error:', e)
    } finally {
      loading.value = false
    }
    return null
  }

  async function createTask(data) {
    loading.value = true
    error.value = null
    try {
      const res = await tasksApi.createTask(data)
      if (res.success) {
        await fetchTasks()
        return res.data
      } else {
        error.value = res.error || '创建任务失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Task create error:', e)
    } finally {
      loading.value = false
    }
    return null
  }

  async function updateTask(id, data) {
    loading.value = true
    error.value = null
    try {
      const res = await tasksApi.updateTask(id, data)
      if (res.success) {
        // Update local task if it's the current one
        if (currentTask.value && currentTask.value.id === id) {
          currentTask.value = { ...currentTask.value, ...res.data }
        }
        // Refresh list
        await fetchTasks()
        return res.data
      } else {
        error.value = res.error || '更新任务失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Task update error:', e)
    } finally {
      loading.value = false
    }
    return null
  }

  async function deleteTask(id) {
    loading.value = true
    error.value = null
    try {
      const res = await tasksApi.deleteTask(id)
      if (res.success) {
        await fetchTasks()
        return true
      } else {
        error.value = res.error || '删除任务失败'
      }
    } catch (e) {
      error.value = e.message || '网络请求失败'
      console.error('Task delete error:', e)
    } finally {
      loading.value = false
    }
    return false
  }

  async function assignTask(id, data) {
    try {
      const res = await tasksApi.assignTask(id, data)
      if (res.success) {
        if (currentTask.value && currentTask.value.id === id) {
          currentTask.value = { ...currentTask.value, ...res.data }
        }
        return res.data
      }
    } catch (e) {
      console.error('Task assign error:', e)
    }
    return null
  }

  async function completeTask(id) {
    try {
      const res = await tasksApi.completeTask(id)
      if (res.success) {
        if (currentTask.value && currentTask.value.id === id) {
          currentTask.value = { ...currentTask.value, ...res.data }
        }
        await fetchTasks()
        return res.data
      }
    } catch (e) {
      console.error('Task complete error:', e)
    }
    return null
  }

  async function addComment(id, data) {
    try {
      const res = await tasksApi.addComment(id, data)
      if (res.success) {
        // Refresh current task to get updated comments
        if (currentTask.value && currentTask.value.id === id) {
          await fetchTask(id)
        }
        return res.data
      }
    } catch (e) {
      console.error('Comment add error:', e)
    }
    return null
  }

  async function fetchSubtasks(id) {
    try {
      const res = await tasksApi.getSubtasks(id)
      if (res.success) {
        return res.data
      }
    } catch (e) {
      console.error('Subtasks fetch error:', e)
    }
    return []
  }

  async function createSubtask(id, data) {
    try {
      const res = await tasksApi.createSubtask(id, data)
      if (res.success) {
        // Refresh current task to get updated subtasks
        if (currentTask.value && currentTask.value.id === id) {
          await fetchTask(id)
        }
        return res.data
      }
    } catch (e) {
      console.error('Subtask create error:', e)
    }
    return null
  }

  async function toggleSubtask(taskId, subtaskId, status) {
    try {
      const res = await tasksApi.updateSubtask(taskId, subtaskId, { status })
      if (res.success) {
        // Refresh current task to get updated subtasks
        if (currentTask.value && currentTask.value.id === taskId) {
          await fetchTask(taskId)
        }
        return res.data
      }
    } catch (e) {
      console.error('Subtask toggle error:', e)
    }
    return null
  }

  function setFilters(newFilters) {
    filters.value = { ...filters.value, ...newFilters }
    pagination.value.page = 1
  }

  function setPage(page) {
    pagination.value.page = page
  }

  function clearCurrentTask() {
    currentTask.value = null
  }

  return {
    // State
    tasks,
    currentTask,
    filters,
    pagination,
    loading,
    error,
    // Getters
    filteredTasks,
    tasksByStatus,
    totalPages,
    // Actions
    fetchTasks,
    fetchTask,
    createTask,
    updateTask,
    deleteTask,
    assignTask,
    completeTask,
    addComment,
    fetchSubtasks,
    createSubtask,
    toggleSubtask,
    setFilters,
    setPage,
    clearCurrentTask
  }
})
