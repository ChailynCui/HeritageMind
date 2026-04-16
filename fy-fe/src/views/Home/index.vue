<script setup>
import { onMounted, ref, nextTick, watch, computed } from 'vue'
import { http } from '@/api/http'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { useRouter } from 'vue-router'

const router = useRouter()

/* ------------------ 数据 ------------------ */
const keyword = ref('')
const category = ref('')
const region = ref('')
const loadingCards = ref(false)
const cards = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 12
const mapClickMessage = ref('')
const isSearching = ref(false)

const CATEGORY_OPTIONS = [
  '民间文学', '传统音乐', '传统舞蹈', '传统戏剧', '曲艺',
  '传统体育、游艺与杂技', '传统美术', '传统技艺', '传统医药', '民俗',
]

// 计算总页数
const totalPages = computed(() => Math.ceil(total.value / pageSize))

function hasAnyQuery() {
  return Boolean(
      String(keyword.value || '').trim() ||
      String(category.value || '').trim() ||
      String(region.value || '').trim()
  )
}

/* ------------------ 地图 ------------------ */
const mapContainer = ref(null)
const map = ref(null)
const mapLoading = ref(true)
const CHINA_OUTLINE_URL = 'https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json'

/* ------------------ 获取卡片 ------------------ */
async function fetchCards(targetPage = 1) {
  // 如果没有查询内容且不是地图触发，则不搜索
  if (!hasAnyQuery() && !isSearching.value) return

  isSearching.value = true
  page.value = targetPage
  loadingCards.value = true
  mapClickMessage.value = ''

  try {
    const { data: res } = await http.get('/explore/projects', {
      params: {
        page: page.value,
        pageSize: pageSize,
        keyword: String(keyword.value || '').trim() || undefined,
        category: String(category.value || '').trim() || undefined,
        region: String(region.value || '').trim() || undefined,
      },
    })
    cards.value = res?.data?.list ?? []
    total.value = res?.data?.total ?? 0

    // 搜索后滚动到结果区域
    if (targetPage !== 1) {
      window.scrollTo({ top: mapContainer.value.offsetHeight, behavior: 'smooth' })
    }
  } catch (e) {
    console.error("获取项目失败", e)
  } finally {
    loadingCards.value = false
  }
}

// 分页切换处理
function handlePageChange(p) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  fetchCards(p)
}

async function getFirstProjectIdByKeyword(kw) {
  if (!kw) return null
  const { data: res } = await http.get('/explore/projects', {
    params: { page: 1, pageSize: 5, keyword: kw },
  })
  return res?.data?.list?.[0]?.id ?? null
}

async function jumpToDetailByMapProps(props) {
  if (!props) return
  mapClickMessage.value = ''
  const projNum = props?.Proj_num
  const nameCn = props?.Name_CN

  let id = await getFirstProjectIdByKeyword(projNum)
  if (!id) id = await getFirstProjectIdByKeyword(nameCn)

  if (!id) {
    mapClickMessage.value = `未找到对应项目：${projNum || nameCn || ''}`
    return
  }
  router.push({ name: 'detail', params: { projectId: id } })
}

async function loadGeoJSON() {
  const res = await fetch('/china_map.json')
  const geo = await res.json()
  delete geo.crs
  return geo
}

async function initMap() {
  await nextTick()
  map.value = new maplibregl.Map({
    container: mapContainer.value,
    style: 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json',
    center: [104, 36],
    zoom: 3.5,
    minZoom: 3,
    maxBounds: [[65, 10], [145, 60]],
    antialias: true
  })

  const m = map.value
  const onMapReady = async () => {
    const style = m.getStyle()
    if (style && style.layers) {
      style.layers.forEach(layer => {
        if (layer.id.includes('country')) m.setLayoutProperty(layer.id, 'visibility', 'none')
        if (layer.layout && layer.layout['text-field'] && (layer.id.includes('place') || layer.id.includes('water') || layer.id.includes('admin'))) {
          m.setLayoutProperty(layer.id, 'text-field', ['coalesce', ['get', 'name_zh'], ['get', 'name:zh'], ['get', 'name'], ['get', 'name_en']])
        }
      })
    }
    const geo = await loadGeoJSON()
    m.addSource('china-outline-src', { type: 'geojson', data: CHINA_OUTLINE_URL })
    m.addSource('heritage-src', { type: 'geojson', data: geo })
    m.addLayer({ id: 'china-line', type: 'line', source: 'china-outline-src', paint: { 'line-color': '#EBB111', 'line-width': 1, 'line-opacity': 0.4 } })
    m.addLayer({
      id: 'heritage-glow', type: 'circle', source: 'heritage-src',
      paint: { 'circle-color': '#EBB111', 'circle-radius': ['interpolate', ['linear'], ['zoom'], 3, 5, 8, 10, 12, 16], 'circle-blur': 0.8, 'circle-opacity': 0.6 }
    })
    m.addLayer({
      id: 'heritage-point', type: 'circle', source: 'heritage-src',
      paint: { 'circle-color': '#fff4d4', 'circle-radius': ['interpolate', ['linear'], ['zoom'], 3, 1.5, 8, 3.5, 12, 6], 'circle-opacity': 0.9, 'circle-blur': 0.1 }
    })

    let hoverPopup = new maplibregl.Popup({ closeButton: false, closeOnClick: false })
    m.on('mousemove', 'heritage-point', (e) => {
      m.getCanvas().style.cursor = 'pointer'
      const props = e.features[0].properties
      hoverPopup.setLngLat(e.features[0].geometry.coordinates).setHTML(`<div class="popup-content">${props.Name_CN}</div>`).addTo(m)
    })
    m.on('mouseleave', 'heritage-point', () => { m.getCanvas().style.cursor = ''; hoverPopup.remove() })
    m.on('click', 'heritage-point', (e) => jumpToDetailByMapProps(e.features?.[0]?.properties))
    mapLoading.value = false
  }
  if (m.isStyleLoaded()) onMapReady()
  else m.once('load', onMapReady)
}

onMounted(() => { initMap() })

let _filterTimer = null
watch([keyword, category, region], () => {
  if (_filterTimer) clearTimeout(_filterTimer)
  _filterTimer = setTimeout(() => { fetchCards(1) }, 400)
})
</script>

<template>
  <div class="page-wrapper">
    <section class="map-section">
      <div class="map-overlay">
        <div class="overlay-inner">
          <h1 class="overlay-title font-serif">探索中国非遗分布</h1>
          <p class="overlay-sub">点击地图发光点开始探索</p>
        </div>
      </div>
      <div ref="mapContainer" class="full-map"></div>
      <div v-if="mapLoading" class="map-loader">
        <div class="loader-text font-serif">加载中...</div>
      </div>
    </section>

    <section class="search-bar-section">
      <div class="container-inner">
        <div class="search-wrapper">
          <div class="main-input-group">
            <span class="search-icon">🔍</span>
            <input
                v-model="keyword"
                class="keyword-input"
                placeholder="搜索 3610 项非遗名称..."
                @keyup.enter="fetchCards(1)"
            />
          </div>
          <div class="filter-group">
            <select v-model="category" class="filter-select">
              <option value="">所有门类</option>
              <option v-for="c in CATEGORY_OPTIONS" :key="c" :value="c">{{ c }}</option>
            </select>
            <input
                v-model="region"
                class="filter-input"
                placeholder="地区（省/市）"
                @keyup.enter="fetchCards(1)"
            />
            <button class="search-btn" @click="fetchCards(1)">探索</button>
          </div>
        </div>
      </div>
    </section>

    <section class="content-section">
      <div class="container-inner">
        <div v-if="isSearching" class="results-container animate-fade">
          <h4 class="result-title font-serif">
            检索结果 <span class="count-badge" v-if="total > 0">{{ total }}</span>
          </h4>

          <div v-if="loadingCards" class="results-grid">
            <div v-for="n in 6" :key="n" class="skeleton-card" />
          </div>

          <div v-else-if="cards.length === 0" class="empty-state">
            <p class="font-serif">暂无检索结果，请尝试其他关键词。</p>
          </div>

          <div v-else>
            <div class="results-grid">
              <div
                  v-for="(p, idx) in cards"
                  :key="idx"
                  class="project-card group"
                  @click="router.push({ name: 'detail', params: { projectId: p.id } })"
              >
                <div class="card-top">
                  <span class="p-category">{{ p.category }}</span>
                  <span class="p-code font-mono">{{ p.projectCode }}</span>
                </div>
                <h4 class="project-name font-serif">{{ p.name }}</h4>
                <p class="project-info">📍 {{ p.region }} · {{ p.declareArea }}</p>
                <p class="project-unit">{{ p.protectUnit }}</p>
                <div class="project-footer">
                  <span class="view-count">🔥 {{ p.viewCount }} 次浏览</span>
                  <span class="detail-link">详情 →</span>
                </div>
              </div>
            </div>

            <div class="pagination-container" v-if="totalPages > 1">
              <button
                  class="page-btn"
                  :disabled="page === 1"
                  @click="handlePageChange(page - 1)"
              >
                上一页
              </button>

              <div class="page-info">
                <span class="current-page">{{ page }}</span>
                <span class="divider">/</span>
                <span class="total-pages">{{ totalPages }}</span>
              </div>

              <button
                  class="page-btn"
                  :disabled="page === totalPages"
                  @click="handlePageChange(page + 1)"
              >
                下一页
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style>
html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow-x: hidden; }
</style>

<style scoped>
.page-wrapper { background-color: #ffffff; width: 100%; }
.font-serif { font-family: ui-serif, Georgia, serif; }

/* 地图区 */
.map-section { position: relative; height: calc(100vh + 48px); width: 100vw; margin-top: -48px; background-color: #000; }
.map-overlay { position: absolute; top: 24px; left: 24px; z-index: 30; max-width: min(90vw, 560px); }
.overlay-inner { backdrop-filter: blur(8px); background: rgba(28, 25, 23, 0.7); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 16px; padding: 1.25rem; }
.overlay-title { margin: 0 0 4px 0; font-size: 20px; font-weight: 700; color: #fff4d4; letter-spacing: -0.02em; }
.overlay-sub { margin: 0; font-size: 13px; color: #a8a29e; }
.full-map { width: 100%; height: 100%; }
.map-loader { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; background: rgba(0,0,0,0.8); z-index: 20; }
.loader-text { color: #EBB111; }

/* 搜索栏 */
.search-bar-section { background-color: #ffffff; border-bottom: 1px solid #f5f5f4; padding: 2rem 1.5rem; position: relative; }
.container-inner { max-width: 80rem; margin: 0 auto; }
.search-wrapper { display: flex; flex-direction: column; gap: 1rem; }
@media (min-width: 1024px) { .search-wrapper { flex-direction: row; align-items: center; } }
.main-input-group { flex: 1; display: flex; align-items: center; background: #f5f5f4; border-radius: 12px; padding: 0 1.25rem; border: 1px solid transparent; transition: all 0.2s; }
.main-input-group:focus-within { background: #ffffff; border-color: #991b1b; box-shadow: 0 4px 12px rgba(153, 27, 27, 0.05); }
.search-icon { color: #a8a29e; font-size: 1.1rem; }
.keyword-input { background: transparent; border: none; width: 100%; height: 3.5rem; padding: 0 1rem; font-size: 1.1rem; outline: none; }
.filter-group { display: flex; gap: 0.75rem; }
.filter-select, .filter-input { height: 3.5rem; border: 1px solid #e7e5e4; border-radius: 12px; padding: 0 1rem; font-size: 0.9rem; outline: none; background: #ffffff; min-width: 140px; }
.search-btn { height: 3.5rem; background: #991b1b; color: #ffffff; padding: 0 2rem; border-radius: 12px; font-weight: 700; border: none; cursor: pointer; transition: background 0.2s; }
.search-btn:hover { background: #7f1d1d; }

/* 列表与分页 */
.content-section { padding: 2rem 1.5rem 6rem; }
.result-title { font-size: 1.8rem; font-weight: 700; margin-bottom: 2rem; display: flex; align-items: center; gap: 1rem; }
.count-badge { background: #f5f5f4; color: #78716c; font-size: 0.9rem; padding: 2px 10px; border-radius: 99px; }
.results-grid { display: grid; gap: 2rem; grid-template-columns: repeat(1, 1fr); }
@media (min-width: 768px) { .results-grid { grid-template-columns: repeat(2, 1fr); } }

.project-card { background: white; padding: 2rem; border-radius: 1.5rem; border: 1px solid #e7e5e4; cursor: pointer; transition: all 0.3s; }
.project-card:hover { transform: translateY(-6px); border-color: #991b1b; }
.card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.25rem; }
.p-category { font-size: 0.85rem; background: #fef2f2; color: #991b1b; padding: 4px 12px; border-radius: 6px; font-weight: 700; }
.p-code { font-size: 0.75rem; color: #d6d3d1; }
.project-name { font-size: 1.6rem; font-weight: 700; color: #1c1917; margin-bottom: 1rem; }
.project-info { font-size: 1.1rem; font-weight: 600; margin-bottom: 0.5rem; }
.project-unit { color: #78716c; font-size: 0.9rem; margin-bottom: 2rem; line-height: 1.6; }
.project-footer { display: flex; justify-content: space-between; border-top: 1px solid #fafaf9; padding-top: 1.5rem; }
.view-count { font-size: 0.75rem; color: #a8a29e; }
.detail-link { color: #991b1b; font-weight: 700; }

.pagination-container { display: flex; justify-content: center; align-items: center; gap: 2rem; margin-top: 4rem; padding-top: 2rem; border-top: 1px solid #f5f5f4; }
.page-btn { padding: 0.75rem 1.5rem; border-radius: 10px; border: 1px solid #e7e5e4; background: white; cursor: pointer; font-weight: 600; transition: all 0.2s; }
.page-btn:hover:not(:disabled) { border-color: #991b1b; color: #991b1b; }
.page-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.page-info { display: flex; align-items: center; gap: 0.5rem; font-weight: 700; color: #1c1917; font-size: 1.1rem; }
.divider { color: #d6d3d1; font-weight: 300; }
.current-page { color: #991b1b; }

.animate-fade { animation: fadeIn 0.5s ease-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.popup-content { font-size: 13px; font-weight: 600; padding: 4px; }
:deep(.maplibregl-ctrl-attrib) { display: none !important; }

/* 骨架屏基础样式 */
.skeleton-card { height: 300px; background: linear-gradient(90deg, #f5f5f4 25%, #fafaf9 50%, #f5f5f4 75%); background-size: 200% 100%; animation: loading 1.5s infinite; border-radius: 1.5rem; }
@keyframes loading { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
</style>
