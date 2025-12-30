<script setup lang="ts">
import { computed } from 'vue'
import { Download, RotateCcw, CheckCircle, Tag, TrendingUp, Sparkles } from 'lucide-vue-next'
import { Button } from '~/components/ui/button'
import { Badge } from '~/components/ui/badge'
import { Progress } from '~/components/ui/progress'
import { useJobStore } from '~/stores/job'

const store = useJobStore()

const sortedResults = computed(() => {
  return [...store.results].sort((a, b) => b.confidence - a.confidence)
})

const averageConfidence = computed(() => {
  if (store.results.length === 0) return 0
  const sum = store.results.reduce((acc, r) => acc + r.confidence, 0)
  return Math.round((sum / store.results.length) * 100)
})

const uniqueLabels = computed(() => {
  return [...new Set(store.results.map((r) => r.label))]
})

function getConfidenceColor(confidence: number): string {
  if (confidence >= 0.8) return 'success'
  if (confidence >= 0.5) return 'warning'
  return 'destructive'
}

function downloadCSV() {
  if (store.results.length === 0) return

  const headers = ['image_id', 'filename', 'label', 'confidence', 'width', 'height']
  const rows = store.results.map((r) =>
    [r.image_id, r.filename, r.label, r.confidence, r.width, r.height].join(',')
  )
  const csv = [headers.join(','), ...rows].join('\n')

  const blob = new Blob([csv], { type: 'text/csv' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `labels-${store.jobId || 'export'}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

function startOver() {
  store.reset()
}
</script>

<template>
  <div class="space-y-6 animate-fade-in">
    <!-- Summary Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4 animate-stagger">
      <div class="p-5 rounded-xl border border-primary/20 bg-gradient-to-br from-card to-primary/5 hover-lift">
        <div class="flex items-center gap-2 mb-2">
          <div class="p-2 rounded-lg bg-green-500/10">
            <CheckCircle class="h-4 w-4 text-green-600" />
          </div>
          <span class="text-sm text-muted-foreground">Images Processed</span>
        </div>
        <p class="text-3xl font-bold text-primary">{{ store.results.length }}</p>
      </div>

      <div class="p-5 rounded-xl border border-primary/20 bg-gradient-to-br from-card to-primary/5 hover-lift">
        <div class="flex items-center gap-2 mb-2">
          <div class="p-2 rounded-lg bg-primary/10">
            <Tag class="h-4 w-4 text-primary" />
          </div>
          <span class="text-sm text-muted-foreground">Unique Labels</span>
        </div>
        <p class="text-3xl font-bold text-primary">{{ uniqueLabels.length }}</p>
        <div class="flex flex-wrap gap-1 mt-3">
          <Badge
            v-for="label in uniqueLabels.slice(0, 3)"
            :key="label"
            variant="secondary"
            class="text-xs animate-scale-in"
          >
            {{ label }}
          </Badge>
          <Badge v-if="uniqueLabels.length > 3" variant="outline" class="text-xs">
            +{{ uniqueLabels.length - 3 }}
          </Badge>
        </div>
      </div>

      <div class="p-5 rounded-xl border border-primary/20 bg-gradient-to-br from-card to-primary/5 hover-lift">
        <div class="flex items-center gap-2 mb-2">
          <div class="p-2 rounded-lg bg-primary/10">
            <TrendingUp class="h-4 w-4 text-primary" />
          </div>
          <span class="text-sm text-muted-foreground">Avg. Confidence</span>
        </div>
        <p class="text-3xl font-bold text-primary">{{ averageConfidence }}%</p>
        <div class="mt-3">
          <div class="h-2 bg-secondary rounded-full overflow-hidden">
            <div
              class="h-full bg-gradient-to-r from-primary to-green-400 rounded-full transition-all duration-1000"
              :style="{ width: `${averageConfidence}%` }"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Results Table -->
    <div class="rounded-xl border border-primary/10 overflow-hidden shadow-lg animate-fade-in-up" style="animation-delay: 0.2s;">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-primary/5">
            <tr>
              <th class="text-left p-4 text-sm font-semibold text-primary">Filename</th>
              <th class="text-left p-4 text-sm font-semibold text-primary">Label</th>
              <th class="text-left p-4 text-sm font-semibold text-primary">Confidence</th>
              <th class="text-left p-4 text-sm font-semibold text-primary hidden sm:table-cell">Dimensions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-primary/10">
            <tr
              v-for="(result, index) in sortedResults"
              :key="result.image_id"
              class="hover:bg-primary/5 transition-all duration-200 animate-fade-in-up"
              :style="{ animationDelay: `${0.3 + index * 0.05}s` }"
            >
              <td class="p-4">
                <span class="text-sm font-medium truncate block max-w-[200px]">
                  {{ result.filename }}
                </span>
              </td>
              <td class="p-4">
                <Badge variant="secondary" class="font-medium">
                  <Sparkles class="h-3 w-3 mr-1" />
                  {{ result.label }}
                </Badge>
              </td>
              <td class="p-4">
                <div class="flex items-center gap-3">
                  <div class="w-20 h-2 bg-secondary rounded-full overflow-hidden">
                    <div
                      class="h-full rounded-full transition-all duration-500"
                      :class="{
                        'bg-gradient-to-r from-green-400 to-green-500': result.confidence >= 0.8,
                        'bg-gradient-to-r from-yellow-400 to-yellow-500': result.confidence >= 0.5 && result.confidence < 0.8,
                        'bg-gradient-to-r from-red-400 to-red-500': result.confidence < 0.5,
                      }"
                      :style="{ width: `${result.confidence * 100}%` }"
                    />
                  </div>
                  <Badge :variant="getConfidenceColor(result.confidence) as any" class="text-xs font-bold min-w-[48px] justify-center">
                    {{ Math.round(result.confidence * 100) }}%
                  </Badge>
                </div>
              </td>
              <td class="p-4 hidden sm:table-cell">
                <span class="text-sm text-muted-foreground font-mono">
                  {{ result.width }} x {{ result.height }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Actions -->
    <div class="flex flex-col sm:flex-row gap-4 justify-center animate-fade-in-up" style="animation-delay: 0.5s;">
      <Button
        variant="outline"
        size="lg"
        class="press-effect group"
        @click="downloadCSV"
      >
        <Download class="h-5 w-5 mr-2 transition-transform group-hover:-translate-y-0.5" />
        Download CSV
      </Button>
      <Button
        variant="outline"
        size="lg"
        class="press-effect group"
        @click="startOver"
      >
        <RotateCcw class="h-5 w-5 mr-2 transition-transform group-hover:rotate-[-30deg]" />
        Label More Images
      </Button>
    </div>
  </div>
</template>
