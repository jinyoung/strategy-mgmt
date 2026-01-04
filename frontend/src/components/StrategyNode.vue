<script setup>
import { computed } from 'vue'
import { Handle, Position } from '@vue-flow/core'

const props = defineProps({
  id: String,
  data: Object,
  sourcePosition: String,
  targetPosition: String,
  connectable: {
    type: Boolean,
    default: true
  }
})

const achievementRate = computed(() => props.data.achievement_rate || 0)

const progressColor = computed(() => {
  if (achievementRate.value >= 80) return 'bg-green-500'
  if (achievementRate.value >= 50) return 'bg-amber-500'
  return 'bg-red-400'
})

const progressBarColor = computed(() => {
  if (achievementRate.value >= 80) return 'bg-green-400'
  if (achievementRate.value >= 50) return 'bg-amber-400'
  return 'bg-red-400'
})

const borderColor = computed(() => {
  const colors = {
    Financial: 'border-l-blue-500',
    Customer: 'border-l-violet-500',
    Internal: 'border-l-emerald-500',
    Learning: 'border-l-amber-500'
  }
  return colors[props.data.perspective] || 'border-l-slate-400'
})

const perspectiveIcon = computed(() => {
  const icons = {
    Financial: '💰',
    Customer: '👥',
    Internal: '⚙️',
    Learning: '📚'
  }
  return icons[props.data.perspective] || '📊'
})

const perspectiveLabel = computed(() => {
  const labels = {
    Financial: '재무',
    Customer: '고객',
    Internal: '내부프로세스',
    Learning: '학습과 성장'
  }
  return labels[props.data.perspective] || '전략'
})

// KPI and initiative counts (dummy values for now, would come from data)
const kpiCount = computed(() => props.data.kpi_count || 0)
const initiativeCount = computed(() => props.data.initiative_count || 0)
</script>

<template>
  <div 
    :class="[
      'bg-white rounded-xl shadow-sm border border-slate-200 w-[220px]',
      'hover:shadow-lg transition-all duration-200 cursor-pointer',
      'border-l-4',
      borderColor
    ]"
  >
    <!-- Handles for connection -->
    <Handle 
      id="target"
      type="target" 
      :position="Position.Top"
      :connectable="connectable"
    />
    <Handle 
      id="source"
      type="source" 
      :position="Position.Bottom"
      :connectable="connectable"
    />
    
    <!-- Card Content -->
    <div class="p-3">
      <!-- Perspective Badge -->
      <div class="flex items-center gap-1.5 mb-2">
        <span class="text-sm">{{ perspectiveIcon }}</span>
        <span class="text-xs text-slate-500 font-medium">{{ perspectiveLabel }}</span>
      </div>
      
      <!-- Title -->
      <h3 class="font-semibold text-slate-800 text-sm leading-snug mb-3 line-clamp-2">
        {{ data.name }}
      </h3>

      <!-- Progress Bar with Percentage -->
      <div class="mb-3">
        <div class="flex items-center justify-between mb-1">
          <div class="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden mr-2">
            <div 
              :class="['h-full rounded-full transition-all duration-500', progressBarColor]"
              :style="{ width: `${achievementRate}%` }"
            />
          </div>
          <span class="text-sm font-semibold text-slate-600 min-w-[40px] text-right">
            {{ Math.round(achievementRate) }}%
          </span>
        </div>
      </div>

      <!-- Bottom Stats -->
      <div class="flex items-center gap-3 text-xs text-slate-400">
        <span class="flex items-center gap-1">
          <span>📊</span>
          {{ kpiCount }} KPIs
        </span>
        <span class="flex items-center gap-1">
          <span>📋</span>
          {{ initiativeCount }}개
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
