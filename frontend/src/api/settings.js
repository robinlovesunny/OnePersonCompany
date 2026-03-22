import api from './index'

export const getLLMConfig = () => api.get('/settings/llm')
export const updateLLMConfig = (data) => api.put('/settings/llm', data)
export const getDepartmentLLMConfig = (deptId) => api.get(`/settings/llm/${deptId}`)
export const updateDepartmentLLMConfig = (deptId, data) => api.put(`/settings/llm/${deptId}`, data)
export const getAvailableModels = () => api.get('/settings/models')
