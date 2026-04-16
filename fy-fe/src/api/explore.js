import { http } from '@/api/http'

export async function listProjects(params = {}) {
  const { data } = await http.get('/explore/projects', { params })
  return data
}

export async function getProjectDetail(projectId, userId) {
  const { data } = await http.get(`/explore/${projectId}`, { params: { user_id: userId } })
  return data
}

export async function getProjectAssociations(projectId) {
  const { data } = await http.get(`/explore/${projectId}/associations`)
  return data
}

export async function getProjectStories(projectId) {
  const { data } = await http.get(`/explore/${projectId}/stories`)
  return data
}

export async function postProjectView(projectId, userId) {
  const { data } = await http.post(`/explore/${projectId}/view`, { user_id: userId })
  return data
}

