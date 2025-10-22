export interface Dataset {
  id: string
  name: string
  description?: string
  total_count: number
  annotated_count: number
  created_at: string
}

export interface DatasetCreate {
  name: string
  description?: string
  data: any[]
}

export interface DatasetListItem {
  id: string
  name: string
  description?: string
  total_count: number
  annotated_count: number
  created_at: string
}

