import api from './index'

export const getAgent = (id) => api.get(`/agents/${id}`)
export const chatWithAgent = (id, data) => api.post(`/agents/${id}/chat`, data)
export const getAgentMemory = (id, params) => api.get(`/agents/${id}/memory`, { params })
