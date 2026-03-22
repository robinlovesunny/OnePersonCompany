import api from './index'

export const getDepartments = () => api.get('/departments')
export const getDepartmentDetail = (id) => api.get(`/departments/${id}`)
export const getDepartmentStats = (id) => api.get(`/departments/${id}/stats`)
export const getDepartmentMessages = (id, params) => api.get(`/departments/${id}/messages`, { params })
