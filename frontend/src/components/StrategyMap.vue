<script setup>
import { ref, watch, onMounted, nextTick, computed } from 'vue'
import { VueFlow, useVueFlow, MarkerType } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import { MiniMap } from '@vue-flow/minimap'
import { useStrategyStore } from '../stores/strategy'
import StrategyNode from './StrategyNode.vue'
import PerspectiveGroup from './PerspectiveGroup.vue'

const props = defineProps({
  perspective: String
})

const emit = defineEmits(['select'])

const store = useStrategyStore()

// Use a unique id for the VueFlow instance
const flowId = 'strategy-map-flow'
const { fitView, screenToFlowCoordinate } = useVueFlow({ id: flowId })

// State for creating new node
const pendingConnection = ref(null)
const showNewNodeModal = ref(false)
const newNodePosition = ref({ x: 0, y: 0 })

// State for deleting edge
const showDeleteEdgeModal = ref(false)
const edgeToDelete = ref(null)
const isDeletingEdge = ref(false)

const nodes = ref([])
const edges = ref([])
const isLoading = ref(false)

const nodeTypes = {
  strategy: StrategyNode,
  perspectiveGroup: PerspectiveGroup
}

const perspectiveColors = {
  Financial: '#3b82f6',
  Customer: '#8b5cf6',
  Internal: '#10b981',
  Learning: '#f59e0b'
}

// BSC perspective hierarchy (top to bottom)
const perspectiveOrder = ['Financial', 'Customer', 'Internal', 'Learning']

// BSC Layout positions
const perspectiveYPositions = {
  Financial: 0,
  Customer: 200,
  Internal: 400,
  Learning: 600
}

// Group configuration for layout
const groupConfig = {
  width: 800,
  height: 180,
  sidebarWidth: 56,  // left sidebar width
  paddingLeft: 30,   // padding for strategy nodes inside group (left)
  paddingRight: 50,  // extra padding on right side for breathing room
  paddingY: 30,      // vertical padding
  gap: 30            // gap between groups
}

const updateNodesFromGraph = () => {
  if (!store.graph.nodes || store.graph.nodes.length === 0) {
    // Show empty group placeholders
    const allNodes = []
    const perspectives = ['Financial', 'Customer', 'Internal', 'Learning']
    
    perspectives.forEach((perspective, index) => {
      allNodes.push({
        id: `group-${perspective}`,
        type: 'perspectiveGroup',
        position: { x: 0, y: index * (groupConfig.height + groupConfig.gap) },
        data: { 
          perspective, 
          width: groupConfig.width, 
          height: groupConfig.height,
          nodeCount: 0
        },
        draggable: false,
        selectable: true,
        style: { width: `${groupConfig.width}px`, height: `${groupConfig.height}px` }
      })
    })
    
    nodes.value = allNodes
    edges.value = []
    return
  }
  
  // Group strategy nodes by perspective
  const perspectiveGroups = {}
  store.graph.nodes.forEach(node => {
    const p = node.data.perspective
    if (!perspectiveGroups[p]) perspectiveGroups[p] = []
    perspectiveGroups[p].push(node)
  })
  
  const allNodes = []
  const perspectives = ['Financial', 'Customer', 'Internal', 'Learning']
  
  // First pass: calculate the maximum width needed across all groups
  let maxGroupWidth = groupConfig.width
  const nodeWidth = 220  // Width of strategy node
  perspectives.forEach(perspective => {
    const strategyNodes = perspectiveGroups[perspective] || []
    const nodeCount = strategyNodes.length
    // Calculate width: sidebar + left padding + (nodes * spacing) + node width + right padding
    const calculatedWidth = Math.max(
      groupConfig.width, 
      groupConfig.sidebarWidth + groupConfig.paddingLeft + (nodeCount > 0 ? (nodeCount - 1) * 240 + nodeWidth : 0) + groupConfig.paddingRight
    )
    maxGroupWidth = Math.max(maxGroupWidth, calculatedWidth)
  })
  
  // Second pass: create groups with uniform width
  perspectives.forEach((perspective, groupIndex) => {
    const strategyNodes = perspectiveGroups[perspective] || []
    const nodeCount = strategyNodes.length
    const groupY = groupIndex * (groupConfig.height + groupConfig.gap)
    
    // Create group node with uniform width
    allNodes.push({
      id: `group-${perspective}`,
      type: 'perspectiveGroup',
      position: { x: 0, y: groupY },
      data: { 
        perspective, 
        width: maxGroupWidth, 
        height: groupConfig.height,
        nodeCount
      },
      draggable: false,
      selectable: true,
      zIndex: -1,  // Behind strategy nodes
      style: { width: `${maxGroupWidth}px`, height: `${groupConfig.height}px` }
    })
    
    // Create strategy nodes inside group
    strategyNodes.forEach((node, indexInGroup) => {
      // Use stored position or calculate default position inside group
      const storedX = node.position?.x
      const storedY = node.position?.y
      
      // Check if position is within expected group range
      const expectedY = groupY
      const isInGroup = storedY !== undefined && 
                        storedY >= expectedY - 50 && 
                        storedY <= expectedY + groupConfig.height + 50
      
      // Add sidebarWidth to X position for left sidebar layout
      const x = isInGroup && storedX !== undefined 
        ? storedX 
        : groupConfig.sidebarWidth + groupConfig.paddingLeft + indexInGroup * 240
      const y = isInGroup && storedY !== undefined 
        ? storedY 
        : groupY + groupConfig.paddingY
      
      allNodes.push({
        id: node.id,
        type: 'strategy',
        position: { x, y },
        data: node.data,
        draggable: true,
        connectable: true,
        zIndex: 1
      })
    })
  })
  
  nodes.value = allNodes
  
  edges.value = store.graph.edges.map(edge => {
    // CHILD_OF: child -> parent (arrow points from child to parent, upward)
    // Visual: child (top handle) -> parent (bottom handle)
    const isChildOf = edge.label === 'CHILD_OF'
    
    return {
      id: edge.id,
      source: edge.source,  // child
      target: edge.target,  // parent
      sourceHandle: isChildOf ? 'target' : 'source',  // child's top handle for CHILD_OF
      targetHandle: isChildOf ? 'source' : 'target',  // parent's bottom handle for CHILD_OF
      type: 'smoothstep',
      animated: false,
      selectable: true,
      style: { stroke: '#94a3b8', strokeWidth: 2, cursor: 'pointer' },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: '#94a3b8'
      },
      label: isChildOf ? '' : edge.label,
      labelStyle: { cursor: 'pointer' },
      zIndex: 0,
      data: { sourceId: edge.source, targetId: edge.target, label: edge.label }
    }
  })
}

const loadGraph = async () => {
  if (isLoading.value) return
  isLoading.value = true
  
  try {
    await store.fetchGraph(props.perspective || null)
    updateNodesFromGraph()
    
    // Recalculate group bounds after loading
    await nextTick()
    recalculateGroups()
    
    // Fit view after nodes are loaded with a proper delay
    setTimeout(() => {
      if (nodes.value.length > 0) {
        fitView({ padding: 0.3, duration: 500, maxZoom: 1.5 })
      }
    }, 200)
  } finally {
    isLoading.value = false
  }
}

// Watch for perspective changes
watch(() => props.perspective, () => {
  loadGraph()
})

// Watch for graph data changes (but don't trigger new fetch)
watch(() => store.graph.nodes, (newNodes, oldNodes) => {
  // Only update if nodes actually changed and we're not currently loading
  if (!isLoading.value && JSON.stringify(newNodes) !== JSON.stringify(oldNodes)) {
    updateNodesFromGraph()
  }
}, { deep: true })

onMounted(() => {
  loadGraph()
})

const onNodeClick = (event) => {
  const node = nodes.value.find(n => n.id === event.node.id)
  if (node) {
    emit('select', { id: node.id, ...node.data })
  }
}

// Handle new connections between nodes (event-based)
const handleConnect = async (connection) => {
  console.log('Connect:', connection)
  
  // Determine parent/child based on perspective hierarchy
  const sourceNode = nodes.value.find(n => n.id === connection.source)
  const targetNode = nodes.value.find(n => n.id === connection.target)
  
  if (!sourceNode || !targetNode) return
  
  const sourceIndex = perspectiveOrder.indexOf(sourceNode.data?.perspective)
  const targetIndex = perspectiveOrder.indexOf(targetNode.data?.perspective)
  
  let parentId, childId
  if (sourceIndex <= targetIndex) {
    parentId = connection.source
    childId = connection.target
  } else {
    parentId = connection.target
    childId = connection.source
  }
  
  // Check if edge already exists
  const edgeExists = edges.value.some(e => 
    (e.source === childId && e.target === parentId) ||
    (e.source === parentId && e.target === childId)
  )
  
  if (edgeExists) return
  
  try {
    const response = await fetch('http://localhost:8000/api/strategies/relations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_id: childId,
        target_id: parentId,
        relation_type: 'CHILD_OF'
      })
    })
    
    if (response.ok) {
      const newEdge = {
        id: `${childId}-${parentId}`,
        source: childId,
        target: parentId,
        sourceHandle: 'target',
        targetHandle: 'source',
        type: 'smoothstep',
        animated: false,
        selectable: true,
        style: { stroke: '#94a3b8', strokeWidth: 2, cursor: 'pointer' },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: '#94a3b8'
        },
        label: '',
        zIndex: 0,
        data: { sourceId: childId, targetId: parentId, label: 'CHILD_OF' }
      }
      edges.value = [...edges.value, newEdge]
      
      await nextTick()
      recalculateGroups()
    }
  } catch (error) {
    console.error('Error creating relation:', error)
  }
}

// Recalculate group bounds to contain all strategy nodes
// Groups are always packed tightly - no gaps between them
// All groups have the same width (widest group's width)
// Called only on drag stop to avoid recursion issues
const recalculateGroups = () => {
  const perspectives = ['Financial', 'Customer', 'Internal', 'Learning']
  const sidebarWidth = 56  // Left sidebar width
  const paddingLeft = 30
  const paddingRight = 50  // Extra right padding for breathing room
  const paddingY = 30
  const nodeWidth = 220
  const nodeHeight = 140
  const minGroupWidth = 600
  const minGroupHeight = 180
  const groupGap = 30
  
  // Get all strategy nodes grouped by perspective
  const strategyNodes = nodes.value.filter(n => n.type === 'strategy')
  const groupedByPerspective = {}
  
  perspectives.forEach(p => {
    groupedByPerspective[p] = strategyNodes.filter(n => n.data?.perspective === p)
  })
  
  // First pass: calculate relative positions within each perspective
  const perspectiveBounds = {}
  let maxGroupWidth = minGroupWidth
  
  perspectives.forEach(perspective => {
    const perspectiveNodes = groupedByPerspective[perspective]
    
    if (perspectiveNodes.length === 0) {
      perspectiveBounds[perspective] = {
        relativeNodes: [],
        contentWidth: 0,
        contentHeight: 0,
        groupWidth: minGroupWidth,
        groupHeight: minGroupHeight,
        nodeCount: 0
      }
      return
    }
    
    // Calculate bounding box
    let minX = Infinity, maxX = -Infinity
    let minY = Infinity, maxY = -Infinity
    
    perspectiveNodes.forEach(node => {
      minX = Math.min(minX, node.position.x)
      maxX = Math.max(maxX, node.position.x + nodeWidth)
      minY = Math.min(minY, node.position.y)
      maxY = Math.max(maxY, node.position.y + nodeHeight)
    })
    
    // Store relative positions (relative to group's content area start)
    const relativeNodes = perspectiveNodes.map(node => ({
      node,
      relativeX: node.position.x - minX,
      relativeY: node.position.y - minY
    }))
    
    const contentWidth = maxX - minX
    const contentHeight = maxY - minY
    // Group width: sidebar + left padding + content + right padding
    const groupWidth = Math.max(minGroupWidth, sidebarWidth + paddingLeft + contentWidth + paddingRight)
    
    // Track the maximum width
    maxGroupWidth = Math.max(maxGroupWidth, groupWidth)
    
    perspectiveBounds[perspective] = {
      relativeNodes,
      contentWidth,
      contentHeight,
      groupWidth,
      groupHeight: Math.max(minGroupHeight, contentHeight + paddingY * 2),
      nodeCount: perspectiveNodes.length
    }
  })
  
  // Second pass: position groups sequentially from top, all with same width
  let currentY = 0
  
  perspectives.forEach(perspective => {
    const bounds = perspectiveBounds[perspective]
    const groupNode = nodes.value.find(n => n.id === `group-${perspective}`)
    
    if (!groupNode) return
    
    // Group always starts at currentY (packed tightly)
    const groupX = 0
    const groupY = currentY
    
    // Update group position and size (use maxGroupWidth for all)
    groupNode.position = { x: groupX, y: groupY }
    groupNode.style = { width: `${maxGroupWidth}px`, height: `${bounds.groupHeight}px` }
    groupNode.data.width = maxGroupWidth
    groupNode.data.height = bounds.groupHeight
    groupNode.data.nodeCount = bounds.nodeCount
    
    // Position nodes relative to the group (add sidebarWidth to X)
    if (bounds.relativeNodes.length > 0) {
      const nodeStartX = groupX + sidebarWidth + paddingLeft
      const nodeStartY = groupY + paddingY
      
      bounds.relativeNodes.forEach(({ node, relativeX, relativeY }) => {
        node.position.x = nodeStartX + relativeX
        node.position.y = nodeStartY + relativeY
      })
    }
    
    // Next group starts after this one
    currentY = groupY + bounds.groupHeight + groupGap
  })
}

// Handle node drag end - save position and recalculate groups
const handleNodeDragStop = (event) => {
  const node = event.node
  
  // Skip group nodes
  if (node.type === 'perspectiveGroup') return
  
  // Save position to backend
  store.updateStrategy(node.id, {
    position_x: node.position.x,
    position_y: node.position.y
  })
  
  // Recalculate group bounds
  recalculateGroups()
}

// Handle edge click - show delete confirmation
const handleEdgeClick = (event) => {
  const edge = event.edge
  if (!edge) return
  
  edgeToDelete.value = {
    id: edge.id,
    sourceId: edge.data?.sourceId || edge.source,
    targetId: edge.data?.targetId || edge.target,
    label: edge.data?.label || edge.label || 'CHILD_OF'
  }
  showDeleteEdgeModal.value = true
}

// Delete the selected edge
const deleteEdge = async () => {
  if (!edgeToDelete.value) return
  
  isDeletingEdge.value = true
  
  try {
    const response = await fetch(
      `http://localhost:8000/api/strategies/relations/${edgeToDelete.value.sourceId}/${edgeToDelete.value.targetId}`,
      { method: 'DELETE' }
    )
    
    if (!response.ok) {
      throw new Error('Failed to delete relation')
    }
    
    // Remove edge from local state
    edges.value = edges.value.filter(e => e.id !== edgeToDelete.value.id)
    
    showDeleteEdgeModal.value = false
    edgeToDelete.value = null
  } catch (error) {
    console.error('Error deleting edge:', error)
    alert('연결선 삭제에 실패했습니다.')
  } finally {
    isDeletingEdge.value = false
  }
}

// Cancel edge deletion
const cancelDeleteEdge = () => {
  showDeleteEdgeModal.value = false
  edgeToDelete.value = null
}

// Debounced group recalculation during drag (visual feedback only, no node position changes)
let dragRecalcTimeout = null
const handleNodeDrag = (event) => {
  if (event.node.type === 'perspectiveGroup') return
  
  // Debounce to prevent excessive recalculations
  if (dragRecalcTimeout) clearTimeout(dragRecalcTimeout)
  dragRecalcTimeout = setTimeout(() => {
    recalculateGroupBoundsOnly()
  }, 50)
}

// Lightweight version that only adjusts group bounds during drag
// Doesn't move nodes (to avoid recursion), but shows visual feedback
// All groups have the same width (widest group's width)
const recalculateGroupBoundsOnly = () => {
  const perspectives = ['Financial', 'Customer', 'Internal', 'Learning']
  const sidebarWidth = 56
  const paddingLeft = 30
  const paddingRight = 50  // Extra right padding for breathing room
  const paddingY = 30
  const nodeWidth = 220
  const nodeHeight = 140
  const minGroupWidth = 600
  const minGroupHeight = 180
  const groupGap = 30
  
  const strategyNodes = nodes.value.filter(n => n.type === 'strategy')
  
  // Calculate bounds for each perspective
  const groupBounds = []
  let maxGroupWidth = minGroupWidth
  
  perspectives.forEach(perspective => {
    const perspectiveNodes = strategyNodes.filter(n => n.data?.perspective === perspective)
    const groupNode = nodes.value.find(n => n.id === `group-${perspective}`)
    
    if (!groupNode) return
    
    if (perspectiveNodes.length === 0) {
      groupBounds.push({
        groupNode,
        width: minGroupWidth,
        height: minGroupHeight,
        nodeCount: 0
      })
      return
    }
    
    // Calculate bounding box
    let minX = Infinity, maxX = -Infinity
    let minY = Infinity, maxY = -Infinity
    
    perspectiveNodes.forEach(node => {
      minX = Math.min(minX, node.position.x)
      maxX = Math.max(maxX, node.position.x + nodeWidth)
      minY = Math.min(minY, node.position.y)
      maxY = Math.max(maxY, node.position.y + nodeHeight)
    })
    
    // Calculate group size to contain nodes (sidebarWidth for left side, extra padding on right)
    const contentWidth = maxX - minX
    const newWidth = Math.max(minGroupWidth, sidebarWidth + paddingLeft + contentWidth + paddingRight)
    const newHeight = Math.max(minGroupHeight, maxY - minY + paddingY * 2)
    const newX = minX - sidebarWidth - paddingLeft
    const newY = minY - paddingY
    
    // Track the maximum width
    maxGroupWidth = Math.max(maxGroupWidth, newWidth)
    
    groupBounds.push({
      groupNode,
      x: newX,
      y: newY,
      width: newWidth,
      height: newHeight,
      nodeCount: perspectiveNodes.length
    })
  })
  
  // Pack groups vertically (adjust Y positions to remove gaps)
  // All groups use the same width (maxGroupWidth)
  let currentY = 0
  
  groupBounds.forEach(bounds => {
    const { groupNode, height, nodeCount } = bounds
    
    // For groups with nodes, check if they need to move up
    if (nodeCount > 0 && bounds.y !== undefined) {
      // Position group to contain nodes, but ensure it's not above currentY
      const groupY = Math.max(currentY, bounds.y)
      groupNode.position = { x: bounds.x, y: groupY }
    } else {
      // Empty group - position at currentY
      groupNode.position = { x: 0, y: currentY }
    }
    
    // Use maxGroupWidth for all groups
    groupNode.style = { width: `${maxGroupWidth}px`, height: `${height}px` }
    groupNode.data.width = maxGroupWidth
    groupNode.data.height = height
    groupNode.data.nodeCount = nodeCount
    
    // Next group starts after this one
    currentY = groupNode.position.y + height + groupGap
  })
}

// Track connection start to know source node
const connectionSource = ref(null)

const handleConnectStart = (event) => {
  // event contains { nodeId, handleId, handleType }
  connectionSource.value = event.nodeId
}

const handleConnectEnd = async (event) => {
  const currentSource = connectionSource.value
  // Reset connection source immediately to prevent race conditions
  connectionSource.value = null
  
  if (!currentSource) return
  
  // Check if the connection ended on a node handle or node
  const targetHandle = event.target?.closest('.vue-flow__handle')
  const targetNodeElement = event.target?.closest('.vue-flow__node')
  
  if (targetHandle) {
    // If dropped on a handle, VueFlow's handleConnect will take care of it
    return
  }
  
  if (targetNodeElement) {
    // Dropped on a node (but not on a handle) - create connection to that node
    const targetNodeId = targetNodeElement.getAttribute('data-id')
    
    if (!targetNodeId || targetNodeId === currentSource) {
      return // Invalid target, don't create new node
    }
    
    const sourceNode = nodes.value.find(n => n.id === currentSource)
    const targetNode = nodes.value.find(n => n.id === targetNodeId)
    
    // Skip if source or target is a group node
    if (!sourceNode || sourceNode.type === 'perspectiveGroup') {
      return
    }
    
    if (!targetNode || targetNode.type === 'perspectiveGroup') {
      return // Dropped on group - don't create new node
    }
    
    // Check if edge already exists
    const edgeExists = edges.value.some(e => 
      (e.source === currentSource && e.target === targetNodeId) ||
      (e.source === targetNodeId && e.target === currentSource)
    )
    
    if (edgeExists) {
      console.log('Edge already exists between these nodes')
      return
    }
    
    // Determine the relationship direction based on perspective hierarchy
    const sourceIndex = perspectiveOrder.indexOf(sourceNode.data?.perspective)
    const targetIndex = perspectiveOrder.indexOf(targetNode.data?.perspective)
    
    // Source (parent) should be at same or higher level than target (child)
    let parentId, childId
    
    if (sourceIndex <= targetIndex) {
      parentId = currentSource
      childId = targetNodeId
    } else {
      parentId = targetNodeId
      childId = currentSource
    }
    
    try {
      const response = await fetch('http://localhost:8000/api/strategies/relations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          source_id: childId,
          target_id: parentId,
          relation_type: 'CHILD_OF'
        })
      })
      
      if (response.ok) {
        const newEdge = {
          id: `${childId}-${parentId}`,
          source: childId,
          target: parentId,
          sourceHandle: 'target',
          targetHandle: 'source',
          type: 'smoothstep',
          animated: false,
          selectable: true,
          style: { stroke: '#94a3b8', strokeWidth: 2, cursor: 'pointer' },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            color: '#94a3b8'
          },
          label: '',
          zIndex: 0,
          data: { sourceId: childId, targetId: parentId, label: 'CHILD_OF' }
        }
        edges.value = [...edges.value, newEdge]
        
        // Recalculate groups after adding edge
        await nextTick()
        recalculateGroups()
      }
    } catch (error) {
      console.error('Error creating relation:', error)
    }
    
    // Don't show modal - we handled the connection
    return
  }
  
  // Connection ended on empty space - create new node
  const { clientX, clientY } = event
  const position = screenToFlowCoordinate({ x: clientX, y: clientY })
  
  const sourceNode = nodes.value.find(n => n.id === currentSource)
  
  if (sourceNode && sourceNode.type !== 'perspectiveGroup') {
    newNodePosition.value = position
    pendingConnection.value = { 
      parentId: currentSource, 
      parentPerspective: sourceNode.data.perspective 
    }
    showNewNodeModal.value = true
  }
}

// New node form
const newNodeName = ref('')
const newNodePerspective = ref('Financial')

// Get available perspectives based on parent's perspective
const availablePerspectives = computed(() => {
  if (!pendingConnection.value) return perspectiveOrder
  
  const parentPerspective = pendingConnection.value.parentPerspective
  const parentIndex = perspectiveOrder.indexOf(parentPerspective)
  
  // Return perspectives at same level or below (child strategies should be same or lower level)
  return perspectiveOrder.slice(parentIndex)
})

// Set default perspective when modal opens
watch(showNewNodeModal, (isOpen) => {
  if (isOpen && pendingConnection.value) {
    // Default to parent's perspective or next level down
    const parentPerspective = pendingConnection.value.parentPerspective
    const parentIndex = perspectiveOrder.indexOf(parentPerspective)
    // Default to next level if available, otherwise same level
    newNodePerspective.value = perspectiveOrder[Math.min(parentIndex + 1, perspectiveOrder.length - 1)]
  }
})

const isCreatingNode = ref(false)

const createNewChildNode = async () => {
  if (!newNodeName.value.trim() || !pendingConnection.value || isCreatingNode.value) return
  
  isCreatingNode.value = true
  
  try {
    // Create new strategy via direct API call to avoid multiple graph refreshes
    const response = await fetch('/api/strategies/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: newNodeName.value,
        perspective: newNodePerspective.value,
        description: ''
      })
    })
    const newStrategy = await response.json()
    
    // Update position
    await fetch(`/api/strategies/${newStrategy.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        position_x: newNodePosition.value.x,
        position_y: newNodePosition.value.y
      })
    })
    
    // Create CHILD_OF relationship
    await fetch('/api/strategies/relations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_id: newStrategy.id,
        target_id: pendingConnection.value.parentId,
        relation_type: 'CHILD_OF'
      })
    })
    
    // Reset form
    newNodeName.value = ''
    showNewNodeModal.value = false
    pendingConnection.value = null
    
    // Single graph refresh at the end
    await loadGraph()
  } catch (e) {
    console.error('Failed to create child node:', e)
  } finally {
    isCreatingNode.value = false
  }
}

const cancelNewNode = () => {
  showNewNodeModal.value = false
  pendingConnection.value = null
  newNodeName.value = ''
}

// MiniMap node color - hide group nodes (transparent), show only strategy nodes
const nodeColor = (node) => {
  if (node.type === 'perspectiveGroup') return 'transparent'
  return perspectiveColors[node.data?.perspective] || '#64748b'
}

// Expose refresh method
const refreshGraph = () => loadGraph()
defineExpose({ refreshGraph })
</script>

<template>
  <div class="strategy-map-container">
    <!-- Grid Pattern -->
    <div 
      class="absolute inset-0 opacity-40 pointer-events-none"
      style="background-image: radial-gradient(circle, #cbd5e1 1px, transparent 1px); background-size: 20px 20px; z-index: 0;"
    />
    
    <VueFlow 
      :id="flowId"
      v-model:nodes="nodes" 
      v-model:edges="edges"
      :node-types="nodeTypes"
      :default-edge-options="{ type: 'smoothstep' }"
      :connection-mode="'loose'"
      :snap-to-grid="true"
      :snap-grid="[20, 20]"
      :fit-view-on-init="true"
      :default-viewport="{ x: 0, y: 0, zoom: 1 }"
      :min-zoom="0.2"
      :max-zoom="2"
      @node-click="onNodeClick"
      @edge-click="handleEdgeClick"
      @connect="handleConnect"
      @connect-start="handleConnectStart"
      @connect-end="handleConnectEnd"
      @node-drag="handleNodeDrag"
      @node-drag-stop="handleNodeDragStop"
      class="strategy-flow"
    >
      <Background pattern-color="#e2e8f0" :gap="20" />
      <Controls position="bottom-left" />
      <MiniMap 
        position="bottom-right" 
        :node-color="nodeColor"
        :node-stroke-color="nodeColor"
        :pannable="true"
        :zoomable="true"
      />
      
      <!-- Empty State -->
      <template v-if="nodes.length === 0 && !isLoading">
        <div class="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div class="text-center">
            <div class="w-16 h-16 mx-auto mb-4 rounded-full bg-slate-100 flex items-center justify-center">
              <svg class="w-8 h-8 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2" />
              </svg>
            </div>
            <h3 class="text-lg font-medium text-slate-700 mb-1">전략 맵이 비어있습니다</h3>
            <p class="text-sm text-slate-500">샘플 데이터를 로드하거나 전략을 추가하세요</p>
          </div>
        </div>
      </template>
      
      <!-- Loading -->
      <template v-if="isLoading">
        <div class="absolute inset-0 flex items-center justify-center bg-white/50">
          <div class="spinner"></div>
        </div>
      </template>
    </VueFlow>

    <!-- Tip -->
    <div class="absolute top-4 right-4 bg-blue-50 border border-blue-200 rounded-lg px-3 py-2 text-xs text-blue-700">
      💡 하단 핸들을 빈 공간에 드래그하여 하위 전략 추가
    </div>

    <!-- New Node Modal -->
    <div 
      v-if="showNewNodeModal" 
      class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      @click.self="cancelNewNode"
    >
      <div class="bg-white rounded-xl shadow-2xl p-6 w-[400px] max-w-[90vw]">
        <h3 class="text-lg font-semibold text-slate-800 mb-4">하위 전략 추가</h3>
        
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">전략명</label>
            <input 
              v-model="newNodeName"
              type="text"
              class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              placeholder="새 전략 이름을 입력하세요"
              @keyup.enter="createNewChildNode"
              autofocus
            />
          </div>
          
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">관점 (Perspective)</label>
            <select 
              v-model="newNodePerspective"
              class="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            >
              <option v-if="availablePerspectives.includes('Financial')" value="Financial">💰 재무 (Financial)</option>
              <option v-if="availablePerspectives.includes('Customer')" value="Customer">👥 고객 (Customer)</option>
              <option v-if="availablePerspectives.includes('Internal')" value="Internal">⚙️ 내부프로세스 (Internal)</option>
              <option v-if="availablePerspectives.includes('Learning')" value="Learning">📚 학습과 성장 (Learning)</option>
            </select>
            <p class="text-xs text-slate-500 mt-1">
              상위 전략({{ pendingConnection?.parentPerspective }}) 이하의 관점만 선택 가능
            </p>
          </div>
        </div>
        
        <div class="flex justify-end gap-3 mt-6">
          <button 
            @click="cancelNewNode"
            :disabled="isCreatingNode"
            class="px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 rounded-lg transition-colors disabled:opacity-50"
          >
            취소
          </button>
          <button 
            @click="createNewChildNode"
            :disabled="!newNodeName.trim() || isCreatingNode"
            class="px-4 py-2 text-sm font-medium text-white bg-blue-500 hover:bg-blue-600 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            <svg v-if="isCreatingNode" class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            {{ isCreatingNode ? '추가 중...' : '추가' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Edge Modal -->
    <div 
      v-if="showDeleteEdgeModal" 
      class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      @click.self="cancelDeleteEdge"
    >
      <div class="bg-white rounded-xl shadow-2xl p-6 w-[400px] max-w-[90vw]">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-red-100 rounded-full flex items-center justify-center">
            <svg class="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </div>
          <h3 class="text-lg font-semibold text-slate-800">연결선 삭제</h3>
        </div>
        
        <p class="text-slate-600 mb-6">
          이 연결선을 삭제하시겠습니까?<br/>
          <span class="text-sm text-slate-500">
            ({{ edgeToDelete?.label || 'CHILD_OF' }} 관계)
          </span>
        </p>
        
        <div class="flex justify-end gap-3">
          <button 
            @click="cancelDeleteEdge"
            :disabled="isDeletingEdge"
            class="px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 rounded-lg transition-colors disabled:opacity-50"
          >
            취소
          </button>
          <button 
            @click="deleteEdge"
            :disabled="isDeletingEdge"
            class="px-4 py-2 text-sm font-medium text-white bg-red-500 hover:bg-red-600 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            <svg v-if="isDeletingEdge" class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            {{ isDeletingEdge ? '삭제 중...' : '삭제' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.strategy-map-container {
  width: 100%;
  height: 100%;
  position: relative;
  background: #f8fafc;
}

.strategy-flow {
  width: 100%;
  height: 100%;
}

.strategy-flow .vue-flow__node {
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
}

/* Group node styles */
.strategy-flow .vue-flow__node-perspectiveGroup {
  z-index: -1 !important;
  pointer-events: none;
}

.strategy-flow .vue-flow__node-perspectiveGroup .perspective-group {
  pointer-events: auto;
}

/* Handle styles - positioned correctly */
.strategy-flow .vue-flow__handle {
  width: 12px !important;
  height: 12px !important;
  background: #3b82f6 !important;
  border: 2px solid white !important;
  border-radius: 50% !important;
  z-index: 10;
}

.strategy-flow .vue-flow__handle-top {
  top: -6px !important;
}

.strategy-flow .vue-flow__handle-bottom {
  bottom: -6px !important;
}

.strategy-flow .vue-flow__handle:hover {
  transform: scale(1.3);
  background: #2563eb !important;
}

/* Connection line style */
.strategy-flow .vue-flow__connection-line {
  stroke: #3b82f6;
  stroke-width: 2;
}

.strategy-flow .vue-flow__controls {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.strategy-flow .vue-flow__controls-button {
  background: white;
  border-bottom: 1px solid #e2e8f0;
}

.strategy-flow .vue-flow__controls-button:hover {
  background: #f8fafc;
}

.strategy-flow .vue-flow__minimap {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.strategy-flow .vue-flow__edge-path {
  stroke-width: 2;
}

.strategy-flow .vue-flow__edge:hover .vue-flow__edge-path {
  stroke: #3b82f6;
  stroke-width: 3;
}

/* Ensure viewport container fills available space */
.strategy-flow .vue-flow__viewport {
  width: 100%;
  height: 100%;
}

.strategy-flow .vue-flow__container {
  width: 100%;
  height: 100%;
}
</style>
