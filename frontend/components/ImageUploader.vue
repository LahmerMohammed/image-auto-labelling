<script setup lang="ts">
import { ref } from 'vue'
import { Upload, X, ImageIcon, Sparkles } from 'lucide-vue-next'
import { Button } from '~/components/ui/button'
import { useJobStore } from '~/stores/job'

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp']
const MAX_SIZE = 50 * 1024 * 1024 // 50MB

const store = useJobStore()
const isDragging = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)
const errorMessage = ref<string | null>(null)

function validateFiles(files: FileList | File[]): File[] {
  const validFiles: File[] = []
  errorMessage.value = null

  for (const file of files) {
    if (!ALLOWED_TYPES.includes(file.type)) {
      errorMessage.value = `Invalid file type: ${file.name}. Only JPG, PNG, and WebP are allowed.`
      continue
    }
    if (file.size > MAX_SIZE) {
      errorMessage.value = `File too large: ${file.name}. Maximum size is 50MB.`
      continue
    }
    validFiles.push(file)
  }

  return validFiles
}

function handleDrop(e: DragEvent) {
  isDragging.value = false
  const files = e.dataTransfer?.files
  if (files) {
    const validFiles = validateFiles(files)
    if (validFiles.length > 0) {
      store.addImages(validFiles)
    }
  }
}

function handleDragOver(e: DragEvent) {
  e.preventDefault()
  isDragging.value = true
}

function handleDragLeave() {
  isDragging.value = false
}

function handleFileSelect(e: Event) {
  const target = e.target as HTMLInputElement
  const files = target.files
  if (files) {
    const validFiles = validateFiles(files)
    if (validFiles.length > 0) {
      store.addImages(validFiles)
    }
  }
  // Reset input so same file can be selected again
  target.value = ''
}

function openFilePicker() {
  fileInput.value?.click()
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}
</script>

<template>
  <div class="space-y-4 animate-fade-in">
    <!-- Drop Zone -->
    <div
      class="border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300"
      :class="[
        isDragging
          ? 'border-primary bg-primary/10 scale-[1.02] shadow-lg shadow-primary/20'
          : 'border-muted-foreground/25 hover:border-primary/50 hover:bg-primary/5',
      ]"
      @drop.prevent="handleDrop"
      @dragover="handleDragOver"
      @dragleave="handleDragLeave"
      @click="openFilePicker"
    >
      <input
        ref="fileInput"
        type="file"
        multiple
        accept=".jpg,.jpeg,.png,.webp"
        class="hidden"
        @change="handleFileSelect"
      />

      <div class="flex flex-col items-center gap-4">
        <div
          class="p-4 rounded-full bg-primary/10 transition-all duration-300"
          :class="isDragging ? 'scale-110 bg-primary/20' : ''"
        >
          <Upload
            class="h-8 w-8 text-primary transition-transform duration-300"
            :class="isDragging ? 'scale-110' : ''"
          />
        </div>
        <div>
          <p class="text-lg font-medium">Drop images here or click to browse</p>
          <p class="text-sm text-muted-foreground mt-1">
            Supports JPG, PNG, WebP (max 50MB each)
          </p>
        </div>
        <Button
          variant="secondary"
          type="button"
          class="press-effect hover-lift"
          @click.stop="openFilePicker"
        >
          <Sparkles class="mr-2 h-4 w-4" />
          Select Files
        </Button>
      </div>
    </div>

    <!-- Error Message -->
    <div
      v-if="errorMessage"
      class="p-3 rounded-lg bg-destructive/10 text-destructive text-sm animate-fade-in-up"
    >
      {{ errorMessage }}
    </div>

    <!-- Image Preview Grid -->
    <div v-if="store.hasImages" class="space-y-3 animate-fade-in-up">
      <div class="flex items-center justify-between">
        <p class="text-sm font-medium">
          <span class="text-primary font-bold">{{ store.imageCount }}</span> image(s) selected
        </p>
        <Button
          variant="ghost"
          size="sm"
          class="text-muted-foreground hover:text-destructive press-effect"
          @click="store.clearImages"
        >
          Clear all
        </Button>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3 animate-stagger">
        <div
          v-for="image in store.images"
          :key="image.id"
          class="relative group aspect-square rounded-xl overflow-hidden border bg-muted hover-lift"
        >
          <img
            :src="image.preview"
            :alt="image.name"
            class="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105"
          />
          <div class="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-all duration-200 flex items-center justify-center">
            <Button
              variant="destructive"
              size="icon"
              class="h-8 w-8 scale-90 group-hover:scale-100 transition-transform duration-200 press-effect"
              @click="store.removeImage(image.id)"
            >
              <X class="h-4 w-4" />
            </Button>
          </div>
          <div class="absolute bottom-0 left-0 right-0 p-2 bg-gradient-to-t from-black/80 to-transparent">
            <p class="text-xs text-white truncate font-medium">{{ image.name }}</p>
            <p class="text-xs text-white/70">{{ formatSize(image.size) }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="flex flex-col items-center py-8 text-muted-foreground animate-fade-in">
      <ImageIcon class="h-12 w-12 mb-2 opacity-50" />
      <p class="text-sm">No images selected yet</p>
    </div>
  </div>
</template>
