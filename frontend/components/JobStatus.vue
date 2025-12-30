<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { Loader2, CheckCircle, XCircle, Clock, Sparkles, RotateCcw, Home } from 'lucide-vue-next'
import { Button } from '~/components/ui/button'
import { Progress } from '~/components/ui/progress'
import { Badge } from '~/components/ui/badge'
import { useJobStore } from '~/stores/job'
import { useJobApi } from '~/composables/useJobApi'

const store = useJobStore()
const api = useJobApi()

const pollingInterval = ref<ReturnType<typeof setInterval> | null>(null)
const elapsedTime = ref(0)
const startTime = ref<number | null>(null)

const statusConfig = computed(() => {
  switch (store.status) {
    case 'created':
      return { icon: Clock, color: 'secondary', text: 'Created' }
    case 'queued':
      return { icon: Clock, color: 'warning', text: 'Queued' }
    case 'running':
      return { icon: Loader2, color: 'default', text: 'Processing' }
    case 'completed':
      return { icon: CheckCircle, color: 'success', text: 'Completed' }
    case 'failed':
      return { icon: XCircle, color: 'destructive', text: 'Failed' }
    case 'canceled':
      return { icon: XCircle, color: 'secondary', text: 'Canceled' }
    default:
      return { icon: Clock, color: 'secondary', text: 'Unknown' }
  }
})

const formattedTime = computed(() => {
  const minutes = Math.floor(elapsedTime.value / 60)
  const seconds = elapsedTime.value % 60
  return `${minutes}:${seconds.toString().padStart(2, '0')}`
})

async function pollStatus() {
  if (!store.jobId) return

  try {
    const { status, csv } = await api.getJobStatus(store.jobId)
    store.setStatus(status.status)

    if (status.error) {
      store.setError(status.error)
    }

    if (csv) {
      const results = api.parseCSV(csv)
      store.setResults(results)
      store.nextStep()
      stopPolling()
    }

    if (status.status === 'failed' || status.status === 'canceled') {
      store.setError(status.error || 'Job was canceled or failed')
      stopPolling()
    }
  } catch (error) {
    console.error('Failed to poll status:', error)
  }
}

function startPolling() {
  if (pollingInterval.value) return

  startTime.value = Date.now()
  pollStatus() // Initial poll

  pollingInterval.value = setInterval(() => {
    elapsedTime.value = Math.floor((Date.now() - (startTime.value || Date.now())) / 1000)
    pollStatus()
  }, 2000) // Poll every 2 seconds
}

function stopPolling() {
  if (pollingInterval.value) {
    clearInterval(pollingInterval.value)
    pollingInterval.value = null
  }
}

async function handleCancel() {
  if (!store.jobId) return

  try {
    store.setLoading(true)
    await api.cancelJob(store.jobId)
    store.setStatus('canceled')
    store.setError('Canceled by user')
    stopPolling()
  } catch (error) {
    console.error('Failed to cancel:', error)
  } finally {
    store.setLoading(false)
  }
}

function handleRetry() {
  store.setError(null)
  store.setStep('review')
}

onMounted(() => {
  if (store.isProcessing) {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})

watch(() => store.status, (newStatus) => {
  if (newStatus === 'queued' || newStatus === 'running') {
    startPolling()
  }
})
</script>

<template>
  <div class="flex flex-col items-center justify-center py-12 animate-fade-in">
    <!-- Status Icon -->
    <div class="relative mb-6">
      <!-- Animated rings for processing -->
      <div
        v-if="store.isProcessing"
        class="absolute inset-0 rounded-full animate-ping bg-primary/20"
        style="animation-duration: 2s;"
      />
      <div
        v-if="store.isProcessing"
        class="absolute inset-0 rounded-full animate-pulse bg-primary/10"
      />

      <div
        class="relative h-28 w-28 rounded-full flex items-center justify-center transition-all duration-500"
        :class="{
          'bg-muted': store.status === 'queued',
          'bg-primary/10 shadow-lg shadow-primary/30': store.status === 'running',
          'bg-green-100 shadow-lg shadow-green-500/30 animate-bounce-soft': store.status === 'completed',
          'bg-destructive/10': store.status === 'failed' || store.status === 'canceled',
        }"
      >
        <component
          :is="statusConfig.icon"
          class="h-14 w-14 transition-all duration-300"
          :class="{
            'text-muted-foreground': store.status === 'queued',
            'text-primary animate-spin': store.status === 'running',
            'text-green-600': store.status === 'completed',
            'text-destructive': store.status === 'failed' || store.status === 'canceled',
          }"
        />
      </div>
    </div>

    <!-- Status Badge -->
    <Badge
      :variant="statusConfig.color as any"
      class="mb-4 animate-fade-in-up px-4 py-1"
    >
      <Sparkles v-if="store.isProcessing" class="h-3 w-3 mr-1 animate-pulse" />
      {{ statusConfig.text }}
    </Badge>

    <!-- Status Message -->
    <h3 class="text-2xl font-bold mb-2 animate-fade-in-up" style="animation-delay: 0.1s;">
      <template v-if="store.status === 'queued'">
        Job Queued
      </template>
      <template v-else-if="store.status === 'running'">
        <span class="bg-gradient-to-r from-primary to-green-400 bg-clip-text text-transparent">
          Processing Images...
        </span>
      </template>
      <template v-else-if="store.status === 'completed'">
        <span class="text-green-600">Processing Complete!</span>
      </template>
      <template v-else-if="store.status === 'failed' || store.status === 'canceled'">
        <span class="text-destructive">Processing Stopped</span>
      </template>
    </h3>

    <p class="text-muted-foreground text-center max-w-md mb-6 animate-fade-in-up" style="animation-delay: 0.2s;">
      <template v-if="store.status === 'queued'">
        Your job is in the queue and will start processing shortly.
      </template>
      <template v-else-if="store.status === 'running'">
        AI is analyzing <span class="text-primary font-semibold">{{ store.imageCount }}</span> image(s). This may take a moment...
      </template>
      <template v-else-if="store.status === 'completed'">
        All images have been labeled successfully.
      </template>
      <template v-else-if="store.error">
        {{ store.error }}
      </template>
    </p>

    <!-- Progress Bar (for running state) -->
    <div v-if="store.isProcessing" class="w-full max-w-md mb-6 animate-fade-in-up" style="animation-delay: 0.3s;">
      <div class="relative h-3 bg-secondary rounded-full overflow-hidden">
        <div class="absolute inset-0 bg-gradient-to-r from-primary via-green-400 to-primary bg-[length:200%_100%] animate-shimmer rounded-full" />
      </div>
      <div class="flex justify-between items-center mt-3">
        <p class="text-sm text-muted-foreground">
          Processing...
        </p>
        <p class="text-sm font-mono text-primary font-semibold">
          {{ formattedTime }}
        </p>
      </div>
    </div>

    <!-- Actions -->
    <div class="flex gap-3 animate-fade-in-up" style="animation-delay: 0.4s;">
      <Button
        v-if="store.isProcessing"
        variant="outline"
        :disabled="store.isLoading"
        class="press-effect"
        @click="handleCancel"
      >
        <Loader2 v-if="store.isLoading" class="h-4 w-4 mr-2 animate-spin" />
        <XCircle v-else class="h-4 w-4 mr-2" />
        Cancel
      </Button>

      <Button
        v-if="store.isFailed"
        variant="outline"
        class="press-effect"
        @click="handleRetry"
      >
        <RotateCcw class="h-4 w-4 mr-2" />
        Try Again
      </Button>

      <Button
        v-if="store.isFailed"
        class="press-effect"
        @click="store.reset()"
      >
        <Home class="h-4 w-4 mr-2" />
        Start Over
      </Button>
    </div>
  </div>
</template>
