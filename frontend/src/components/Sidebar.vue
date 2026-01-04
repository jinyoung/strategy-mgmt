<script setup>
import { ref, onMounted, computed } from 'vue'
import { useStrategyStore } from '../stores/strategy'

const props = defineProps({
  selectedPerspective: String
})

const emit = defineEmits(['select-perspective', 'upload'])

const store = useStrategyStore()
const searchQuery = ref('')
const showAll = ref(false)
const showAddForm = ref(false)

// New strategy form
const newStrategy = ref({
  name: '',
  perspective: 'Financial',
  description: ''
})

onMounted(() => {
  store.fetchStrategies()
  store.fetchGraph()
})

const filteredStrategies = computed(() => {
  let strategies = store.strategies
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    strategies = strategies.filter(s => 
      s.name.toLowerCase().includes(query) ||
      s.perspective.toLowerCase().includes(query)
    )
  }
  
  if (props.selectedPerspective) {
    strategies = strategies.filter(s => s.perspective === props.selectedPerspective)
  }
  
  return showAll.value ? strategies : strategies.slice(0, 8)
})

const perspectiveIcons = {
  Financial: '💰',
  Customer: '👥',
  Internal: '⚙️',
  Learning: '📚'
}

const perspectiveLabels = {
  Financial: '재무',
  Customer: '고객',
  Internal: '내부프로세스',
  Learning: '학습과 성장'
}

const perspectiveColors = {
  Financial: 'text-blue-500',
  Customer: 'text-violet-500',
  Internal: 'text-emerald-500',
  Learning: 'text-amber-500'
}

const handleAddStrategy = async () => {
  if (!newStrategy.value.name.trim()) return
  
  try {
    await store.createStrategy({
      name: newStrategy.value.name,
      perspective: newStrategy.value.perspective,
      description: newStrategy.value.description
    })
    
    // Reset form
    newStrategy.value = { name: '', perspective: 'Financial', description: '' }
    showAddForm.value = false
  } catch (e) {
    console.error('Failed to create strategy:', e)
  }
}
</script>

<template>
  <aside class="w-72 bg-white border-r border-slate-200 flex flex-col">
    <!-- Logo -->
    <div class="h-14 px-4 flex items-center gap-3 border-b border-slate-200">
      <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center">
        <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      </div>
      <div>
        <h1 class="font-semibold text-slate-800">BSC Strategy</h1>
        <p class="text-xs text-slate-400">AI-Powered Editor</p>
      </div>
    </div>

    <!-- Search -->
    <div class="p-3">
      <div class="relative">
        <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="전략 검색..."
          class="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400"
        />
      </div>
    </div>

    <!-- Strategy List -->
    <div class="flex-1 overflow-y-auto px-3">
      <div class="flex items-center justify-between mb-2">
        <span class="text-xs font-medium text-slate-400 uppercase tracking-wider px-2">
          전략 목록 ({{ store.strategies.length }})
        </span>
      </div>
      
      <div class="space-y-1">
        <div
          v-for="strategy in filteredStrategies"
          :key="strategy.id"
          class="sidebar-item flex items-center gap-2"
        >
          <span :class="perspectiveColors[strategy.perspective]">
            {{ perspectiveIcons[strategy.perspective] }}
          </span>
          <span class="truncate flex-1 text-sm">{{ strategy.name }}</span>
          <span class="text-xs text-slate-400">{{ strategy.kpi_count || 0 }}</span>
        </div>
        
        <div v-if="!filteredStrategies.length && !store.loading" class="px-2 py-8 text-center text-sm text-slate-400">
          전략이 없습니다
        </div>
        
        <div v-if="store.loading" class="px-2 py-8 text-center">
          <div class="spinner mx-auto"></div>
        </div>
      </div>

      <button
        v-if="store.strategies.length > 8 && !showAll"
        @click="showAll = true"
        class="w-full mt-2 px-3 py-2 text-sm text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
      >
        더보기 ({{ store.strategies.length - 8 }})
      </button>
    </div>

    <!-- Add Strategy Form -->
    <div v-if="showAddForm" class="p-3 border-t border-slate-200 bg-slate-50">
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-medium text-slate-600 mb-1">전략명</label>
          <input
            v-model="newStrategy.name"
            type="text"
            placeholder="전략 이름 입력..."
            class="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400"
          />
        </div>
        <div>
          <label class="block text-xs font-medium text-slate-600 mb-1">관점</label>
          <select
            v-model="newStrategy.perspective"
            class="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400"
          >
            <option value="Financial">💰 재무</option>
            <option value="Customer">👥 고객</option>
            <option value="Internal">⚙️ 내부프로세스</option>
            <option value="Learning">📚 학습과 성장</option>
          </select>
        </div>
        <div class="flex gap-2">
          <button
            @click="showAddForm = false"
            class="flex-1 py-2 text-sm text-slate-600 bg-white border border-slate-200 rounded-lg hover:bg-slate-50"
          >
            취소
          </button>
          <button
            @click="handleAddStrategy"
            class="flex-1 py-2 text-sm text-white bg-blue-500 rounded-lg hover:bg-blue-600"
            :disabled="!newStrategy.name.trim()"
          >
            추가
          </button>
        </div>
      </div>
    </div>

    <!-- Bottom Actions -->
    <div class="p-3 border-t border-slate-200 space-y-2">
      <button
        v-if="!showAddForm"
        @click="showAddForm = true"
        class="w-full btn-primary flex items-center justify-center gap-2"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        새 전략 추가
      </button>
      
      <button
        @click="store.seedSampleData()"
        class="w-full btn-secondary flex items-center justify-center gap-2"
        :disabled="store.loading"
      >
        <div v-if="store.loading" class="spinner w-4 h-4"></div>
        <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
        </svg>
        샘플 데이터 로드
      </button>
      
      <button
        @click="emit('upload')"
        class="w-full btn-secondary flex items-center justify-center gap-2"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
        </svg>
        문서 분석 (AI)
      </button>
    </div>
  </aside>
</template>
