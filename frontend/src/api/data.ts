import client from './client'
import type { InputData } from '@/types/data'

export const dataAPI = {
  // 获取数据列表
  getList: (params: {
    dataset_id: string
    page: number
    page_size: number
    status: string
    search?: string
  }) => {
    const { dataset_id, ...rest } = params
    return client.get(`/datasets/${dataset_id}/data`, { params: rest })
  },
  
  // 获取数据详情
  getDetail: (dataset_id: string, data_id: string) => 
    client.get<any, InputData>(`/datasets/${dataset_id}/data/${data_id}`),
  
  // 获取相邻数据ID
  getNeighbors: (dataset_id: string, data_id: string) =>
    client.get<any, { prev_id: string | null; next_id: string | null }>(`/datasets/${dataset_id}/data/${data_id}/neighbors`)
}

