<script setup>
import { ref } from 'vue'
import { useStrategyStore } from '../stores/strategy'

const emit = defineEmits(['close'])
const store = useStrategyStore()

const step = ref(1)
const content = ref('')
const extractedData = ref(null)
const loading = ref(false)
const error = ref(null)

const onDrop = async (event) => {
  const file = event.dataTransfer?.files[0] || event.target?.files?.[0]
  if (!file) return

  loading.value = true
  error.value = null

  try {
    const text = await file.text()
    content.value = text
    extractedData.value = await store.extractFromDocument(text)
    step.value = 2
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

const useSampleText = async () => {
  loading.value = true
  error.value = null

  const sampleText = `
# 2024년 전략 계획서

## 재무 전략
- 연간 매출 15% 성장 달성
  - KPI: 매출 성장률 15%, 영업이익률 12%
  - 신규 시장 진출을 통해 매출 확대

## 고객 전략  
- 고객 만족도 90% 이상 달성
  - KPI: CSAT 90%, NPS 50점
  - 고객 응대 프로세스 혁신

## 내부프로세스 전략
- 핵심 프로세스 효율화
  - KPI: 처리시간 30% 단축
  - RPA 도입으로 자동화율 60% 달성

## 학습과 성장 전략
- 디지털 역량 강화
  - KPI: 디지털 역량 보유율 80%
  - 디지털 아카데미 운영
`

  try {
    content.value = sampleText
    extractedData.value = await store.extractFromDocument(sampleText)
    step.value = 2
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

const applyExtraction = async () => {
  if (!extractedData.value) return
  
  loading.value = true
  try {
    await store.applyExtraction(extractedData.value.document_id, extractedData.value.strategies)
    step.value = 3
    setTimeout(() => emit('close'), 2000)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

const perspectiveLabels = {
  Financial: '재무', Customer: '고객', Internal: '내부프로세스', Learning: '학습과 성장'
}

const perspectiveColors = {
  Financial: 'bg-blue-50 text-blue-600 border-blue-200',
  Customer: 'bg-violet-50 text-violet-600 border-violet-200',
  Internal: 'bg-emerald-50 text-emerald-600 border-emerald-200',
  Learning: 'bg-amber-50 text-amber-600 border-amber-200'
}
</script>

<template>
  <div class="modal-overlay animate-fade-in" @click.self="emit('close')">
    <div class="modal-content animate-slide-up">
      <!-- Header -->
      <div class="flex items-center justify-between p-5 border-b border-slate-200">
        <div>
          <h2 class="text-lg font-semibold text-slate-800">
            {{ step === 1 ? '📄 문서 업로드' : step === 2 ? '🤖 AI 추출 결과' : '✅ 완료' }}
          </h2>
          <p class="text-sm text-slate-500 mt-0.5">
            {{ step === 1 ? '전략 문서를 업로드하면 AI가 자동으로 분석합니다' : step === 2 ? '추출된 전략과 KPI를 확인하세요' : '전략이 성공적으로 생성되었습니다' }}
          </p>
        </div>
        <button @click="emit('close')" class="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <!-- Content -->
      <div class="p-5 max-h-[60vh] overflow-y-auto">
        <!-- Step 1: Upload -->
        <div v-if="step === 1" class="space-y-5">
          <div
            @drop.prevent="onDrop"
            @dragover.prevent
            @click="$refs.fileInput.click()"
            class="border-2 border-dashed border-slate-300 rounded-xl p-10 text-center cursor-pointer hover:border-blue-400 hover:bg-blue-50/50 transition-all"
          >
            <input ref="fileInput" type="file" class="hidden" accept=".pdf,.md,.txt,.docx" @change="onDrop" />
            
            <div v-if="loading" class="flex flex-col items-center">
              <div class="spinner mb-3"></div>
              <p class="text-slate-500">AI가 문서를 분석하고 있습니다...</p>
            </div>
            
            <div v-else class="flex flex-col items-center">
              <div class="w-14 h-14 rounded-full bg-slate-100 flex items-center justify-center mb-4">
                <svg class="w-7 h-7 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <p class="text-slate-700 font-medium mb-1">파일을 드래그하거나 클릭하세요</p>
              <p class="text-sm text-slate-400">PDF, Markdown, Text 파일 지원</p>
            </div>
          </div>

          <div class="flex items-center gap-3">
            <div class="flex-1 h-px bg-slate-200"></div>
            <span class="text-slate-400 text-sm">또는</span>
            <div class="flex-1 h-px bg-slate-200"></div>
          </div>
          
          <button @click="useSampleText" class="w-full btn-secondary" :disabled="loading">
            📝 샘플 전략 문서 사용
          </button>

          <div v-if="error" class="p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
            {{ error }}
          </div>
        </div>

        <!-- Step 2: Preview -->
        <div v-else-if="step === 2" class="space-y-4">
          <div 
            v-for="strategy in extractedData?.strategies" 
            :key="strategy.name"
            class="border border-slate-200 rounded-xl p-4"
          >
            <div class="flex items-center gap-2 mb-3">
              <span :class="['px-2.5 py-1 rounded-lg text-xs font-medium border', perspectiveColors[strategy.perspective]]">
                {{ perspectiveLabels[strategy.perspective] }}
              </span>
              <h3 class="font-medium text-slate-800">{{ strategy.name }}</h3>
            </div>
            
            <p v-if="strategy.description" class="text-sm text-slate-500 mb-3">
              {{ strategy.description }}
            </p>
            
            <div v-if="strategy.kpis?.length" class="mb-3">
              <div class="text-xs font-medium text-slate-500 uppercase tracking-wider mb-2">KPIs</div>
              <div class="flex flex-wrap gap-2">
                <span 
                  v-for="kpi in strategy.kpis" 
                  :key="kpi.name"
                  class="px-2.5 py-1.5 bg-slate-50 rounded-lg text-xs text-slate-600"
                >
                  {{ kpi.name }}: {{ kpi.target_value }}{{ kpi.unit }}
                </span>
              </div>
            </div>
            
            <div v-if="strategy.initiatives?.length">
              <div class="text-xs font-medium text-slate-500 uppercase tracking-wider mb-2">이니셔티브</div>
              <div class="space-y-1">
                <div v-for="init in strategy.initiatives" :key="init.name" class="flex items-center gap-2 text-sm text-slate-600">
                  <div class="w-1.5 h-1.5 rounded-full bg-blue-500"></div>
                  {{ init.name }}
                </div>
              </div>
            </div>
          </div>

          <div class="flex gap-3 pt-4">
            <button @click="step = 1" class="flex-1 btn-secondary">뒤로</button>
            <button @click="applyExtraction" class="flex-1 btn-primary" :disabled="loading">
              <span v-if="loading" class="flex items-center justify-center gap-2">
                <div class="spinner"></div> 적용 중...
              </span>
              <span v-else>전략 맵에 적용</span>
            </button>
          </div>
        </div>

        <!-- Step 3: Complete -->
        <div v-else class="text-center py-10">
          <div class="w-16 h-16 mx-auto mb-4 rounded-full bg-green-100 flex items-center justify-center">
            <svg class="w-8 h-8 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 class="text-lg font-semibold text-slate-800 mb-1">완료!</h3>
          <p class="text-slate-500">{{ extractedData?.strategies?.length }}개의 전략이 생성되었습니다</p>
        </div>
      </div>
    </div>
  </div>
</template>
