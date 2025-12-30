<script setup lang="ts">
import { Check, Upload, Eye, Cpu, Download } from 'lucide-vue-next'
import type { WizardStep } from '~/types'
import { cn } from '~/lib/utils'

interface Step {
  id: WizardStep
  label: string
  description: string
  icon: any
}

const props = defineProps<{
  currentStep: WizardStep
}>()

const steps: Step[] = [
  { id: 'upload', label: 'Upload', description: 'Select images', icon: Upload },
  { id: 'review', label: 'Review', description: 'Confirm selection', icon: Eye },
  { id: 'processing', label: 'Process', description: 'AI labeling', icon: Cpu },
  { id: 'results', label: 'Results', description: 'View & download', icon: Download },
]

function getStepIndex(step: WizardStep): number {
  return steps.findIndex((s) => s.id === step)
}

function isCompleted(step: WizardStep): boolean {
  return getStepIndex(step) < getStepIndex(props.currentStep)
}

function isCurrent(step: WizardStep): boolean {
  return step === props.currentStep
}
</script>

<template>
  <nav aria-label="Progress" class="mb-8">
    <ol class="flex items-start">
      <li
        v-for="(step, index) in steps"
        :key="step.id"
        :class="cn('relative flex flex-col items-center', index !== steps.length - 1 ? 'flex-1' : '')"
      >
        <!-- Step Circle (on top) -->
        <div
          :class="cn(
            'relative flex h-11 w-11 items-center justify-center rounded-full border-2 transition-all duration-300 z-10',
            isCompleted(step.id)
              ? 'bg-primary border-primary shadow-lg shadow-primary/30'
              : isCurrent(step.id)
                ? 'border-primary bg-primary/10 shadow-md shadow-primary/20'
                : 'border-muted bg-background'
          )"
        >
          <Transition
            enter-active-class="animate-scale-in"
            leave-active-class="animate-fade-in"
            mode="out-in"
          >
            <Check
              v-if="isCompleted(step.id)"
              class="h-5 w-5 text-primary-foreground"
            />
            <component
              :is="step.icon"
              v-else
              :class="cn(
                'h-5 w-5 transition-colors duration-200',
                isCurrent(step.id) ? 'text-primary' : 'text-muted-foreground'
              )"
            />
          </Transition>
        </div>

        <!-- Step Label (below circle) -->
        <div class="mt-3 text-center hidden sm:block">
          <p
            :class="cn(
              'text-sm font-semibold transition-colors duration-200',
              isCurrent(step.id)
                ? 'text-primary'
                : isCompleted(step.id)
                  ? 'text-foreground'
                  : 'text-muted-foreground'
            )"
          >
            {{ step.label }}
          </p>
          <p
            :class="cn(
              'text-xs transition-colors duration-200',
              isCurrent(step.id) ? 'text-primary/70' : 'text-muted-foreground'
            )"
          >
            {{ step.description }}
          </p>
        </div>

        <!-- Connector Line (between circles, at the top level) -->
        <div
          v-if="index !== steps.length - 1"
          class="absolute top-[22px] left-[calc(50%+22px)] h-0.5 w-[calc(100%-44px)] overflow-hidden"
        >
          <div class="absolute inset-0 bg-muted" />
          <div
            class="h-full transition-all duration-500 ease-out relative z-10"
            :class="isCompleted(step.id) ? 'bg-gradient-to-r from-primary to-green-400' : 'bg-transparent'"
            :style="{ width: isCompleted(step.id) ? '100%' : '0%' }"
          />
        </div>
      </li>
    </ol>

    <!-- Mobile Step Label -->
    <div class="mt-4 sm:hidden text-center animate-fade-in">
      <p class="text-sm font-semibold text-primary">
        {{ steps.find((s) => s.id === currentStep)?.label }}
      </p>
      <p class="text-xs text-muted-foreground">
        {{ steps.find((s) => s.id === currentStep)?.description }}
      </p>
    </div>
  </nav>
</template>
