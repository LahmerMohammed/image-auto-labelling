import { defineStore } from 'pinia'
import type { JobStatus, ImageFile, LabelResult, WizardStep } from '~/types'

interface JobState {
  currentStep: WizardStep
  images: ImageFile[]
  jobId: string | null
  status: JobStatus | null
  error: string | null
  results: LabelResult[]
  isLoading: boolean
  uploadProgress: number
}

export const useJobStore = defineStore('job', {
  state: (): JobState => ({
    currentStep: 'upload',
    images: [],
    jobId: null,
    status: null,
    error: null,
    results: [],
    isLoading: false,
    uploadProgress: 0,
  }),

  getters: {
    hasImages: (state) => state.images.length > 0,
    imageCount: (state) => state.images.length,
    isProcessing: (state) => state.status === 'queued' || state.status === 'running',
    isCompleted: (state) => state.status === 'completed',
    isFailed: (state) => state.status === 'failed' || state.status === 'canceled',
    canProceed: (state) => {
      switch (state.currentStep) {
        case 'upload':
          return state.images.length > 0
        case 'review':
          return state.images.length > 0
        case 'processing':
          return state.status === 'completed'
        case 'results':
          return true
        default:
          return false
      }
    },
  },

  actions: {
    addImages(files: File[]) {
      const newImages: ImageFile[] = files.map((file) => ({
        id: crypto.randomUUID(),
        file,
        preview: URL.createObjectURL(file),
        name: file.name,
        size: file.size,
      }))
      this.images.push(...newImages)
    },

    removeImage(id: string) {
      const index = this.images.findIndex((img) => img.id === id)
      if (index !== -1) {
        URL.revokeObjectURL(this.images[index].preview)
        this.images.splice(index, 1)
      }
    },

    clearImages() {
      this.images.forEach((img) => URL.revokeObjectURL(img.preview))
      this.images = []
    },

    setStep(step: WizardStep) {
      this.currentStep = step
    },

    nextStep() {
      const steps: WizardStep[] = ['upload', 'review', 'processing', 'results']
      const currentIndex = steps.indexOf(this.currentStep)
      if (currentIndex < steps.length - 1) {
        this.currentStep = steps[currentIndex + 1]
      }
    },

    prevStep() {
      const steps: WizardStep[] = ['upload', 'review', 'processing', 'results']
      const currentIndex = steps.indexOf(this.currentStep)
      if (currentIndex > 0) {
        this.currentStep = steps[currentIndex - 1]
      }
    },

    setJobId(id: string) {
      this.jobId = id
    },

    setStatus(status: JobStatus) {
      this.status = status
    },

    setError(error: string | null) {
      this.error = error
    },

    setResults(results: LabelResult[]) {
      this.results = results
    },

    setLoading(loading: boolean) {
      this.isLoading = loading
    },

    setUploadProgress(progress: number) {
      this.uploadProgress = progress
    },

    reset() {
      this.clearImages()
      this.currentStep = 'upload'
      this.jobId = null
      this.status = null
      this.error = null
      this.results = []
      this.isLoading = false
      this.uploadProgress = 0
    },
  },
})
