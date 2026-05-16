import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import SearchResult from '../views/SearchResult.vue'
import GuideDetail from '../views/GuideDetail.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/search', name: 'search', component: SearchResult },
  { path: '/detail/:id', name: 'guide', component: GuideDetail },
]

const router = createRouter({
  history: createWebHistory('/guide/'),
  routes
})

export default router
