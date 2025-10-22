import client from './client'
import type { Dataset, DatasetCreate } from '@/types/dataset'

export const datasetAPI = {
  // 获取所有数据集
  getAll: () => client.get<any, Dataset[]>('/datasets'),
  
  // 创建数据集
  create: (data: DatasetCreate) => client.post('/datasets', data),
  
  // 删除数据集
  delete: (id: string) => client.delete(`/datasets/${id}`),
  
  // 导出数据集
  export: (id: string) => client.get(`/datasets/${id}/export`)
}

