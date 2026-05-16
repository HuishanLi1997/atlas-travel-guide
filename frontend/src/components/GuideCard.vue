<template>
  <div class="guide-card" @click="goDetail">
    <div class="card-header">
      <h3 class="title">{{ guide.title }}</h3>
      <div class="meta">
        <span class="platform">{{ guide.source_platform }}</span>
        <span class="author">{{ guide.author }}</span>
        <span class="date">{{ formatDate(guide.created_at) }}</span>
      </div>
    </div>
    
    <p class="summary">{{ guide.summary }}</p>
    
    <div class="card-footer">
      <div class="tags">
        <span
          v-for="attr in guide.attractions"
          :key="attr.id"
          class="attr-tag"
        >{{ attr.name }}</span>
      </div>
      <div class="stats">
        <span class="authenticity" :class="authClass">
          真实度 {{ guide.authenticity_score.toFixed(0) }}
        </span>
        <span v-if="guide.is_pitfall_heavy" class="pitfall-badge">⚠️ 含避坑</span>
        <span class="views">👁 {{ guide.view_count }}</span>
      </div>
    </div>
    
    <div v-if="guide.pitfalls && guide.pitfalls.length > 0" class="pitfall-preview">
      <div class="pitfall-title">💡 避坑要点：</div>
      <ul>
        <li v-for="(p, idx) in guide.pitfalls.slice(0, 2)" :key="idx">{{ p.content }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({ guide: Object })
const router = useRouter()

const authClass = computed(() => {
  const s = props.guide.authenticity_score
  if (s >= 80) return 'high'
  if (s >= 60) return 'medium'
  return 'low'
})

const formatDate = (d) => {
  if (!d) return ''
  const date = new Date(d)
  return `${date.getFullYear()}-${(date.getMonth()+1).toString().padStart(2,'0')}-${date.getDate().toString().padStart(2,'0')}`
}

const goDetail = () => {
  router.push(`/detail/${props.guide.id}`)
}
</script>

<style scoped>
.guide-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}
.guide-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
}
.title {
  font-size: 18px;
  font-weight: 600;
  color: #222;
  margin-bottom: 8px;
  line-height: 1.4;
}
.meta {
  display: flex;
  gap: 12px;
  font-size: 13px;
  color: #888;
  margin-bottom: 12px;
}
.platform {
  background: #f0f0f0;
  padding: 2px 8px;
  border-radius: 4px;
  color: #666;
}
.summary {
  font-size: 14px;
  color: #555;
  line-height: 1.6;
  margin-bottom: 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}
.tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.attr-tag {
  font-size: 12px;
  padding: 3px 10px;
  background: #e8f4fd;
  color: #1976d2;
  border-radius: 12px;
}
.stats {
  display: flex;
  gap: 10px;
  align-items: center;
  font-size: 13px;
}
.authenticity {
  padding: 3px 10px;
  border-radius: 12px;
  font-weight: 600;
}
.authenticity.high {
  background: #e8f5e9;
  color: #2e7d32;
}
.authenticity.medium {
  background: #fff3e0;
  color: #ef6c00;
}
.authenticity.low {
  background: #ffebee;
  color: #c62828;
}
.pitfall-badge {
  background: #ffebee;
  color: #c62828;
  padding: 3px 10px;
  border-radius: 12px;
  font-weight: 600;
}
.views {
  color: #888;
}
.pitfall-preview {
  margin-top: 14px;
  padding: 12px;
  background: #fff8f0;
  border-radius: 10px;
  border-left: 3px solid #ff9800;
}
.pitfall-title {
  font-size: 13px;
  font-weight: 600;
  color: #e65100;
  margin-bottom: 6px;
}
.pitfall-preview ul {
  margin: 0;
  padding-left: 18px;
}
.pitfall-preview li {
  font-size: 13px;
  color: #555;
  margin-bottom: 4px;
}
</style>
