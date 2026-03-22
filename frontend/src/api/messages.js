import api from './index'

export const getMessages = (params) => api.get('/messages', { params })
