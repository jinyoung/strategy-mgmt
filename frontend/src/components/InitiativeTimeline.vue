<script setup>
import { ref, watch, computed, onMounted, inject } from 'vue'
import { useStrategyStore } from '../stores/strategy'
import dayjs from 'dayjs'
import minMax from 'dayjs/plugin/minMax'

// Register dayjs plugins
dayjs.extend(minMax)

const props = defineProps({
  view: { type: String, default: 'gantt' },
  strategyId: String
})

const store = useStrategyStore()
const selectedStrategy = inject('selectedStrategy')

onMounted(() => store.fetchInitiatives())

watch(() => props.strategyId, (newId) => {
  store.fetchInitiatives(newId || null)
})

const initiatives = computed(() => store.initiatives)

const dateRange = computed(() => {
  if (!initiatives.value.length) {
    const now = dayjs()
    return { start: now, end: now.add(6, 'month'), months: [] }
  }
  
  const dates = initiatives.value.flatMap(i => [dayjs(i.start_date), dayjs(i.end_date)])
  const start = dayjs.min(dates).startOf('month')
  const end = dayjs.max(dates).endOf('month')
  
  const months = []
  let current = start
  while (current.isBefore(end) || current.isSame(end, 'month')) {
    months.push(current)
    current = current.add(1, 'month')
  }
  return { start, end, months }
})

const getBarStyle = (initiative) => {
  const start = dayjs(initiative.start_date)
  const end = dayjs(initiative.end_date)
  const totalDays = dateRange.value.end.diff(dateRange.value.start, 'day')
  const startOffset = start.diff(dateRange.value.start, 'day')
  const duration = end.diff(start, 'day')
  
  return {
    left: `${Math.max(0, (startOffset / totalDays) * 100)}%`,
    width: `${Math.min(100, (duration / totalDays) * 100)}%`
  }
}

const statusConfig = {
  'Planned': { label: '계획됨', class: 'badge-gray', barClass: 'bg-slate-300' },
  'In Progress': { label: '진행중', class: 'badge-blue', barClass: 'bg-blue-500' },
  'Done': { label: '완료', class: 'badge-green', barClass: 'bg-green-500' },
  'Cancelled': { label: '취소됨', class: 'badge-gray', barClass: 'bg-slate-300' }
}

const formatDate = (date) => dayjs(date).format('YYYY-MM-DD')
const formatMonth = (date) => dayjs(date).format('M월')
</script>

<template>
  <div class="h-full flex flex-col">
    <!-- Header -->
    <div class="px-4 py-3 border-b border-slate-200">
      <div class="flex items-center justify-between">
        <h2 class="font-medium text-slate-700 text-sm">
          {{ view === 'gantt' ? '📊 간트 차트' : '🎯 마일스톤' }}
        </h2>
        <span class="badge badge-blue text-xs">{{ initiatives.length }}개</span>
      </div>
    </div>

    <!-- Content -->
    <div class="flex-1 overflow-auto p-4">
      <!-- Gantt View -->
      <div v-if="view === 'gantt'" class="space-y-3">
        <!-- Month Headers -->
        <div class="flex border-b border-slate-200 pb-2 mb-3 sticky top-0 bg-white">
          <div class="w-36 flex-shrink-0 text-xs font-medium text-slate-500">이니셔티브</div>
          <div class="flex-1 flex">
            <div 
              v-for="month in dateRange.months" 
              :key="month.format('YYYY-MM')"
              class="flex-1 text-xs text-center text-slate-400"
            >
              {{ formatMonth(month) }}
            </div>
          </div>
        </div>

        <!-- Initiative Rows -->
        <div 
          v-for="initiative in initiatives" 
          :key="initiative.id"
          class="flex items-center group"
        >
          <div class="w-36 flex-shrink-0 pr-3">
            <div class="text-sm text-slate-700 font-medium truncate">{{ initiative.name }}</div>
            <div class="text-xs text-slate-400">{{ initiative.owner || '미지정' }}</div>
          </div>
          
          <div class="flex-1 h-8 relative bg-slate-100 rounded-lg">
            <div class="absolute inset-0 flex">
              <div 
                v-for="month in dateRange.months" 
                :key="month.format('YYYY-MM')"
                class="flex-1 border-r border-slate-200/50 last:border-0"
              />
            </div>
            
            <div
              :class="[
                'gantt-bar absolute top-0.5 bottom-0.5 rounded-md shadow-sm',
                statusConfig[initiative.status].barClass
              ]"
              :style="getBarStyle(initiative)"
            />
          </div>
          
          <div class="w-20 flex-shrink-0 pl-3">
            <span :class="['badge text-[10px]', statusConfig[initiative.status].class]">
              {{ statusConfig[initiative.status].label }}
            </span>
          </div>
        </div>

        <!-- Empty -->
        <div v-if="!initiatives.length" class="empty-state">
          <div class="empty-state-icon">
            <svg class="w-6 h-6 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          <p class="text-slate-500 text-sm">이니셔티브가 없습니다</p>
        </div>
      </div>

      <!-- Milestone View -->
      <div v-else class="space-y-0">
        <div 
          v-for="(initiative, index) in initiatives" 
          :key="initiative.id"
          :class="[
            'timeline-item',
            { 'active': initiative.status === 'In Progress' },
            { 'completed': initiative.status === 'Done' }
          ]"
        >
          <div class="bg-white rounded-xl border border-slate-200 p-4 ml-2 shadow-sm">
            <div class="flex items-start justify-between mb-2">
              <h4 class="text-sm font-medium text-slate-800">{{ initiative.name }}</h4>
              <span :class="['badge text-[10px]', statusConfig[initiative.status].class]">
                {{ statusConfig[initiative.status].label }}
              </span>
            </div>
            
            <div class="flex items-center gap-3 text-xs text-slate-500">
              <span class="flex items-center gap-1">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                {{ formatDate(initiative.start_date) }}
              </span>
              <span>→</span>
              <span>{{ formatDate(initiative.end_date) }}</span>
            </div>
            
            <div v-if="initiative.owner" class="mt-2 text-xs text-slate-400 flex items-center gap-1">
              <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
              {{ initiative.owner }}
            </div>

            <div class="mt-3">
              <div class="progress-bar">
                <div 
                  :class="['progress-fill', statusConfig[initiative.status].barClass]"
                  :style="{ width: initiative.status === 'Done' ? '100%' : initiative.status === 'In Progress' ? '50%' : '0%' }"
                />
              </div>
            </div>
          </div>
        </div>

        <div v-if="!initiatives.length" class="empty-state">
          <div class="empty-state-icon">
            <svg class="w-6 h-6 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          <p class="text-slate-500 text-sm">이니셔티브가 없습니다</p>
        </div>
      </div>
    </div>

    <!-- Footer -->
    <div class="p-4 border-t border-slate-200">
      <button class="w-full py-2.5 border-2 border-dashed border-slate-300 rounded-lg text-slate-500 hover:text-blue-600 hover:border-blue-300 hover:bg-blue-50 transition-all flex items-center justify-center gap-2 text-sm">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        이니셔티브 추가
      </button>
    </div>
  </div>
</template>
