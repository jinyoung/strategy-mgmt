<script setup>
import { ref } from 'vue'

const emit = defineEmits(['close'])
const viewMode = ref('me')

const contributions = ref([
  { strategy_id: '1', strategy_name: '매출 15% 성장 달성', perspective: 'Financial', contribution: 15.2, rank: 3, team_average: 12.5, trend: 'up' },
  { strategy_id: '2', strategy_name: '고객 만족도 90% 달성', perspective: 'Customer', contribution: 22.8, rank: 1, team_average: 14.2, trend: 'up' },
  { strategy_id: '3', strategy_name: '핵심 프로세스 효율화', perspective: 'Internal', contribution: 8.5, rank: 5, team_average: 10.1, trend: 'down' },
  { strategy_id: '4', strategy_name: '디지털 역량 강화', perspective: 'Learning', contribution: 18.0, rank: 2, team_average: 15.0, trend: 'same' }
])

const recentContributions = ref([
  { kpi: '고객 만족도 (CSAT)', strategy: '고객 만족도 90% 달성', value: 5.2, date: '2024-01-03' },
  { kpi: '처리시간 단축률', strategy: '핵심 프로세스 효율화', value: 2.1, date: '2024-01-02' }
])

const perspectiveConfig = {
  Financial: { bg: 'bg-blue-50', text: 'text-blue-600', bar: 'bg-blue-500' },
  Customer: { bg: 'bg-violet-50', text: 'text-violet-600', bar: 'bg-violet-500' },
  Internal: { bg: 'bg-emerald-50', text: 'text-emerald-600', bar: 'bg-emerald-500' },
  Learning: { bg: 'bg-amber-50', text: 'text-amber-600', bar: 'bg-amber-500' }
}

const perspectiveLabels = { Financial: '재무', Customer: '고객', Internal: '내부', Learning: '학습' }
</script>

<template>
  <div class="modal-overlay animate-fade-in" @click.self="emit('close')">
    <div class="bg-white rounded-2xl shadow-2xl w-full max-w-3xl max-h-[85vh] overflow-hidden animate-slide-up">
      <!-- Header -->
      <div class="flex items-center justify-between p-5 border-b border-slate-200">
        <div>
          <h2 class="text-lg font-semibold text-slate-800">👤 내 전략 기여도</h2>
          <p class="text-sm text-slate-500 mt-0.5">회사 전략에 대한 기여 현황</p>
        </div>
        
        <div class="flex items-center gap-3">
          <div class="tab-nav">
            <button @click="viewMode = 'me'" :class="['tab-item text-sm', viewMode === 'me' && 'active']">👤 나</button>
            <button @click="viewMode = 'team'" :class="['tab-item text-sm', viewMode === 'team' && 'active']">👥 팀</button>
            <button @click="viewMode = 'all'" :class="['tab-item text-sm', viewMode === 'all' && 'active']">🏢 전체</button>
          </div>
          
          <button @click="emit('close')" class="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Content -->
      <div class="p-5 max-h-[70vh] overflow-y-auto">
        <!-- Summary Cards -->
        <div class="grid grid-cols-3 gap-4 mb-6">
          <div class="bg-slate-50 rounded-xl p-4">
            <div class="text-sm text-slate-500 mb-1">총 기여도</div>
            <div class="text-2xl font-bold text-slate-800">64.5%</div>
            <div class="text-xs text-green-600 mt-1">↑ 2.3% 지난달 대비</div>
          </div>
          <div class="bg-slate-50 rounded-xl p-4">
            <div class="text-sm text-slate-500 mb-1">기여 전략 수</div>
            <div class="text-2xl font-bold text-slate-800">4개</div>
            <div class="text-xs text-slate-400 mt-1">BSC 4개 관점</div>
          </div>
          <div class="bg-slate-50 rounded-xl p-4">
            <div class="text-sm text-slate-500 mb-1">최고 순위</div>
            <div class="text-2xl font-bold text-slate-800">#1</div>
            <div class="text-xs text-violet-600 mt-1">고객 만족도 전략</div>
          </div>
        </div>

        <!-- Strategy Contributions -->
        <div class="mb-6">
          <h3 class="text-sm font-semibold text-slate-700 mb-3">전략별 기여 현황</h3>
          
          <div class="space-y-3">
            <div 
              v-for="c in contributions" 
              :key="c.strategy_id"
              class="border border-slate-200 rounded-xl p-4"
            >
              <div class="flex items-start justify-between mb-3">
                <div class="flex items-center gap-2">
                  <span :class="['px-2 py-0.5 rounded text-xs font-medium', perspectiveConfig[c.perspective].bg, perspectiveConfig[c.perspective].text]">
                    {{ perspectiveLabels[c.perspective] }}
                  </span>
                  <span class="font-medium text-slate-700">{{ c.strategy_name }}</span>
                </div>
                
                <div class="text-right">
                  <div class="flex items-center gap-1">
                    <span :class="['text-lg font-bold', c.contribution > c.team_average ? 'text-green-600' : 'text-slate-600']">
                      {{ c.contribution }}%
                    </span>
                    <span v-if="c.trend === 'up'" class="text-green-500">↑</span>
                    <span v-else-if="c.trend === 'down'" class="text-red-500">↓</span>
                  </div>
                  <div class="text-xs text-slate-400">순위 #{{ c.rank }}</div>
                </div>
              </div>

              <div class="relative">
                <div class="progress-bar h-2">
                  <div 
                    :class="['progress-fill', c.contribution > c.team_average ? 'bg-green-500' : perspectiveConfig[c.perspective].bar]"
                    :style="{ width: `${Math.min(c.contribution, 100)}%` }"
                  />
                </div>
                <div 
                  class="absolute top-0 bottom-0 w-0.5 bg-slate-400"
                  :style="{ left: `${Math.min(c.team_average, 100)}%` }"
                />
              </div>
              <div class="flex justify-between text-xs text-slate-400 mt-1">
                <span>팀 평균: {{ c.team_average }}%</span>
                <span>{{ c.contribution > c.team_average ? '+' : '' }}{{ (c.contribution - c.team_average).toFixed(1) }}%</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Recent Activity -->
        <div>
          <h3 class="text-sm font-semibold text-slate-700 mb-3">최근 기여 활동</h3>
          <div class="border border-slate-200 rounded-xl overflow-hidden">
            <table class="w-full text-sm">
              <thead class="bg-slate-50">
                <tr class="text-left text-slate-500">
                  <th class="px-4 py-2.5 font-medium">KPI</th>
                  <th class="px-4 py-2.5 font-medium">전략</th>
                  <th class="px-4 py-2.5 font-medium text-right">기여도</th>
                  <th class="px-4 py-2.5 font-medium text-right">일시</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in recentContributions" :key="item.kpi" class="border-t border-slate-100">
                  <td class="px-4 py-3 text-slate-700">{{ item.kpi }}</td>
                  <td class="px-4 py-3 text-slate-500">{{ item.strategy }}</td>
                  <td class="px-4 py-3 text-right text-green-600 font-medium">+{{ item.value }}%</td>
                  <td class="px-4 py-3 text-right text-slate-400">{{ item.date }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Motivation -->
        <div class="mt-6 p-4 bg-blue-50 rounded-xl border border-blue-100">
          <div class="flex items-center gap-3">
            <div class="text-2xl">💪</div>
            <div>
              <div class="font-medium text-slate-800">잘 하고 있어요!</div>
              <div class="text-sm text-slate-600">고객 만족도 전략에서 팀 내 1위입니다.</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
