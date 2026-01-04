import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const api = axios.create({
  baseURL: '/api'
})

export const useStrategyStore = defineStore('strategy', () => {
  // State
  const strategies = ref([])
  const graph = ref({ nodes: [], edges: [] })
  const initiatives = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const strategiesByPerspective = computed(() => {
    const grouped = {
      Financial: [],
      Customer: [],
      Internal: [],
      Learning: []
    }
    strategies.value.forEach(s => {
      if (grouped[s.perspective]) {
        grouped[s.perspective].push(s)
      }
    })
    return grouped
  })

  // Actions
  async function fetchStrategies(perspective = null) {
    loading.value = true
    error.value = null
    try {
      const params = perspective ? { perspective } : {}
      const response = await api.get('/strategies/', { params })
      strategies.value = response.data
    } catch (e) {
      error.value = e.message
      console.error('Failed to fetch strategies:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchGraph(perspective = null) {
    loading.value = true
    error.value = null
    try {
      const params = perspective ? { perspective } : {}
      const response = await api.get('/strategies/graph', { params })
      graph.value = response.data
      console.log('Fetched graph:', graph.value)
    } catch (e) {
      error.value = e.message
      console.error('Failed to fetch graph:', e)
    } finally {
      loading.value = false
    }
  }

  async function createStrategy(data) {
    loading.value = true
    try {
      const response = await api.post('/strategies/', data)
      strategies.value.push(response.data)
      // Refresh graph after creating
      await fetchGraph()
      await fetchStrategies()
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  async function updateStrategy(id, data) {
    try {
      const response = await api.patch(`/strategies/${id}`, data)
      const index = strategies.value.findIndex(s => s.id === id)
      if (index !== -1) {
        strategies.value[index] = response.data
      }
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  async function deleteStrategy(id, cascade = false) {
    loading.value = true
    try {
      await api.delete(`/strategies/${id}`, { params: { cascade } })
      strategies.value = strategies.value.filter(s => s.id !== id)
      await fetchGraph()
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  async function createRelation(sourceId, targetId, relationType) {
    try {
      await api.post('/strategies/relations', {
        source_id: sourceId,
        target_id: targetId,
        relation_type: relationType
      })
      await fetchGraph()
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  // Initiative actions
  async function fetchInitiatives(strategyId = null) {
    loading.value = true
    try {
      let response
      if (strategyId) {
        response = await api.get(`/strategies/${strategyId}/initiatives`)
      } else {
        response = await api.get('/strategies/initiatives/all')
      }
      initiatives.value = response.data
    } catch (e) {
      error.value = e.message
      console.error('Failed to fetch initiatives:', e)
    } finally {
      loading.value = false
    }
  }

  async function updateInitiative(id, data) {
    try {
      const response = await api.patch(`/strategies/initiatives/${id}`, data)
      const index = initiatives.value.findIndex(i => i.id === id)
      if (index !== -1) {
        initiatives.value[index] = response.data
      }
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  async function createInitiative(strategyId, data) {
    try {
      const response = await api.post(`/strategies/${strategyId}/initiatives`, {
        ...data,
        strategy_id: strategyId
      })
      initiatives.value.push(response.data)
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  // KPI actions
  async function fetchKPIs(strategyId) {
    try {
      const response = await api.get(`/strategies/${strategyId}/kpis`)
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  async function updateKPI(id, data) {
    try {
      const response = await api.patch(`/strategies/kpis/${id}`, data)
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  // Seed sample data
  async function seedSampleData() {
    loading.value = true
    try {
      await api.post('/seed')
      // Fetch all data after seeding
      await fetchStrategies()
      await fetchGraph()
      await fetchInitiatives()
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  // Document & AI
  async function extractFromDocument(content) {
    try {
      const response = await api.post('/documents/extract/preview', null, {
        params: { content }
      })
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  async function applyExtraction(documentId, strategies) {
    try {
      const response = await api.post(`/documents/apply/${documentId}`, strategies)
      await fetchStrategies()
      await fetchGraph()
      await fetchInitiatives()
      return response.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  async function generateInitiatives(strategyId) {
    try {
      const response = await api.post(`/documents/generate-initiatives/${strategyId}`)
      return response.data.initiatives
    } catch (e) {
      error.value = e.message
      throw e
    }
  }

  return {
    strategies,
    graph,
    initiatives,
    loading,
    error,
    strategiesByPerspective,
    fetchStrategies,
    fetchGraph,
    createStrategy,
    updateStrategy,
    deleteStrategy,
    createRelation,
    fetchInitiatives,
    updateInitiative,
    createInitiative,
    fetchKPIs,
    updateKPI,
    seedSampleData,
    extractFromDocument,
    applyExtraction,
    generateInitiatives
  }
})
