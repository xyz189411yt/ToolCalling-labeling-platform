export interface ToolCalling {
  name: string
  arguments: Record<string, any>
  id?: string | null
  fallback?: string | null
}

export interface AnnotationStep {
  step: number
  tools: ToolCalling[]
}

export interface AnnotationSubmit {
  annotation: AnnotationStep[]
  status: 'draft' | 'annotated' | 'pending' | 'unlabeled'
  annotator: string
}

