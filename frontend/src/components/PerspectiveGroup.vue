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
</style>
