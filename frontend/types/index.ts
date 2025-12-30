export type JobStatus = 'created' | 'queued' | 'running' | 'completed' | 'failed' | 'canceled'

export interface JobCreateResponse {
  job_id: string
  status: JobStatus
  uploaded: number
  errors: string[]
}

export interface JobStatusResponse {
  job_id: string
  status: JobStatus
  error?: string
}

export interface ImageFile {
  id: string
  file: File
  preview: string
  name: string
  size: number
}

export interface LabelResult {
  image_id: string
  filename: string
  label: string
  confidence: number
  width: number
  height: number
}

export type WizardStep = 'upload' | 'review' | 'processing' | 'results'
