<script setup>
import { ref, watch, computed, onMounted, inject } from 'vue'
import { useStrategyStore } from '../stores/strategy'
import InitiativeTimeline from './InitiativeTimeline.vue'
import dayjs from 'dayjs'

const props = defineProps({
  strategyId: String,
  timelineView: { type: String, default: 'gantt' }
})

const emit = defineEmits(['close', 'update:timelineView'])

const store = useStrategyStore()
const selectedStrategy = inject('selectedStrategy')

// Tab state
const activeTab = ref('main') // 'main' or 'timeline'

// Strategy detail data
const strategyDetail = ref(null)
const kpis = ref([])
const isLoading = ref(false)
const isSaving = ref(false)

// Edit form data
const editForm = ref({
  name: '',
  description: '',
  critical_success_factors: '',
  target_value: null,
  current_value: null
})

// KPI edit modal
const showKpiModal = ref(false)
const editingKpi = ref(null)
const kpiForm = ref({
  name: '',
  target_value: null,
  current_value: null,
  unit: '',
  weight: 1
})

// Perspective config
const perspectiveConfig = {
  Financial: { icon: '💰', label: '재무', color: 'blue' },
  Customer: { icon: '👥', label: '고객', color: 'violet' },
  Internal: { icon: '⚙️', label: '내부프로세스', color: 'emerald' },
  Learning: { icon: '📚', label: '학습과 성장', color: 'amber' }
}

// Computed
const perspectiveInfo = computed(() => {
  const perspective = strategyDetail.value?.perspective
  return perspectiveConfig[perspective] || { icon: '📊', label: '전략', color: 'slate' }
})

const achievementRate = computed(() => {
  if (!strategyDetail.value) return 0
  return strategyDetail.value.achievement_rate || 0
})

const progressColor = computed(() => {
  const rate = achievementRate.value
  if (rate >= 80) return { stroke: '#22c55e', bg: 'bg-green-500', text: 'text-green-600' }
  if (rate >= 50) return { stroke: '#f59e0b', bg: 'bg-amber-500', text: 'text-amber-600' }
  return { stroke: '#ef4444', bg: 'bg-red-500', text: 'text-red-600' }
})

const kpiCount = computed(() => kpis.value.length)
const initiativeCount = computed(() => store.initiatives.length)

// Watch for strategy changes
watch(() => props.strategyId, async (newId) => {
  if (newId) {
    await loadStrategyDetail()
  } else {
    strategyDetail.value = null
    kpis.value = []
  }
}, { immediate: true })

// Load strategy detail
async function loadStrategyDetail() {
  if (!props.strategyId) return
  
  isLoading.value = true
  try {
    // Find strategy from store
    const strategy = store.graph.nodes.find(n => n.id === props.strategyId)?.data
    if (strategy) {
      strategyDetail.value = { 
        id: props.strategyId,
        ...strategy 
      }
      
      // Initialize edit form
      editForm.value = {
        name: strategy.name || '',
        description: strategy.description || '',
        critical_success_factors: strategy.critical_success_factors || '',
        target_value: strategy.target_value,
        current_value: strategy.current_value
      }
    }
    
    // Load KPIs
    try {
      kpis.value = await store.fetchKPIs(props.strategyId)
    } catch (e) {
      kpis.value = []
    }
  } catch (e) {
    console.error('Failed to load strategy detail:', e)
  } finally {
    isLoading.value = false
  }
}

// Save strategy changes
async function saveStrategy() {
  if (!props.strategyId) return
  
  isSaving.value = true
  try {
    await store.updateStrategy(props.strategyId, editForm.value)
    // Update local state
    if (strategyDetail.value) {
      Object.assign(strategyDetail.value, editForm.value)
    }
  } catch (e) {
    console.error('Failed to save strategy:', e)
  } finally {
    isSaving.value = false
  }
}

// KPI functions
function openKpiModal(kpi = null) {
  if (kpi) {
    editingKpi.value = kpi
    kpiForm.value = { ...kpi }
  } else {
    editingKpi.value = null
    kpiForm.value = {
      name: '',
      target_value: 100,
      current_value: 0,
      unit: '%',
      weight: 1
    }
  }
  showKpiModal.value = true
}

async function saveKpi() {
  if (!editingKpi.value) {
    // Create new KPI - would need API endpoint
    console.log('Create KPI:', kpiForm.value)
  } else {
    // Update existing KPI
    await store.updateKPI(editingKpi.value.id, kpiForm.value)
    const index = kpis.value.findIndex(k => k.id === editingKpi.value.id)
    if (index !== -1) {
      kpis.value[index] = { ...kpis.value[index], ...kpiForm.value }
    }
  }
  showKpiModal.value = false
}

// Calculate circumference for circular gauge
const gaugeRadius = 60
const gaugeCircumference = 2 * Math.PI * gaugeRadius
const gaugeDashoffset = computed(() => {
  const progress = achievementRate.value / 100
  return gaugeCircumference * (1 - progress)
})
</script>

<template>
  <div class="h-full flex flex-col bg-white">
    <!-- Header with Close Button -->
    <div class="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
      <div v-if="strategyDetail" class="flex items-center gap-2">
        <span class="text-xl">{{ perspectiveInfo.icon }}</span>
        <div>
          <span :class="[
            'text-xs font-medium px-2 py-0.5 rounded-full',
            `bg-${perspectiveInfo.color}-50 text-${perspectiveInfo.color}-600`
          ]">
            {{ perspectiveInfo.label }}
          </span>
        </div>
      </div>
      <button 
        @click="$emit('close')"
        class="p-1.5 hover:bg-slate-100 rounded-lg transition-colors"
      >
        <svg class="w-5 h-5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- Tab Navigation -->
    <div class="px-4 py-2 border-b border-slate-100">
      <div class="tab-nav">
        <button
          @click="activeTab = 'main'"
          :class="['tab-item', activeTab === 'main' && 'active']"
        >
          📋 전략 상세
        </button>
        <button
          @click="activeTab = 'timeline'"
          :class="['tab-item', activeTab === 'timeline' && 'active']"
        >
          📅 타임라인
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="flex-1 flex items-center justify-center">
      <div class="spinner"></div>
    </div>

    <!-- No Strategy Selected -->
    <div v-else-if="!strategyDetail" class="flex-1 flex items-center justify-center">
      <div class="text-center">
        <div class="w-16 h-16 mx-auto mb-4 rounded-full bg-slate-100 flex items-center justify-center">
          <svg class="w-8 h-8 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
        </div>
        <h3 class="text-lg font-medium text-slate-700 mb-1">전략을 선택하세요</h3>
        <p class="text-sm text-slate-500">전략 맵에서 노드를 클릭하여<br/>상세 정보를 확인하세요</p>
      </div>
    </div>

    <!-- Main Tab Content -->
    <div v-else-if="activeTab === 'main'" class="flex-1 overflow-auto">
      <div class="p-4 space-y-6">
        <!-- Progress Gauge Section -->
        <div class="bg-gradient-to-br from-slate-50 to-slate-100 rounded-2xl p-6">
          <div class="flex items-center gap-6">
            <!-- Circular Progress Gauge -->
            <div class="relative">
              <svg width="140" height="140" class="transform -rotate-90">
                <!-- Background circle -->
                <circle
                  cx="70"
                  cy="70"
                  :r="gaugeRadius"
                  fill="none"
                  stroke="#e2e8f0"
                  stroke-width="12"
                />
                <!-- Progress circle -->
                <circle
                  cx="70"
                  cy="70"
                  :r="gaugeRadius"
                  fill="none"
                  :stroke="progressColor.stroke"
                  stroke-width="12"
                  stroke-linecap="round"
                  :stroke-dasharray="gaugeCircumference"
                  :stroke-dashoffset="gaugeDashoffset"
                  class="transition-all duration-700 ease-out"
                />
              </svg>
              <!-- Center text -->
              <div class="absolute inset-0 flex flex-col items-center justify-center">
                <span :class="['text-3xl font-bold', progressColor.text]">
                  {{ Math.round(achievementRate) }}%
                </span>
                <span class="text-xs text-slate-500">달성률</span>
              </div>
            </div>

            <!-- Strategy Info -->
            <div class="flex-1">
              <h3 class="text-lg font-semibold text-slate-800 mb-2">
                {{ strategyDetail.name }}
              </h3>
              <div class="flex items-center gap-4 text-sm text-slate-500">
                <span class="flex items-center gap-1">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  {{ kpiCount }} KPIs
                </span>
                <span class="flex items-center gap-1">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                  {{ initiativeCount }}개 이니셔티브
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Strategy Name & Description -->
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1.5">전략명</label>
            <input 
              v-model="editForm.name"
              type="text"
              class="w-full px-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 outline-none transition-all"
              @blur="saveStrategy"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1.5">설명</label>
            <textarea 
              v-model="editForm.description"
              rows="3"
              class="w-full px-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 outline-none transition-all resize-none"
              placeholder="전략에 대한 설명을 입력하세요..."
              @blur="saveStrategy"
            />
          </div>
        </div>

        <!-- Critical Success Factors -->
        <div class="border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-4 py-3 bg-slate-50 border-b border-slate-200 flex items-center gap-2">
            <svg class="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            <h4 class="text-sm font-semibold text-slate-700">핵심 성공 요인 (CSF)</h4>
          </div>
          <div class="p-4">
            <textarea 
              v-model="editForm.critical_success_factors"
              rows="4"
              class="w-full px-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 outline-none transition-all resize-none text-sm"
              placeholder="이 전략을 성공시키기 위한 핵심 요인들을 입력하세요...&#10;• 요인 1&#10;• 요인 2"
              @blur="saveStrategy"
            />
          </div>
        </div>

        <!-- KPI Section -->
        <div class="border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-4 py-3 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <div class="flex items-center gap-2">
              <svg class="w-4 h-4 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
              <h4 class="text-sm font-semibold text-slate-700">KPI 설정</h4>
            </div>
            <button 
              @click="openKpiModal(null)"
              class="text-xs text-blue-600 hover:text-blue-700 font-medium flex items-center gap-1"
            >
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
              </svg>
              추가
            </button>
          </div>
          <div class="divide-y divide-slate-100">
            <div 
              v-for="kpi in kpis" 
              :key="kpi.id"
              class="p-4 hover:bg-slate-50 transition-colors cursor-pointer"
              @click="openKpiModal(kpi)"
            >
              <div class="flex items-center justify-between mb-2">
                <span class="text-sm font-medium text-slate-700">{{ kpi.name }}</span>
                <span class="text-xs text-slate-500">
                  {{ kpi.current_value }} / {{ kpi.target_value }} {{ kpi.unit }}
                </span>
              </div>
              <div class="progress-bar">
                <div 
                  :class="['progress-fill', progressColor.bg]"
                  :style="{ width: `${Math.min(100, (kpi.current_value / kpi.target_value) * 100)}%` }"
                />
              </div>
            </div>
            
            <!-- Empty KPI State -->
            <div v-if="kpis.length === 0" class="p-8 text-center">
              <p class="text-sm text-slate-500 mb-3">등록된 KPI가 없습니다</p>
              <button 
                @click="openKpiModal(null)"
                class="text-sm text-blue-600 hover:text-blue-700 font-medium"
              >
                + KPI 추가하기
              </button>
            </div>
          </div>
        </div>

        <!-- Target/Current Value -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1.5">목표값</label>
            <input 
              v-model.number="editForm.target_value"
              type="number"
              class="w-full px-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 outline-none transition-all"
              @blur="saveStrategy"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1.5">현재값</label>
            <input 
              v-model.number="editForm.current_value"
              type="number"
              class="w-full px-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 outline-none transition-all"
              @blur="saveStrategy"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Timeline Tab Content -->
    <div v-else-if="activeTab === 'timeline'" class="flex-1 flex flex-col overflow-hidden">
      <!-- Timeline View Toggle -->
      <div class="px-4 py-2 border-b border-slate-100 flex items-center justify-end gap-2">
        <span class="text-xs text-slate-500">보기:</span>
        <div class="tab-nav">
          <button
            @click="$emit('update:timelineView', 'gantt')"
            :class="['tab-item text-xs', timelineView === 'gantt' && 'active']"
          >
            📊 간트
          </button>
          <button
            @click="$emit('update:timelineView', 'milestone')"
            :class="['tab-item text-xs', timelineView === 'milestone' && 'active']"
          >
            🎯 마일스톤
          </button>
        </div>
      </div>
      
      <!-- Initiative Timeline -->
      <InitiativeTimeline 
        :view="timelineView"
        :strategy-id="strategyId"
      />
    </div>

    <!-- KPI Edit Modal -->
    <div 
      v-if="showKpiModal" 
      class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      @click.self="showKpiModal = false"
    >
      <div class="bg-white rounded-xl shadow-2xl p-6 w-[400px] max-w-[90vw]">
        <h3 class="text-lg font-semibold text-slate-800 mb-4">
          {{ editingKpi ? 'KPI 수정' : 'KPI 추가' }}
        </h3>
        
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">KPI 명칭</label>
            <input 
              v-model="kpiForm.name"
              type="text"
              class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              placeholder="예: 매출 성장률"
            />
          </div>
          
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">목표값</label>
              <input 
                v-model.number="kpiForm.target_value"
                type="number"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">현재값</label>
              <input 
                v-model.number="kpiForm.current_value"
                type="number"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              />
            </div>
          </div>
          
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">단위</label>
              <input 
                v-model="kpiForm.unit"
                type="text"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                placeholder="%, 원, 건 등"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">가중치</label>
              <input 
                v-model.number="kpiForm.weight"
                type="number"
                step="0.1"
                min="0"
                max="10"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              />
            </div>
          </div>
        </div>
        
        <div class="flex justify-end gap-3 mt-6">
          <button 
            @click="showKpiModal = false"
            class="px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          >
            취소
          </button>
          <button 
            @click="saveKpi"
            class="px-4 py-2 text-sm font-medium text-white bg-blue-500 hover:bg-blue-600 rounded-lg transition-colors"
          >
            저장
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Circular gauge animation */
circle {
  transition: stroke-dashoffset 0.7s ease-out;
}
</style>

