<script setup>
import { computed } from 'vue'

const props = defineProps({
  id: String,
  data: Object
})

const strategyWidth = computed(() => props.data?.strategyWidth || 600)
const initiativeWidth = computed(() => props.data?.initiativeWidth || 180)
const csfWidth = computed(() => props.data?.csfWidth || 180)
const totalWidth = computed(() => props.data?.width || 960)
</script>

<template>
  <div 
    class="header-group"
    :style="{ width: totalWidth + 'px' }"
  >
    <div class="header-sidebar"></div>
    <div class="header-column header-strategy" :style="{ width: strategyWidth + 'px' }">
      전 략
    </div>
    <div class="header-column header-initiative" :style="{ width: initiativeWidth + 'px' }">
      이니셔티브
    </div>
    <div class="header-column header-csf" :style="{ width: csfWidth + 'px' }">
      CSFs
    </div>
  </div>
</template>

<style scoped>
.header-group {
  display: flex;
  height: 50px;
  background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 100%);
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.header-sidebar {
  width: 56px;
  flex-shrink: 0;
  background: rgba(0, 0, 0, 0.1);
}

.header-column {
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 15px;
  letter-spacing: 2px;
  border-left: 1px solid rgba(255, 255, 255, 0.2);
}

.header-strategy {
  flex: 1;
  border-left: none;
}

.header-initiative {
  background: rgba(255, 255, 255, 0.05);
}

.header-csf {
  background: rgba(255, 255, 255, 0.1);
}
</style>

