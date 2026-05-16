<template>
  <div class="home">
    <div class="hero">
      <div class="hero-content">
        <h1>🌍 真实旅游攻略</h1>
        <p class="subtitle">过滤软文推广，只留真实体验</p>
        <SearchBar />
      </div>
    </div>
    
    <div class="container">
      <section class="section">
        <h2 class="section-title">🔥 热门目的地</h2>
        <div class="city-grid">
          <div
            v-for="city in hotCities"
            :key="city.id"
            class="city-card"
            @click="searchCity(city.name)"
          >
            <div class="city-icon">{{ cityEmoji(city.name) }}</div>
            <h3>{{ city.name }}</h3>
            <p>{{ city.description }}</p>
          </div>
        </div>
      </section>
      
      <section class="section">
        <h2 class="section-title">⚠️ 最新避坑攻略</h2>
        <div class="guide-list">
          <GuideCard
            v-for="guide in pitfallGuides"
            :key="guide.id"
            :guide="guide"
          />
        </div>
      </section>
      
      <section class="section features">
        <h2 class="section-title">为什么用我们？</h2>
        <div class="feature-grid">
          <div class="feature-item">
            <div class="feature-icon">🛡️</div>
            <h4>反软文算法</h4>
            <p>智能识别营销内容，让真实声音浮上来</p>
          </div>
          <div class="feature-item">
            <div class="feature-icon">🔍</div>
            <h4>一键聚合搜索</h4>
            <p>不用再切换多个App，这里搜一次就够了</p>
          </div>
          <div class="feature-item">
            <div class="feature-icon">⚡</div>
            <h4>避坑优先展示</h4>
            <p>真实度评分系统，先帮你排雷再种草</p>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import SearchBar from '../components/SearchBar.vue'
import GuideCard from '../components/GuideCard.vue'
import { getHotCities, getPitfallGuides } from '../api'

const router = useRouter()
const hotCities = ref([])
const pitfallGuides = ref([])

const cityEmoji = (name) => {
  const map = { '北京': '🏯', '大理': '🌊', '长沙': '🌶️', '西安': '🏺', '重庆': '🌉', '厦门': '🏝️' }
  return map[name] || '📍'
}

const searchCity = (name) => {
  router.push({ path: '/search', query: { q: name } })
}

onMounted(async () => {
  try {
    const [citiesRes, guidesRes] = await Promise.all([
      getHotCities(),
      getPitfallGuides()
    ])
    hotCities.value = citiesRes.data
    pitfallGuides.value = guidesRes.data
  } catch (e) {
    console.error('加载首页数据失败', e)
  }
})
</script>

<style scoped>
.hero {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 80px 20px 60px;
  text-align: center;
  color: white;
}
.hero h1 {
  font-size: 42px;
  margin-bottom: 10px;
}
.subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin-bottom: 40px;
}
.container {
  max-width: 960px;
  margin: 0 auto;
  padding: 40px 20px;
}
.section {
  margin-bottom: 50px;
}
.section-title {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #222;
}
.city-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 16px;
}
.city-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.city-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0,0,0,0.12);
}
.city-icon {
  font-size: 36px;
  margin-bottom: 8px;
}
.city-card h3 {
  font-size: 16px;
  margin-bottom: 6px;
}
.city-card p {
  font-size: 12px;
  color: #888;
}
.guide-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}
.features {
  background: white;
  border-radius: 20px;
  padding: 40px;
}
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 30px;
  text-align: center;
}
.feature-icon {
  font-size: 40px;
  margin-bottom: 12px;
}
.feature-item h4 {
  font-size: 16px;
  margin-bottom: 8px;
}
.feature-item p {
  font-size: 14px;
  color: #888;
  line-height: 1.5;
}
</style>
