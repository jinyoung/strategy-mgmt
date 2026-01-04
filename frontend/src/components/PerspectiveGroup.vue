<script setup>
import { computed } from 'vue'

const props = defineProps({
  id: String,
  data: Object,
  selected: Boolean
})

const perspectiveConfig = {
  Financial: { 
    color: '#3b82f6', 
    bgColor: 'rgba(59, 130, 246, 0.06)',
    borderColor: 'rgba(59, 130, 246, 0.3)',
    icon: '💰', 
    label: '재무',
    labelEn: 'Financial'
  },
  Customer: { 
    color: '#8b5cf6', 
    bgColor: 'rgba(139, 92, 246, 0.06)',
    borderColor: 'rgba(139, 92, 246, 0.3)',
    icon: '👥', 
    label: '고객',
    labelEn: 'Customer'
  },
  Internal: { 
    color: '#10b981', 
    bgColor: 'rgba(16, 185, 129, 0.06)',
    borderColor: 'rgba(16, 185, 129, 0.3)',
    icon: '⚙️', 
    label: '내부',
    labelEn: 'Internal'
  },
  Learning: { 
    color: '#f59e0b', 
    bgColor: 'rgba(245, 158, 11, 0.06)',
    borderColor: 'rgba(245, 158, 11, 0.3)',
    icon: '📚', 
    label: '학습',
    labelEn: 'Learning'
  }
}

const config = computed(() => perspectiveConfig[props.data?.perspective] || perspectiveConfig.Financial)

// Initiatives and CSFs from data
const initiatives = computed(() => props.data?.initiatives || [])
const csfs = computed(() => props.data?.csfs || [])

// Column widths
const strategyWidth = computed(() => props.data?.strategyWidth || 600)
const initiativeWidth = computed(() => props.data?.initiativeWidth || 180)
const csfWidth = computed(() => props.data?.csfWidth || 180)
</script>

<template>
  <div 
    class="perspective-group"
    :style="{
      backgroundColor: config.bgColor,
      borderColor: config.borderColor,
      width: data?.width + 'px',
      height: data?.height + 'px'
    }"
  >
    <!-- Left Sidebar Label -->
    <div 
      class="group-sidebar"
      :style="{ backgroundColor: config.color }"
    >
      <div class="sidebar-content">
        <span class="sidebar-icon">{{ config.icon }}</span>
        <span class="sidebar-label">{{ config.label }}</span>
        <span class="sidebar-label-en">{{ config.labelEn }}</span>
        <div class="sidebar-count">{{ data?.nodeCount || 0 }}</div>
      </div>
    </div>

    <!-- Strategy Area (nodes are placed here by VueFlow) -->
    <div 
      class="strategy-area"
      :style="{ width: strategyWidth + 'px' }"
    >
      <!-- Strategy nodes are rendered here by VueFlow -->
    </div>

    <!-- Initiatives Column -->
    <div 
      class="info-column initiatives-column"
      :style="{ 
        left: (56 + strategyWidth) + 'px',
        width: initiativeWidth + 'px'
      }"
    >
      <ul v-if="initiatives.length > 0" class="info-list">
        <li v-for="(item, idx) in initiatives" :key="idx" class="info-item">
          {{ item }}
        </li>
      </ul>
      <div v-else class="empty-text">-</div>
    </div>

    <!-- CSFs Column -->
    <div 
      class="info-column csf-column"
      :style="{ 
        left: (56 + strategyWidth + initiativeWidth) + 'px',
        width: csfWidth + 'px'
      }"
    >
      <ul v-if="csfs.length > 0" class="info-list">
        <li v-for="(item, idx) in csfs" :key="idx" class="info-item">
          {{ item }}
        </li>
      </ul>
      <div v-else class="empty-text">-</div>
    </div>
  </div>
</template>

<style scoped>
.perspective-group {
  border: 2px dashed;
  border-radius: 12px;
  width: 100%;
  height: 100%;
  position: relative;
  padding-left: 56px;
  display: flex;
}

.group-sidebar {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 56px;
  border-radius: 10px 0 0 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.sidebar-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  color: white;
  padding: 12px 0;
}

.sidebar-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.sidebar-label {
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 1px;
}

.sidebar-label-en {
  font-size: 9px;
  font-weight: 500;
  opacity: 0.8;
}

.sidebar-count {
  background: rgba(255, 255, 255, 0.25);
  padding: 3px 10px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
  margin-top: 6px;
}

.strategy-area {
  flex-shrink: 0;
}

.info-column {
  position: absolute;
  top: 0;
  bottom: 0;
  border-left: 2px dashed rgba(100, 116, 139, 0.3);
  padding: 12px 16px;
  display: flex;
  align-items: flex-start;
  overflow: hidden;
}

.info-list {
  list-style: disc;
  padding-left: 18px;
  margin: 0;
  font-size: 12px;
  color: #334155;
}

.info-item {
  margin-bottom: 6px;
  line-height: 1.4;
}

.empty-text {
  color: #94a3b8;
  font-size: 12px;
  font-style: italic;
}
</style>
