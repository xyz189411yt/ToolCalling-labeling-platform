import client from './client'
import type { AnnotationSubmit } from '@/types/annotation'

export const annotationAPI = {
  // 保存标注
  save: (dataset_id: string, data_id: string, data: AnnotationSubmit) =>
    client.post(`/datasets/${dataset_id}/data/${data_id}/annotate`, data),
  
  // 获取标注
  get: (dataset_id: string, data_id: string) =>
    client.get(`/datasets/${dataset_id}/data/${data_id}/annotation`)
}

