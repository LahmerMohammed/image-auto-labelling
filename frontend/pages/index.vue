<script setup lang="ts">
import { ref } from 'vue'
import { Loader2, ArrowRight, ArrowLeft, Play, Leaf, Sparkles, AlertCircle, WifiOff, ServerCrash, RefreshCw } from 'lucide-vue-next'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '~/components/ui/card'
import { Button } from '~/components/ui/button'
import StepIndicator from '~/components/StepIndicator.vue'
import ImageUploader from '~/components/ImageUploader.vue'
import JobStatus from '~/components/JobStatus.vue'
import ResultsTable from '~/components/ResultsTable.vue'
import { useJobStore } from '~/stores/job'
import { useJobApi, ApiError } from '~/composables/useJobApi'

const store = useJobStore()
const api = useJobApi()

// Error state with more details
const errorCode = ref<string | null>(null)

function getErrorIcon(code: string | null) {
  switch (code) {
    case 'CONNECTION_ERROR':
      return WifiOff
    case 'SERVER_ERROR':
    case 'BAD_GATEWAY':
    case 'SERVICE_UNAVAILABLE':
    case 'GATEWAY_TIMEOUT':
      return ServerCrash
    default:
      return AlertCircle
  }
}

function getErrorSuggestion(code: string | null): string | null {
  switch (code) {
    case 'CONNECTION_ERROR':
      return 'Run "python run.py" in the backend folder to start the server.'
    case 'SERVER_ERROR':
      return 'Check the backend logs for more details about the error.'
    case 'BAD_GATEWAY':
    case 'SERVICE_UNAVAILABLE':
      return 'The server might be restarting. Please wait a moment and try again.'
    case 'GATEWAY_TIMEOUT':
      return 'The request took too long. Try with fewer images or check server load.'
    case 'RATE_LIMITED':
      return 'You\'re sending too many requests. Please wait a moment.'
    default:
      return null
  }
}

async function handleStartProcessing() {
  if (!store.hasImages) return

  try {
    store.setLoading(true)
    store.setError(null)
    errorCode.value = null

    // Step 1: Create job and upload images
    const files = store.images.map((img) => img.file)
    const createResponse = await api.createJob(files)

    store.setJobId(createResponse.job_id)
    store.setStatus(createResponse.status)

    // Step 2: Run the job
    const runResponse = await api.runJob(createResponse.job_id)
    store.setStatus(runResponse.status)

    // Move to processing step
    store.nextStep()
  } catch (error) {
    if (error instanceof ApiError) {
      store.setError(error.message)
      errorCode.value = error.code
    } else if (error instanceof Error) {
      store.setError(error.message)
      errorCode.value = 'UNKNOWN_ERROR'
    } else {
      store.setError('An unexpected error occurred')
      errorCode.value = 'UNKNOWN_ERROR'
    }
  } finally {
    store.setLoading(false)
  }
}

function handleRetry() {
  store.setError(null)
  errorCode.value = null
}

function handlePrevStep() {
  if (store.currentStep === 'review') {
    store.setError(null)
    errorCode.value = null
    store.prevStep()
  }
}

function handleNextStep() {
  if (store.currentStep === 'upload' && store.hasImages) {
    store.nextStep()
  }
}
</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-background via-background to-primary/5">
    <!-- Header -->
    <header class="border-b bg-background/80 backdrop-blur-sm sticky top-0 z-50">
      <div class="container mx-auto px-4 py-4">
        <div class="flex items-center gap-3">
          <div class="p-2 rounded-xl bg-primary shadow-lg shadow-primary/30">
            <Leaf class="h-6 w-6 text-primary-foreground" />
          </div>
          <div>
            <h1 class="text-xl font-bold bg-gradient-to-r from-primary to-green-400 bg-clip-text text-transparent">
              Image Auto-Labelling
            </h1>
            <p class="text-sm text-muted-foreground">AI-powered image classification</p>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="container mx-auto px-4 py-8">
      <Card class="max-w-4xl mx-auto shadow-xl border-primary/10 animate-fade-in-up">
        <CardHeader class="border-b border-primary/10">
          <StepIndicator :current-step="store.currentStep" />
        </CardHeader>

        <CardContent class="p-6">
          <!-- Step 1: Upload -->
          <Transition
            enter-active-class="animate-fade-in-up"
            leave-active-class="animate-fade-in"
            mode="out-in"
          >
            <div v-if="store.currentStep === 'upload'" key="upload">
              <div class="mb-6">
                <CardTitle class="mb-2 flex items-center gap-2">
                  <Sparkles class="h-5 w-5 text-primary" />
                  Upload Images
                </CardTitle>
                <CardDescription>
                  Select the images you want to label. You can upload multiple images at once.
                </CardDescription>
              </div>

              <ImageUploader />

              <div class="flex justify-end mt-6">
                <Button
                  variant="outline"
                  size="lg"
                  :disabled="!store.hasImages"
                  class="press-effect group"
                  @click="handleNextStep"
                >
                  Continue
                  <ArrowRight class="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
                </Button>
              </div>
            </div>

            <!-- Step 2: Review -->
            <div v-else-if="store.currentStep === 'review'" key="review">
              <div class="mb-6">
                <CardTitle class="mb-2 flex items-center gap-2">
                  <Sparkles class="h-5 w-5 text-primary" />
                  Review Selection
                </CardTitle>
                <CardDescription>
                  Review your selected images before processing. The AI will analyze each image
                  and generate a label with confidence score.
                </CardDescription>
              </div>

              <!-- Preview Grid -->
              <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4 mb-6 animate-stagger">
                <div
                  v-for="image in store.images"
                  :key="image.id"
                  class="aspect-square rounded-xl overflow-hidden border border-primary/20 bg-muted shadow-md hover-lift"
                >
                  <img
                    :src="image.preview"
                    :alt="image.name"
                    class="w-full h-full object-cover transition-transform duration-300 hover:scale-105"
                  />
                </div>
              </div>

              <div class="p-4 rounded-xl bg-primary/5 border border-primary/20 mb-6 animate-fade-in">
                <p class="text-sm">
                  <span class="text-primary font-bold">{{ store.imageCount }}</span> image(s) will be processed using
                  AI-powered labeling. This typically takes a few seconds per image.
                </p>
              </div>

              <!-- Error Display -->
              <div
                v-if="store.error"
                class="p-4 rounded-xl bg-destructive/10 mb-6 animate-fade-in-up border border-destructive/20"
              >
                <div class="flex items-start gap-3">
                  <div class="p-2 rounded-lg bg-destructive/20 shrink-0">
                    <component :is="getErrorIcon(errorCode)" class="h-5 w-5 text-destructive" />
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="font-medium text-destructive">{{ store.error }}</p>
                    <p v-if="getErrorSuggestion(errorCode)" class="text-sm text-muted-foreground mt-1">
                      {{ getErrorSuggestion(errorCode) }}
                    </p>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    class="shrink-0 text-destructive hover:text-destructive hover:bg-destructive/10"
                    @click="handleRetry"
                  >
                    <RefreshCw class="h-4 w-4 mr-1" />
                    Dismiss
                  </Button>
                </div>
              </div>

              <div class="flex justify-between">
                <Button
                  variant="outline"
                  size="lg"
                  class="press-effect group"
                  @click="handlePrevStep"
                >
                  <ArrowLeft class="mr-2 h-4 w-4 transition-transform group-hover:-translate-x-1" />
                  Back
                </Button>
                <Button
                  variant="outline"
                  size="lg"
                  :disabled="store.isLoading"
                  class="press-effect"
                  @click="handleStartProcessing"
                >
                  <Loader2 v-if="store.isLoading" class="mr-2 h-4 w-4 animate-spin" />
                  <Play v-else class="mr-2 h-4 w-4" />
                  Start Processing
                </Button>
              </div>
            </div>

            <!-- Step 3: Processing -->
            <div v-else-if="store.currentStep === 'processing'" key="processing">
              <JobStatus />
            </div>

            <!-- Step 4: Results -->
            <div v-else-if="store.currentStep === 'results'" key="results">
              <div class="mb-6">
                <CardTitle class="mb-2 flex items-center gap-2">
                  <Sparkles class="h-5 w-5 text-primary" />
                  Labeling Results
                </CardTitle>
                <CardDescription>
                  Here are the AI-generated labels for your images. You can download the results as CSV.
                </CardDescription>
              </div>

              <ResultsTable />
            </div>
          </Transition>
        </CardContent>
      </Card>
    </main>

    <!-- Footer -->
    <footer class="border-t mt-auto bg-background/80 backdrop-blur-sm">
      <div class="container mx-auto px-4 py-4">
        <p class="text-center text-sm text-muted-foreground">
          Powered by <span class="text-primary font-medium">Ollama AI</span> | Image Auto-Labelling v1.0
        </p>
      </div>
    </footer>
  </div>
</template>
