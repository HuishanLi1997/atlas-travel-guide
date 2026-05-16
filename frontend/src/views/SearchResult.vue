<template>
  <div class="search-page">
    <div class="search-header">
      <div class="header-inner">
        <h1 class="logo" @click="$router.push('/')">🌍 真实旅游攻略</h1>
        <div class="header-search">
          <input v-model="keyword" @keyup.enter="doSearch" placeholder="搜索攻略..." />
          <button @click="doSearch">搜索</button>
        </div>
      </div>
    </div>
    
    <div class="container">
      <div class="filter-bar">
        <div class="filter-group">
          <label>排序：</label>
          <select v-model="sortBy" @change="doSearch">
            <option value="authenticity">真实度优先</option>
            <option value="newest">最新发布</option>
            <option value="popular">最多浏览</option>
          </select>
        </div>
        <div class="filter-group">
          <label>真实度≥</label>
          <select v-model="minAuth" @change="doSearch">
            <option :value="null">不限</option>
            <option :value="60">60</option>
            <option :value="70">70</option>
            <option :value="80">80</option>
          </select>
        </div>
        <div class="filter-group">
          <label>
            <input type="checkbox" v-model="hasPitfall" @change="doSearch" />
            只看避坑攻略
          </label>
        </div>
      </div>
      
      <div class="result-info" v-if="keyword">
        "<strong>{{ keyword }}</strong>" 的搜索结果（{{ guides.length }} 条）
      </div>
      
      <div v-if="loading" class="loading">加载中...</div>
      
      <div v-else-if="guides.length === 0" class="empty">
        😅 暂无相关攻略，换个关键词试试？
      </div>
      
      <div v-else class="guide-list">
        <GuideCard v-for="guide in guides" :key="guide.id" :guide="guide" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import GuideCard from '../components/GuideCard.vue'
import { searchGuides } from '../api'

const route = useRoute()
const router = useRouter()

const keyword = ref('')
const sortBy = ref('authenticity')
const minAuth = ref(null)
const hasPitfall = ref(false)
const guides = ref([])
const loading = ref(false)

const doSearch = async () => {
  loading.value = true
  try {
    const params = {
      q: keyword.value || undefined,
      sort_by: sortBy.value,
      min_authenticity: minAuth.value || undefined,
      has_pitfall: hasPitfall.value || undefined,
      limit: 50
    }
    const res = await searchGuides(params)
    guides.value = res.data
    
    // 更新 URL
    const query = {}
    if (keyword.value) query.q = keyword.value
    if (sortBy.value !== 'authenticity') query.sort = sortBy.value
    if (minAuth.value) query.auth = minAuth.value
    if (hasPitfall.value) query.pitfall = '1'
    router.replace({ path: '/search', query })
  } catch (e) {
    console.error('搜索失败', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  keyword.value = route.query.q || ''
  sortBy.value = route.query.sort || 'authenticity'
  minAuth.value = route.query.auth ? parseInt(route.query.auth) : null
  hasPitfall.value = route.query.pitfall === '1'
  doSearch()
})

watch(() => route.query.q, (val) => {
  if (val !== keyword.value) {
    keyword.value = val || ''
    doSearch()
  }
})
</script>

<style scoped>
.search-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}
.header-inner {
  max-width: 960px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 20px;
}
.logo {
  font-size: 20px;
  color: white;
  cursor: pointer;
  white-space: nowrap;
}
.header-search {
  flex: 1;
  max-width: 500px;
  display: flex;
  gap: 8px;
}
.header-search input {
  flex: 1;
  padding: 10px 16px;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  outline: none;
}
.header-search button {
  padding: 10px 20px;
  background: #ff6b6b;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.container {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px 20px;
}
.filter-bar {
  display: flex;
  gap: 20px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 20px;
  padding: 16px;
  background: white;
  border-radius: 12px;
}
.filter-group {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}
.filter-group select {
  padding: 6px 10px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
}
.filter-group input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: #ff6b6b;
}
.result-info {
  font-size: 14px;
  color: #666;
  margin-bottom: 16px;
}
.loading, .empty {
  text-align: center;
  padding: 60px;
  color: #888;
  font-size: 16px;
}
</style>
