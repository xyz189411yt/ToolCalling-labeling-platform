import { Tool, ChatMessage, Mention, Intent } from './common'
import { AnnotationStep } from './annotation'

export interface InputData {
  id: string
  dataset_id: string
  trace_id: string
  task: string
  tools: Tool[]
  chat_history: ChatMessage[]
  mentions: Mention[]
  default_args: Record<string, any>
  reference_results?: AnnotationStep[]
  intent?: Intent[]
  create_date: string
  create_weekday: string
  group_name: string
  annotation_status: 'unlabeled' | 'draft' | 'pending' | 'annotated'
  annotation?: AnnotationStep[]
  annotator?: string
}

export interface DataListItem {
  id: string
  trace_id: string
  task: string
  chat_history: ChatMessage[]
  intent: Intent[]
  tools: Tool[]
  annotation_status: string
  annotator?: string
  annotated_at?: string
}

