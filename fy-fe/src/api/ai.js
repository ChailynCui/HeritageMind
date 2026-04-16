import { http } from '@/api/http'

export async function aiGenerate(payload) {
  const { data } = await http.post('/ai/generate', payload)
  return data
}

export async function saveGeneratedContents(payload) {
  const { data } = await http.post('/ai/generated-contents', payload)
  return data
}

export async function aiChat(payload) {
  const { data } = await http.post('/ai/chat', payload)
  return data
}

// TODO: 后续如新增 AI 生成历史/收藏等接口，可在此文件延续同一风格集中管理

