import axios from 'axios'

const api = axios.create({
  baseURL: '/guide/api',
  timeout: 10000,
})

export const getHotCities = () => api.get('/cities/hot')
export const getCities = () => api.get('/cities/')
export const getAttractions = (cityId) => api.get('/attractions/', { params: { city_id: cityId } })
export const searchGuides = (params) => api.get('/guides/search', { params })
export const getGuide = (id) => api.get(`/guides/${id}`)
export const getPitfallGuides = () => api.get('/guides/pitfalls')
