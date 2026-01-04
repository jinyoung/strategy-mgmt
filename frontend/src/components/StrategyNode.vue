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

// Perspective-based colors (matching perspective group sidebar colors)
const bgColor = computed(() => {
  const colors = {
    Financial: 'bg-blue-500',      // #3b82f6
    Customer: 'bg-violet-500',     // #8b5cf6
    Internal: 'bg-emerald-500',    // #10b981
    Learning: 'bg-amber-500'       // #f59e0b
  }
  return colors[props.data.perspective] || 'bg-slate-500'
})

const hoverBgColor = computed(() => {
  const colors = {
    Financial: 'hover:bg-blue-600',
    Customer: 'hover:bg-violet-600',
    Internal: 'hover:bg-emerald-600',
    Learning: 'hover:bg-amber-600'
  }
  return colors[props.data.perspective] || 'hover:bg-slate-400'
})
</script>

<template>
  <div 
    :class="[
      'ellipse-node',
      bgColor,
      hoverBgColor,
      'transition-all duration-200 cursor-pointer'
    ]"
  >
    <!-- 8 Handles for flexible connections -->
    
    <!-- Top (12 o'clock) -->
    <Handle id="top" type="source" :position="Position.Top" class="handle-top" />
    <Handle id="top-target" type="target" :position="Position.Top" class="handle-top" />
    
    <!-- Top-Right -->
    <Handle id="top-right" type="source" :position="Position.Top" class="handle-top-right" />
    <Handle id="top-right-target" type="target" :position="Position.Top" class="handle-top-right" />
    
    <!-- Right (3 o'clock) -->
    <Handle id="right" type="source" :position="Position.Right" class="handle-right" />
    <Handle id="right-target" type="target" :position="Position.Right" class="handle-right" />
    
    <!-- Bottom-Right -->
    <Handle id="bottom-right" type="source" :position="Position.Bottom" class="handle-bottom-right" />
    <Handle id="bottom-right-target" type="target" :position="Position.Bottom" class="handle-bottom-right" />
    
    <!-- Bottom (6 o'clock) -->
    <Handle id="bottom" type="source" :position="Position.Bottom" class="handle-bottom" />
    <Handle id="bottom-target" type="target" :position="Position.Bottom" class="handle-bottom" />
    
    <!-- Bottom-Left -->
    <Handle id="bottom-left" type="source" :position="Position.Bottom" class="handle-bottom-left" />
    <Handle id="bottom-left-target" type="target" :position="Position.Bottom" class="handle-bottom-left" />
    
    <!-- Left (9 o'clock) -->
    <Handle id="left" type="source" :position="Position.Left" class="handle-left" />
    <Handle id="left-target" type="target" :position="Position.Left" class="handle-left" />
    
    <!-- Top-Left -->
    <Handle id="top-left" type="source" :position="Position.Top" class="handle-top-left" />
    <Handle id="top-left-target" type="target" :position="Position.Top" class="handle-top-left" />
    
    <!-- Node Content -->
    <div class="ellipse-content">
      <span class="ellipse-text">{{ data.name }}</span>
      <span v-if="achievementRate > 0" class="ellipse-rate">{{ Math.round(achievementRate) }}%</span>
    </div>
  </div>
</template>

<style scoped>
.ellipse-node {
  width: 140px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border: 2px solid rgba(255, 255, 255, 0.2);
  position: relative;
}

.ellipse-node:hover {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
  transform: scale(1.05);
}

.ellipse-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 8px 12px;
  max-width: 120px;
  pointer-events: none;
}

.ellipse-text {
  color: white;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.3;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.ellipse-rate {
  color: rgba(255, 255, 255, 0.85);
  font-size: 10px;
  font-weight: 500;
  margin-top: 2px;
}

/* Base handle styles */
:deep(.vue-flow__handle) {
  width: 10px !important;
  height: 10px !important;
  min-width: 10px !important;
  min-height: 10px !important;
  background: #3b82f6 !important;
  border: 2px solid white !important;
  border-radius: 50% !important;
  opacity: 0;
  transition: opacity 0.2s, background 0.2s;
  cursor: crosshair !important;
  pointer-events: all !important;
}

:deep(.vue-flow__handle:hover) {
  background: #1d4ed8 !important;
  transform: scale(1.3);
}

.ellipse-node:hover :deep(.vue-flow__handle) {
  opacity: 1;
}

/* 
 * Handle positions calculated for 140x80 ellipse
 * Ellipse parametric: x = 70 + 70*cos(t), y = 40 + 40*sin(t)
 * Diagonal handles at t = 315°, 45°, 135°, 225° 
 * cos(45°) = 0.707, sin(45°) = 0.707
 * Diagonal x offset: 70 * 0.707 = 49.5px → corner at ~20px from edge
 * Diagonal y offset: 40 * 0.707 = 28.3px → corner at ~12px from edge
 */

:deep(.handle-top) {
  left: 50% !important;
  top: 0 !important;
  transform: translate(-50%, -50%) !important;
}

:deep(.handle-top-right) {
  left: auto !important;
  right: 15px !important;
  top: 7px !important;
  transform: translate(50%, -50%) !important;
}

:deep(.handle-right) {
  right: 0 !important;
  left: auto !important;
  top: 50% !important;
  transform: translate(50%, -50%) !important;
}

:deep(.handle-bottom-right) {
  left: auto !important;
  right: 15px !important;
  top: auto !important;
  bottom: 7px !important;
  transform: translate(50%, 50%) !important;
}

:deep(.handle-bottom) {
  left: 50% !important;
  top: auto !important;
  bottom: 0 !important;
  transform: translate(-50%, 50%) !important;
}

:deep(.handle-bottom-left) {
  left: 15px !important;
  right: auto !important;
  top: auto !important;
  bottom: 7px !important;
  transform: translate(-50%, 50%) !important;
}

:deep(.handle-left) {
  left: 0 !important;
  right: auto !important;
  top: 50% !important;
  transform: translate(-50%, -50%) !important;
}

:deep(.handle-top-left) {
  left: 15px !important;
  right: auto !important;
  top: 7px !important;
  transform: translate(-50%, -50%) !important;
}
</style>
