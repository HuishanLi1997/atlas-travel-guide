<template>
  <div class="detail-page">
    <div class="detail-header">
      <div class="header-inner">
        <h1 class="logo" @click="$router.push('/')">🌍 真实旅游攻略</h1>
      </div>
    </div>
    
    <div class="container" v-if="guide">
      <div class="guide-detail">
        <h1 class="detail-title">{{ guide.title }}</h1>
        
        <div class="detail-meta">
          <span class="platform">{{ guide.source_platform }}</span>
          <span class="author">👤 {{ guide.author || '匿名' }}</span>
          <span class="date">{{ formatDate(guide.created_at) }}</span>
          <span class="views">👁 {{ guide.view_count }} 浏览</span>
        </div>
        
        <div class="authenticity-bar">
          <div class="auth-label">真实度评分</div>
          <div class="auth-track">
            <div class="auth-fill" :style="{ width: guide.authenticity_score + '%' }" :class="authClass"></div>
          </div>
          <div class="auth-score">{{ guide.authenticity_score.toFixed(0) }}/100</div>
        </div>
        
        <div class="attractions-row">
          <span class="label">涉及景点：</span>
          <span
            v-for="attr in guide.attractions"
            :key="attr.id"
            class="attr-chip"
            @click="searchAttraction(attr.name)"
          >{{ attr.name }}</span>
        </div>
        
        <div class="content-box">
          <p v-for="(para, idx) in contentParagraphs" :key="idx" class="content-para">{{ para }}</p>
        </div>
        
        <div v-if="guide.pitfalls && guide.pitfalls.length > 0" class="pitfalls-section">
          <h2>⚠️ 避坑要点（{{ guide.pitfalls.length }} 条）</h2>
          <div
            v-for="p in guide.pitfalls"
            :key="p.id"
            class="pitfall-item"
          >
            <div class="pitfall-severity" :class="'s' + p.severity">!</div>
            <div class="pitfall-text">{{ p.content }}</div>
          </div>
        </div>
        
        <div class="source-box">
          <p>📎 内容来源：{{ guide.source_platform }}</p>
          <p v-if="guide.source_url">原文链接：<a :href="guide.source_url" target="_blank">{{ guide.source_url }}</a></p>
        </div>
      </div>
    </div>
    
    <div v-else class="loading-container">
      <div class="loading">加载中...</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getGuide } from '../api'

const route = useRoute()
const router = useRouter()
const guide = ref(null)

const authClass = computed(() => {
  const s = guide.value?.authenticity_score || 0
  if (s >= 80) return 'high'
  if (s >= 60) return 'medium'
  return 'low'
})

const contentParagraphs = computed(() => {
  if (!guide.value?.content) return []
  return guide.value.content.split('\n').filter(p => p.trim())
})

const formatDate = (d) => {
  if (!d) return ''
  const date = new Date(d)
  return `${date.getFullYear()}-${(date.getMonth()+1).toString().padStart(2,'0')}-${date.getDate().toString().padStart(2,'0')}`
}

const searchAttraction = (name) => {
  router.push({ path: '/search', query: { q: name } })
}

onMounted(async () => {
  try {
    const res = await getGuide(route.params.id)
    guide.value = res.data
  } catch (e) {
    console.error('加载详情失败', e)
  }
})
</script>

<style scoped>
.detail-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}
.header-inner {
  max-width: 800px;
  margin: 0 auto;
}
.logo {
  font-size: 20px;
  color: white;
  cursor: pointer;
}
.container {
  max-width: 800px;
  margin: 0 auto;
  padding: 30px 20px;
}
.guide-detail {
  background: white;
  border-radius: 20px;
  padding: 40px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}
.detail-title {
  font-size: 28px;
  font-weight: 700;
  color: #222;
  line-height: 1.4;
  margin-bottom: 20px;
}
.detail-meta {
  display: flex;
  gap: 16px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 24px;
  font-size: 14px;
  color: #888;
}
.platform {
  background: #f0f0f0;
  padding: 4px 12px;
  border-radius: 6px;
  color: #666;
}
.authenticity-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}
.auth-label {
  font-size: 14px;
  font-weight: 600;
  color: #555;
  white-space: nowrap;
}
.auth-track {
  flex: 1;
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
  overflow: hidden;
}
.auth-fill {
  height: 100%;
  border-radius: 5px;
  transition: width 0.5s ease;
}
.auth-fill.high { background: #4caf50; }
.auth-fill.medium { background: #ff9800; }
.auth-fill.low { background: #f44336; }
.auth-score {
  font-size: 16px;
  font-weight: 700;
  color: #333;
  min-width: 60px;
  text-align: right;
}
.attractions-row {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 24px;
  font-size: 14px;
}
.label {
  color: #888;
}
.attr-chip {
  padding: 6px 14px;
  background: #e8f4fd;
  color: #1976d2;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}
.attr-chip:hover {
  background: #1976d2;
  color: white;
}
.content-box {
  margin-bottom: 30px;
}
.content-para {
  font-size: 16px;
  line-height: 1.8;
  color: #444;
  margin-bottom: 16px;
  text-align: justify;
}
.pitfalls-section {
  background: #fff8f0;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 30px;
}
.pitfalls-section h2 {
  font-size: 18px;
  color: #e65100;
  margin-bottom: 16px;
}
.pitfall-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  margin-bottom: 14px;
  padding: 12px;
  background: white;
  border-radius: 10px;
}
.pitfall-severity {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #ff9800;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  flex-shrink: 0;
}
.pitfall-severity.s2 {
  background: #f44336;
}
.pitfall-text {
  font-size: 15px;
  color: #444;
  line-height: 1.6;
}
.source-box {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 10px;
  font-size: 13px;
  color: #888;
}
.source-box a {
  color: #667eea;
  word-break: break-all;
}
.loading-container {
  text-align: center;
  padding: 100px;
  color: #888;
}
</style>
