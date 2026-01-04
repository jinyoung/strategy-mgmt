<script setup>
import { ref, provide, watch } from 'vue'
import StrategyMap from './components/StrategyMap.vue'
import StrategyDetailPanel from './components/StrategyDetailPanel.vue'
import Sidebar from './components/Sidebar.vue'
import DocumentUpload from './components/DocumentUpload.vue'
import ContributionDashboard from './components/ContributionDashboard.vue'
import { useStrategyStore } from './stores/strategy'

const store = useStrategyStore()

const selectedPerspective = ref(null)
const selectedStrategy = ref(null)
const showUploadModal = ref(false)
const showContributionDashboard = ref(false)
const timelineView = ref('gantt')
const showDetailPanel = ref(false)

const perspectives = [
  { key: null, label: '전체', icon: '📊' },
  { key: 'Financial', label: '재무', icon: '💰' },
  { key: 'Customer', label: '고객', icon: '👥' },
  { key: 'Internal', label: '내부프로세스', icon: '⚙️' },
  { key: 'Learning', label: '학습과 성장', icon: '📚' }
]

const quickActions = [
  { label: '전략 문서 분석하기', icon: '📄', action: () => showUploadModal.value = true },
  { label: '샘플 BSC 불러오기', icon: '📥', action: () => store.seedSampleData() },
  { label: '내 기여도 확인', icon: '👤', action: () => showContributionDashboard.value = true }
]

const onStrategySelect = (strategy) => {
  selectedStrategy.value = strategy
  showDetailPanel.value = true
}

const closeDetailPanel = () => {
  showDetailPanel.value = false
}

// Watch for strategy changes
watch(selectedStrategy, (newVal) => {
  if (newVal) {
    showDetailPanel.value = true
  }
})

provide('selectedStrategy', selectedStrategy)
</script>

<template>
  <div class="h-screen flex bg-slate-50">
    <!-- Left Sidebar -->
    <Sidebar 
      :selected-perspective="selectedPerspective"
      @select-perspective="selectedPerspective = $event"
      @upload="showUploadModal = true"
    />

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <!-- Top Header -->
      <header class="h-14 px-6 flex items-center justify-between bg-white border-b border-slate-200">
        <div class="flex items-center gap-3">
          <h1 class="text-lg font-semibold text-slate-800">BSC 전략 맵</h1>
          <span class="badge badge-blue">{{ store.strategies.length }}개 전략</span>
        </div>
        
        <!-- View Toggle -->
        <div class="flex items-center gap-4">
          <div class="tab-nav">
            <button
              v-for="p in perspectives"
              :key="p.key"
              @click="selectedPerspective = p.key"
              :class="['tab-item', selectedPerspective === p.key && 'active']"
            >
              {{ p.icon }} {{ p.label }}
            </button>
          </div>
        </div>
      </header>

      <!-- Quick Actions -->
      <div class="px-6 py-4 bg-white border-b border-slate-100">
        <div class="flex items-center gap-3">
          <button
            v-for="action in quickActions"
            :key="action.label"
            @click="action.action"
            class="quick-action"
          >
            <span>{{ action.icon }}</span>
            {{ action.label }}
          </button>
        </div>
      </div>

      <!-- Main Split View -->
      <div class="flex-1 flex overflow-hidden">
        <!-- Left: Strategy Map -->
        <div class="flex-1 relative">
          <StrategyMap 
            :perspective="selectedPerspective"
            @select="onStrategySelect"
          />
        </div>

        <!-- Right: Strategy Detail Panel -->
        <transition name="slide">
          <div 
            v-if="showDetailPanel"
            class="w-[440px] bg-white border-l border-slate-200 flex flex-col shadow-lg"
          >
            <StrategyDetailPanel 
              :strategy-id="selectedStrategy?.id"
              :timeline-view="timelineView"
              @update:timeline-view="timelineView = $event"
              @close="closeDetailPanel"
            />
          </div>
        </transition>
      </div>
    </div>

    <!-- Modals -->
    <DocumentUpload 
      v-if="showUploadModal"
      @close="showUploadModal = false"
    />

    <ContributionDashboard 
      v-if="showContributionDashboard"
      @close="showContributionDashboard = false"
    />
  </div>
</template>

<style scoped>
/* Slide transition for detail panel */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
  opacity: 0;
}
</style>
