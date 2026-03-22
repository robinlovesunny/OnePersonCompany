import api from './index'

export const getTasks = (params) => api.get('/tasks', { params })
export const getTask = (id) => api.get(`/tasks/${id}`)
export const createTask = (data) => api.post('/tasks', data)
export const updateTask = (id, data) => api.put(`/tasks/${id}`, data)
export const deleteTask = (id) => api.delete(`/tasks/${id}`)
export const assignTask = (id, data) => api.post(`/tasks/${id}/assign`, data)
export const completeTask = (id) => api.post(`/tasks/${id}/complete`)
export const addComment = (id, data) => api.post(`/tasks/${id}/comments`, data)
export const getSubtasks = (id) => api.get(`/tasks/${id}/subtasks`)
export const createSubtask = (id, data) => api.post(`/tasks/${id}/subtasks`, data)
export const updateSubtask = (taskId, subtaskId, data) => api.put(`/tasks/${taskId}/subtasks/${subtaskId}`, data)
