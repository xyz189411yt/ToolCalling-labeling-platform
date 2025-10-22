export interface ChatMessage {
  content: string
  metadata?: Record<string, any> | null
  role: 'user' | 'assistant'
  turn_id?: number | null
  thinking?: string | null
}

export interface Mention {
  type: string
  name: string
  content: string[] | string
  role: string
  turn_id?: number | null
}

export interface Property {
  description?: string | null
  type?: string | null
  anyOf?: Property[] | null
  properties?: Record<string, Property> | null
  items?: Property | null
  enum?: string[] | null
  required?: string[] | null
}

export interface Tool {
  name: string
  description?: string | null
  input_schema?: Property | null
}

export interface Intent {
  name: string
  description?: string | null
}