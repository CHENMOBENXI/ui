<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { questionsApi } from '../services/api'

const router = useRouter()
const route = useRoute()

const allCategories = ref([])
const subjects = ref([])
const questions = ref([])
const currentIndex = ref(0)
const selectedAnswer = ref(null)
const correctCount = ref(0)
const wrongMode = ref(false)
const wrongIds = ref([])

const filters = reactive({
  subject: '',
  category: '',
  difficulty: '',
  count: 10,
  timer: 0
})

const pageState = ref('select')
const wrongModeDesc = ref('')
const resultData = ref(null)

const visibleCategories = computed(() => {
  if (!filters.subject) {
    return allCategories.value
  }
  return allCategories.value.filter((item) => String(item.subject_id) === String(filters.subject))
})

const currentQuestion = computed(() => questions.value[currentIndex.value] || null)
const accuracy = computed(() =>
  questions.value.length ? Math.round((correctCount.value / questions.value.length) * 100) : 0
)

async function loadMeta() {
  try {
    const data = await questionsApi.getCategories()
    if (data.success) {
      allCategories.value = data.categories || []
      subjects.value = data.subjects || []
    }
  } catch (error) {
    console.error(error)
  }
}

function initWrongMode() {
  if (route.query.mode === 'wrong') {
    wrongMode.value = true
    wrongIds.value = route.query.ids ? String(route.query.ids).split(',').map(Number) : []
    pageState.value = 'exam'
    wrongModeDesc.value = `共 ${wrongIds.value.length} 道错题，答完后系统将统计你的进步情况`
    startExam()
  }
}

function exitWrongMode() {
  router.push('/exam')
}

function selectTag(type, value) {
  filters[type] = value
  if (type === 'subject') {
    filters.category = ''
  }
}

function selectCount(value) {
  filters.count = value
}

function selectTimer(value) {
  filters.timer = value
}

async function startExam() {
  pageState.value = 'exam'

  try {
    let data
    if (wrongMode.value && wrongIds.value.length > 0) {
      data = await questionsApi.getRandom({
        ids: wrongIds.value.join(','),
        limit: wrongIds.value.length
      })
    } else {
      data = await questionsApi.getRandom({
        limit: filters.count,
        subject_id: filters.subject,
        category_id: filters.category,
        difficulty: filters.difficulty
      })
    }

    if (data.success && data.questions.length > 0) {
      questions.value = data.questions
      currentIndex.value = 0
      correctCount.value = 0
      selectedAnswer.value = null
      resultData.value = null
    } else {
      window.alert('未找到相关题目，请尝试更改筛选条件。')
      router.go(0)
    }
  } catch {
    window.alert('加载失败')
  }
}

function selectOption(option) {
  selectedAnswer.value = option
}

async function submitAnswer() {
  if (!selectedAnswer.value) {
    window.alert('请先选择一个答案')
    return
  }

  const data = await questionsApi.submit({
    question_id: currentQuestion.value.id,
    answer: selectedAnswer.value
  })

  if (data.success) {
    if (data.is_correct) {
      correctCount.value += 1
    }
    resultData.value = data
  }
}

function nextQuestion() {
  currentIndex.value += 1
  selectedAnswer.value = null
  resultData.value = null

  if (currentIndex.value >= questions.value.length) {
    pageState.value = 'complete'
  }
}

onMounted(async () => {
  await loadMeta()
  initWrongMode()
})
</script>

<template>
  <div class="exam-view">
    <nav class="navbar">
      <div class="nav-content">
        <h1 class="nav-logo">AI学习诊断系统</h1>
        <div class="nav-right">
          <button class="btn-secondary" @click="router.push('/dashboard')">返回主页</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div v-if="pageState === 'select'" id="selectSection" class="category-select-page">
        <div v-if="wrongMode" id="wrongModeBar" class="wrong-mode-bar">
          <span style="font-size: 22px">✏️</span>
          <div>
            <strong style="font-size: 16px">错题专练模式</strong>
            <p id="wrongModeDesc" style="margin: 4px 0 0; font-size: 13px; color: #8d6e63">
              {{ wrongModeDesc }}
            </p>
          </div>
          <button class="btn-secondary" style="margin-left: auto; font-size: 12px" @click="exitWrongMode">
            退出错题模式
          </button>
        </div>

        <h2 style="color: #f3e5ab">选择练习范围</h2>
        <p style="color: #d7ccc8; margin-bottom: 24px">
          可以不选，系统会随机出题；也可按学科、类目、难度定向练习
        </p>

        <div class="filter-section">
          <h3>📎 学科</h3>
          <div id="subjectTags" class="tag-group">
            <span class="tag" :class="{ selected: filters.subject === '' }" @click="selectTag('subject', '')">
              全部
            </span>
            <span
              v-for="subject in subjects"
              :key="subject.id"
              class="tag"
              :class="{ selected: String(filters.subject) === String(subject.id) }"
              @click="selectTag('subject', subject.id)"
            >
              {{ subject.icon }} {{ subject.name }}
            </span>
          </div>
        </div>

        <div id="categorySection" class="filter-section">
          <h3>🗻 类目</h3>
          <div id="categoryTags" class="tag-group">
            <span class="tag" :class="{ selected: filters.category === '' }" @click="selectTag('category', '')">
              全部
            </span>
            <span
              v-for="category in visibleCategories"
              :key="category.id"
              class="tag"
              :class="{ selected: String(filters.category) === String(category.id) }"
              @click="selectTag('category', category.id)"
            >
              {{ category.name }}
            </span>
          </div>
        </div>

        <div class="filter-section">
          <h3>🎯 难度</h3>
          <div class="tag-group">
            <span
              class="tag"
              :class="{ selected: filters.difficulty === '' }"
              @click="selectTag('difficulty', '')"
            >
              全部
            </span>
            <span
              class="tag"
              :class="{ selected: filters.difficulty === '简单' }"
              @click="selectTag('difficulty', '简单')"
            >
              简单
            </span>
            <span
              class="tag"
              :class="{ selected: filters.difficulty === '中等' }"
              @click="selectTag('difficulty', '中等')"
            >
              中等
            </span>
            <span
              class="tag"
              :class="{ selected: filters.difficulty === '困难' }"
              @click="selectTag('difficulty', '困难')"
            >
              困难
            </span>
          </div>
        </div>

        <div class="filter-section">
          <h3>📑 题目数量</h3>
          <div class="count-options">
            <span class="count-option" :class="{ selected: filters.count === 5 }" @click="selectCount(5)">5题</span>
            <span class="count-option" :class="{ selected: filters.count === 10 }" @click="selectCount(10)">10题</span>
            <span class="count-option" :class="{ selected: filters.count === 20 }" @click="selectCount(20)">20题</span>
          </div>
        </div>

        <div class="filter-section">
          <h3>⏱️ 限时模式</h3>
          <div class="count-options">
            <span class="count-option" :class="{ selected: filters.timer === 0 }" @click="selectTimer(0)">不限时</span>
            <span class="count-option" :class="{ selected: filters.timer === 30 }" @click="selectTimer(30)">30秒</span>
            <span class="count-option" :class="{ selected: filters.timer === 60 }" @click="selectTimer(60)">1分钟</span>
          </div>
        </div>

        <div class="start-btn-area" style="text-align: center; margin-top: 30px">
          <button class="btn-primary" style="padding: 15px 60px; font-size: 18px" @click="startExam">
            开始答题
          </button>
        </div>
      </div>

      <div v-else id="examSection" class="exam-container">
        <template v-if="pageState === 'exam' && currentQuestion">
          <div v-if="resultData === null" id="questionSection">
            <div class="question-header">
              <span style="font-weight: bold">
                第 <span id="currentNumber">{{ currentIndex + 1 }}</span> /
                <span id="totalNumber">{{ questions.length }}</span> 题
              </span>
              <span id="difficultyBadge" class="difficulty-badge">{{ currentQuestion.difficulty }}</span>
            </div>
            <div class="question-content">
              <h3 id="questionText" style="margin-bottom: 20px; line-height: 1.5">
                {{ currentQuestion.content }}
              </h3>
              <div id="optionsContainer">
                <div
                  v-for="option in ['A', 'B', 'C', 'D']"
                  :key="option"
                  class="option"
                  @click="selectOption(option)"
                >
                  <input :id="`opt${option}`" :checked="selectedAnswer === option" type="radio" name="answer" />
                  <label :for="`opt${option}`">
                    {{ option }}. {{ currentQuestion[`option_${option.toLowerCase()}`] }}
                  </label>
                </div>
              </div>
            </div>
            <div style="margin-top: 25px; text-align: right">
              <button id="submitBtn" class="btn-primary" @click="submitAnswer">提交答案</button>
            </div>
          </div>

          <div v-else id="resultSection">
            <div class="result-box">
              <h2 id="resultTitle">{{ resultData.is_correct ? '✅ 回答正确！' : '❌ 回答错误' }}</h2>
              <p><strong>你的答案：</strong><span id="userAnswer">{{ selectedAnswer }}</span></p>
              <p>
                <strong>正确答案：</strong>
                <span id="correctAnswer" style="color: #22c55e; font-weight: bold">
                  {{ resultData.correct_answer }}
                </span>
              </p>
              <div v-if="resultData.explanation" id="explanationBox" class="explanation-box">
                <strong>📉 题目解析</strong>
                <span id="explanationText">{{ resultData.explanation }}</span>
              </div>
              <div v-if="resultData.diagnosis || resultData.suggestions" id="aiDiagnosisBox" class="ai-diagnosis-box">
                <strong>🤻 AI 学情诊断</strong>
                <p id="diagnosisText" style="margin: 8px 0 4px">{{ resultData.diagnosis || '' }}</p>
                <strong>💐 学习建议</strong>
                <p id="suggestionsText" style="margin: 8px 0 0">{{ resultData.suggestions || '' }}</p>
              </div>
              <div style="margin-top: 20px; display: flex; gap: 10px; justify-content: flex-end">
                <button class="btn-primary" @click="nextQuestion">下一题</button>
              </div>
            </div>
          </div>
        </template>

        <template v-else>
          <div class="complete-box" style="text-align: center">
            <template v-if="wrongMode">
              <h2 style="font-size: 2rem; margin-bottom: 10px">✏️ 错题练习完成！</h2>
              <p style="font-size: 1.2rem; margin-bottom: 10px">
                共答 {{ questions.length }} 题，正确 {{ correctCount }} 题，正确率 {{ accuracy }}%
              </p>
              <p
                v-if="questions.length - correctCount === 0"
                style="color: #22c55e; font-weight: bold; margin: 10px 0"
              >
                🎀 太棒了！这批错题全部答对！
              </p>
              <p v-else style="color: #f59e0b; margin: 10px 0">
                📶 还有 {{ questions.length - correctCount }} 道题需要继续练习，加油！
              </p>
              <div style="display: flex; gap: 12px; justify-content: center; margin-top: 20px; flex-wrap: wrap">
                <button class="btn-primary" @click="router.push('/wrong')">返回错题本</button>
                <button class="btn-primary" style="background: rgba(93, 64, 55, 0.7)" @click="router.push('/dashboard')">
                  回到书房查看分析
                </button>
              </div>
            </template>
            <template v-else>
              <h2 style="font-size: 2rem; margin-bottom: 10px">🎀 试炼完成！</h2>
              <p id="completeSummary" style="font-size: 1.2rem; margin-bottom: 25px">
                共答 {{ questions.length }} 题，正确 {{ correctCount }} 题，正确率 {{ accuracy }}%
              </p>
              <button class="btn-primary" @click="router.push('/dashboard')">回到书房查看分析</button>
            </template>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
.exam-view {
  min-height: 100vh;
  background:
    linear-gradient(rgba(33, 22, 15, 0.62), rgba(33, 22, 15, 0.62)),
    url('/legacy-assets/study-bg.jpg') center/cover fixed !important;
  color: #f3e5ab;
  font-family: 'Microsoft YaHei', sans-serif;
  margin: 0;
}

.navbar {
  background: rgba(44, 30, 20, 0.9) !important;
  border-bottom: 2px solid #5d4037;
  padding: 10px 20px;
}

.nav-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-logo {
  color: #f3e5ab !important;
  margin: 0;
  font-size: 1.5rem;
}

.container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
  animation: studyRoomFadeIn 1.2s ease-out;
}

@keyframes studyRoomFadeIn {
  0% {
    opacity: 0;
    transform: translateY(10px);
  }

  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

.filter-section,
.exam-container,
.result-box,
.complete-box {
  background: #fdf5e6 !important;
  border: 1.5px solid #8d6e63 !important;
  border-radius: 12px !important;
  padding: 20px;
  margin-bottom: 20px;
  color: #3e2723 !important;
}

.tag-group,
.count-options {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.tag,
.count-option {
  padding: 8px 18px;
  border-radius: 25px;
  font-size: 14px;
  cursor: pointer;
  border: 1.5px solid #e2e8f0;
  background: white;
  transition: all 0.15s ease;
  color: #64748b;
  display: inline-block;
}

.tag:hover,
.count-option:hover {
  border-color: #8d6e63;
  color: #8d6e63;
}

.tag.selected,
.count-option.selected {
  background: #5d4037 !important;
  color: #f3e5ab !important;
  border-color: #5d4037 !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.question-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e2e8f0;
}

.difficulty-badge {
  background: #8d6e63;
  color: white;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  margin-left: 10px;
}

.option {
  padding: 14px;
  border-radius: 10px;
  border: 1.5px solid #e2e8f0;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.2s;
  background: white;
}

.option:hover {
  border-color: #8d6e63;
  background: #fffcf5;
}

.option input {
  margin-right: 10px;
}

.btn-primary {
  background: #5d4037;
  color: #f3e5ab;
  border: none;
  padding: 12px 30px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: bold;
  transition: opacity 0.2s;
}

.btn-primary:hover {
  opacity: 0.9;
}

.btn-secondary {
  background: #e2e8f0;
  color: #475569;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
}

.explanation-box {
  margin-top: 16px;
  padding: 14px;
  background: #f0fdf4;
  border-radius: 8px;
  border-left: 4px solid #22c55e;
  font-size: 14px;
  color: #166534;
}

.ai-diagnosis-box {
  margin-top: 16px;
  padding: 14px;
  background: #fef9ec;
  border-radius: 8px;
  border-left: 4px solid #f59e0b;
  font-size: 14px;
  color: #78350f;
}

.wrong-mode-bar {
  background: #fdf5e6;
  border: 2px solid #8d6e63;
  border-radius: 10px;
  padding: 16px 20px;
  margin-bottom: 20px;
  color: #5d4037;
  display: flex;
  align-items: center;
  gap: 10px;
}
</style>
