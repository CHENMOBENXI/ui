<script setup>
import Chart from 'chart.js/auto'
import { nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi, diagnosisApi, questionsApi } from '../services/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('加载中...')
const statistics = reactive({
  total_questions: 0,
  correct_count: 0,
  accuracy: 0
})
const analysisVisible = ref(false)
const reportVisible = ref(false)
const reportHtml = ref('')
const subjectFilter = ref('all')
const categorySubjectFilter = ref('all')
const rawKnowledgeData = ref([])
const rawCategoryData = ref([])
const changePwdVisible = ref(false)
const pwdForm = reactive({
  old_password: '',
  new_password: ''
})
const pwdMsg = reactive({ text: '', type: '' })

const dailyChartEl = ref(null)
const knowledgeChartEl = ref(null)
const difficultyChartEl = ref(null)
const categoryChartEl = ref(null)

const charts = {}

function destroyChart(id) {
  if (charts[id]) {
    charts[id].destroy()
    delete charts[id]
  }
}

function renderLineChart(id, element, labels, datasets) {
  destroyChart(id)
  charts[id] = new Chart(element, {
    type: 'line',
    data: {
      labels,
      datasets: datasets.map((dataset) => ({
        ...dataset,
        tension: 0.4
      }))
    },
    options: {
      responsive: true,
      maintainAspectRatio: false
    }
  })
}

function renderBarChart(id, element, labels, data, label, horizontal, colors) {
  destroyChart(id)
  charts[id] = new Chart(element, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label,
          data,
          backgroundColor: colors || '#4f46e5'
        }
      ]
    },
    options: {
      indexAxis: horizontal ? 'y' : 'x',
      responsive: true,
      maintainAspectRatio: false
    }
  })
}

function renderDoughnutChart(id, element, labels, data, colors) {
  destroyChart(id)
  charts[id] = new Chart(element, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [
        {
          data,
          backgroundColor: colors
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false
    }
  })
}

function knowledgeSubjects() {
  return [...new Set(rawKnowledgeData.value.map((item) => item.subject_name || '').filter(Boolean))]
}

function categorySubjects() {
  return [...new Set(rawCategoryData.value.map((item) => item.subject_name || '').filter(Boolean))]
}

function filterKnowledgeData() {
  const filtered =
    subjectFilter.value === 'all'
      ? rawKnowledgeData.value
      : rawKnowledgeData.value.filter((item) => (item.subject_name || '未分类') === subjectFilter.value)

  const sorted = [...filtered].sort((left, right) => (left.accuracy || 0) - (right.accuracy || 0))
  renderBarChart(
    'knowledgeChart',
    knowledgeChartEl.value,
    sorted.map((item) => item.knowledge_name),
    sorted.map((item) => item.accuracy),
    '正确率',
    true,
    sorted.map((item) =>
      (item.accuracy || 0) >= 70 ? '#22c55e' : (item.accuracy || 0) >= 40 ? '#f59e0b' : '#ef4444'
    )
  )
}

function filterCategoryData() {
  const filtered =
    categorySubjectFilter.value === 'all'
      ? rawCategoryData.value
      : rawCategoryData.value.filter(
          (item) => (item.subject_name || '未分类') === categorySubjectFilter.value
        )

  renderBarChart(
    'categoryChart',
    categoryChartEl.value,
    filtered.map((item) => item.category_name),
    filtered.map((item) => item.accuracy),
    '正确率',
    false
  )
}

async function loadStatistics() {
  const data = await questionsApi.getStatistics()
  statistics.total_questions = data.statistics.total_questions
  statistics.correct_count = data.statistics.correct_count || 0
  statistics.accuracy = data.statistics.accuracy || 0
}

async function loadAnalysis() {
  const data = await questionsApi.getAnalysis()
  analysisVisible.value = true
  rawKnowledgeData.value = data.knowledge_stats || []
  rawCategoryData.value = data.category_stats || []

  await nextTick()

  if (data.daily_stats?.length > 0) {
    renderLineChart(
      'dailyChart',
      dailyChartEl.value,
      data.daily_stats.map((item) => item.date.substring(5)),
      [
        {
          label: '答题数',
          data: data.daily_stats.map((item) => item.total || item.total_count || 0),
          borderColor: '#4f46e5',
          backgroundColor: 'rgba(79,70,229,0.1)',
          fill: true
        }
      ]
    )
  }

  const mathSubject = knowledgeSubjects().find((item) => item === '数学')
  if (mathSubject) {
    subjectFilter.value = mathSubject
  }
  filterKnowledgeData()

  const mathCategorySubject = categorySubjects().find((item) => item === '数学')
  if (mathCategorySubject) {
    categorySubjectFilter.value = mathCategorySubject
  }
  filterCategoryData()

  if (data.difficulty_stats?.length > 0) {
    renderDoughnutChart(
      'difficultyChart',
      difficultyChartEl.value,
      data.difficulty_stats.map((item) => item.difficulty),
      data.difficulty_stats.map((item) => item.total || item.count || 0),
      ['#22c55e', '#f59e0b', '#ef4444']
    )
  }
}

async function checkLogin() {
  try {
    const data = await authApi.check()
    if (!data.logged_in) {
      router.push('/')
      return
    }
    username.value = data.user.username
    await loadStatistics()
    await loadAnalysis()
  } catch {
    router.push('/')
  }
}

async function viewReport() {
  reportVisible.value = true
  const data = await diagnosisApi.getReport()
  if (data.success) {
    reportHtml.value = String(data.report || '').replace(/\n/g, '<br>')
  }
}

async function logout() {
  await authStore.logout()
  router.push('/')
}

function showChangePwd() {
  changePwdVisible.value = true
  pwdMsg.text = ''
  pwdForm.old_password = ''
  pwdForm.new_password = ''
}

function hideChangePwd() {
  changePwdVisible.value = false
  pwdMsg.text = ''
}

async function submitChangePwd() {
  pwdMsg.text = ''
  pwdMsg.type = ''

  try {
    const data = await authApi.changePassword({
      old_password: pwdForm.old_password,
      new_password: pwdForm.new_password
    })
    pwdMsg.text = data.message || '密码修改成功'
    pwdMsg.type = 'success'
  } catch (error) {
    pwdMsg.text = error.message
    pwdMsg.type = 'error'
  }
}

onMounted(() => {
  checkLogin()
})

onBeforeUnmount(() => {
  Object.keys(charts).forEach((id) => destroyChart(id))
})
</script>

<template>
  <div class="dashboard-view">
    <nav class="navbar">
      <div class="nav-content">
        <h1 class="nav-logo">AI学习诊断系统</h1>
        <div class="nav-right">
          <span id="usernameDisplay">{{ username }}</span>
          <button class="btn-secondary" style="margin-right: 8px" @click="showChangePwd">修改密码</button>
          <button class="btn-secondary" @click="logout">退出</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div class="dashboard">
        <div class="stats-cards">
          <div class="stat-card">
            <div class="stat-icon">📳</div>
            <div class="stat-info">
              <h3 id="totalQuestions">{{ statistics.total_questions }}</h3>
              <p>总题数</p>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">✅</div>
            <div class="stat-info">
              <h3 id="correctCount">{{ statistics.correct_count }}</h3>
              <p>正确数</p>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">📱</div>
            <div class="stat-info">
              <h3 id="accuracy">{{ statistics.accuracy }}%</h3>
              <p>正确率</p>
            </div>
          </div>
        </div>

        <div class="action-cards">
          <div class="action-card" @click="router.push('/exam')">
            <div class="action-icon">✏️</div>
            <h3>开始答题</h3>
            <p>按科目、难度定向练习</p>
          </div>
          <div class="action-card" @click="router.push('/wrong')">
            <div class="action-icon">❌</div>
            <h3>错题回顾</h3>
            <p>查看并复习答错的题目</p>
          </div>
          <div class="action-card" @click="viewReport">
            <div class="action-icon">📵</div>
            <h3>学习报告</h3>
            <p>AI生成个性化学习报告</p>
          </div>
        </div>

        <div v-if="analysisVisible" id="analysisSection" class="analysis-section">
          <h2>📳 学情分析</h2>
          <div class="charts-grid">
            <div class="chart-card">
              <h3>📮 最近14天答题趋势</h3>
              <div id="dailyChartWrap" class="chart-wrap">
                <canvas ref="dailyChartEl" id="dailyChart"></canvas>
              </div>
            </div>
            <div class="chart-card">
              <h3>🎆 知识点掌握情况</h3>
              <select v-model="subjectFilter" class="category-filter" @change="filterKnowledgeData">
                <option value="all">全部学科</option>
                <option v-for="item in knowledgeSubjects()" :key="item" :value="item">{{ item }}</option>
              </select>
              <div id="knowledgeChartWrap" class="chart-wrap">
                <canvas ref="knowledgeChartEl" id="knowledgeChart"></canvas>
              </div>
            </div>
            <div class="chart-card">
              <h3>🎯 难度分布</h3>
              <div id="difficultyChartWrap" class="chart-wrap">
                <canvas ref="difficultyChartEl" id="difficultyChart"></canvas>
              </div>
            </div>
            <div id="categoryChartCard" class="chart-card">
              <h3>🗻 各类目答题情况</h3>
              <select
                v-model="categorySubjectFilter"
                class="category-filter"
                @change="filterCategoryData"
              >
                <option value="all">全部学科</option>
                <option v-for="item in categorySubjects()" :key="item" :value="item">{{ item }}</option>
              </select>
              <div id="categoryChartWrap" class="chart-wrap">
                <canvas ref="categoryChartEl" id="categoryChart"></canvas>
              </div>
            </div>
          </div>
        </div>

        <div v-if="reportVisible" id="reportSection">
          <div class="section-header">
            <h2>📵 学习报告</h2>
            <button class="btn-secondary" @click="reportVisible = false">关闭</button>
          </div>
          <div id="reportContent" class="report-content">
            <div class="report-text" v-html="reportHtml"></div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="changePwdVisible" class="pwd-mask" @click.self="hideChangePwd">
      <div class="pwd-box">
        <h3>修改密码</h3>
        <div class="pwd-group">
          <label>原密码</label>
          <input v-model="pwdForm.old_password" type="password" />
        </div>
        <div class="pwd-group">
          <label>新密码</label>
          <input v-model="pwdForm.new_password" type="password" />
        </div>
        <div class="pwd-actions">
          <button class="btn-secondary" @click="hideChangePwd">取消</button>
          <button class="btn-primary" @click="submitChangePwd">提交</button>
        </div>
        <div class="pwd-msg" :class="pwdMsg.type">{{ pwdMsg.text }}</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-view {
  min-height: 100vh;
  background:
    linear-gradient(rgba(34, 22, 14, 0.58), rgba(34, 22, 14, 0.58)),
    url('/legacy-assets/study-bg.jpg') center/cover fixed !important;
  color: #f3e5ab;
  margin: 0;
  font-family: 'Microsoft YaHei', sans-serif;
}

.container {
  animation: studyRoomFadeIn 2.5s ease-out;
}

@keyframes studyRoomFadeIn {
  0% {
    opacity: 0;
    filter: brightness(3) blur(10px);
  }

  100% {
    opacity: 1;
    filter: brightness(1) blur(0);
  }
}

.navbar {
  background: rgba(44, 30, 20, 0.9) !important;
  border-bottom: 2px solid #5d4037;
}

.stat-card,
.action-card,
.chart-card {
  background: rgba(255, 248, 220, 0.85) !important;
  border: 2px solid #8d6e63 !important;
  color: #3e2723 !important;
  transition: transform 0.3s ease;
  border-radius: 12px;
}

.stat-card:hover,
.action-card:hover {
  transform: translateY(-10px) scale(1.02);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.3);
}

.nav-logo,
.stat-info h3,
.action-card h3 {
  color: #5d4037 !important;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-top: 20px;
}

.chart-card {
  padding: 20px;
  position: relative;
}

.chart-wrap {
  height: 280px;
}

.category-filter {
  position: absolute;
  top: 15px;
  right: 15px;
  background: #fdf5e6;
  border: 1px solid #8d6e63;
  color: #5d4037;
  border-radius: 4px;
  padding: 2px 8px;
  font-size: 13px;
  outline: none;
  cursor: pointer;
}

.pwd-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
}

.pwd-box {
  width: 360px;
  background: #fdf5e6;
  border: 2px solid #8d6e63;
  border-radius: 12px;
  padding: 20px;
  color: #3e2723;
}

.pwd-box h3 {
  margin-bottom: 16px;
}

.pwd-group {
  margin-bottom: 12px;
}

.pwd-group label {
  display: block;
  margin-bottom: 6px;
}

.pwd-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #8d6e63;
  border-radius: 8px;
}

.pwd-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 12px;
}

.pwd-msg {
  min-height: 18px;
  margin-top: 10px;
  font-size: 13px;
}

.pwd-msg.error {
  color: #c62828;
}

.pwd-msg.success {
  color: #2e7d32;
}

canvas {
  max-height: 280px;
}

@media (max-width: 900px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
}
</style>
