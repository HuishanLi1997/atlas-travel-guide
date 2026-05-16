<template>
  <div class="search-bar">
    <div class="search-input-wrapper">
      <input
        v-model="keyword"
        type="text"
        placeholder="搜城市、景点或攻略，比如：北京 故宫 避坑"
        @keyup.enter="handleSearch"
      />
      <button @click="handleSearch">搜索</button>
    </div>
    <div class="search-tags">
      <span class="tag-label">热门搜索：</span>
      <span class="tag" @click="quickSearch('故宫')">故宫</span>
      <span class="tag" @click="quickSearch('大理洱海')">大理洱海</span>
      <span class="tag" @click="quickSearch('长沙美食')">长沙美食</span>
      <span class="tag" @click="quickSearch('环球影城')">环球影城</span>
      <span class="tag danger" @click="quickSearch('避雷')">⚠️ 避雷</span>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const keyword = ref('')
const router = useRouter()

const handleSearch = () => {
  if (!keyword.value.trim()) return
  router.push({ path: '/search', query: { q: keyword.value.trim() } })
}

const quickSearch = (text) => {
  keyword.value = text
  handleSearch()
}
</script>

<style scoped>
.search-bar {
  width: 100%;
  max-width: 680px;
  margin: 0 auto;
}
.search-input-wrapper {
  display: flex;
  gap: 10px;
}
.search-input-wrapper input {
  flex: 1;
  padding: 14px 20px;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  font-size: 16px;
  outline: none;
  transition: border-color 0.2s;
}
.search-input-wrapper input:focus {
  border-color: #ff6b6b;
}
.search-input-wrapper button {
  padding: 14px 32px;
  background: #ff6b6b;
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}
.search-input-wrapper button:hover {
  background: #ff5252;
}
.search-tags {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  font-size: 14px;
}
.tag-label {
  color: #888;
}
.tag {
  padding: 4px 12px;
  background: #fff;
  border: 1px solid #ddd;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s;
}
.tag:hover {
  background: #ff6b6b;
  color: white;
  border-color: #ff6b6b;
}
.tag.danger {
  background: #fff0f0;
  border-color: #ff6b6b;
  color: #ff6b6b;
}
.tag.danger:hover {
  background: #ff6b6b;
  color: white;
}
</style>
