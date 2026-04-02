<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { questionsApi } from '../services/api'

const router = useRouter()
const allWrongs = ref([])
const subjectFilter = ref('all')

const filteredWrongs = computed(() =>
  subjectFilter.value === 'all'
    ? allWrongs.value
    : allWrongs.value.filter((item) => item.subject_name === subjectFilter.value)
)

const subjectOptions = computed(() => [
  ...new Set(allWrongs.value.map((item) => item.subject_name).filter(Boolean))
])

const wrongSubjects = computed(() => new Set(filteredWrongs.value.map((item) => item.subject_name).filter(Boolean)).size)
const wrongKnowledge = computed(
  () => new Set(filteredWrongs.value.map((item) => item.knowledge_name).filter(Boolean)).size
)

async function loadWrongAnswers() {
  try {
    const data = await questionsApi.getWrong()
    if (!data.success) {
      router.push('/')
      return
    }
    allWrongs.value = data.wrong_answers || []
  } catch {
    const content = document.getElementById('wrongContent')
    if (content) {
      content.innerHTML = '<p style="color:#ff8a80; text-align:center; padding:40px;">法术施放失败，请刷新页面重试</p>'
    }
  }
}

function startWrongPractice() {
  if (filteredWrongs.value.length === 0) {
    return
  }
  const ids = filteredWrongs.value.map((item) => item.question_id).join(',')
  router.push(`/exam?mode=wrong&ids=${ids}`)
}

function practiceOne(questionId) {
  router.push(`/exam?mode=wrong&ids=${questionId}`)
}

onMounted(() => {
  loadWrongAnswers()
})
</script>

<template>
  <div class="wrong-view">
    <nav class="navbar">
      <div class="nav-content">
        <h1 class="nav-logo">AI学习诊断系统</h1>
        <div class="nav-right">
          <button class="btn-secondary" @click="router.push('/dashboard')">返回主页</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div class="wrong-list">
        <div style="margin-bottom: 25px">
          <h2 style="margin-bottom: 8px; color: #f3e5ab; text-shadow: 2px 2px 4px #000">❌ 错题回顾</h2>
          <p style="color: #d7ccc8; font-size: 15px; letter-spacing: 1px">查漏补缺，在反思中汲取智慧的力量</p>
        </div>

        <div id="statsBar" class="stats-bar">
          <div class="s">
            <div id="totalWrong" class="val">{{ filteredWrongs.length }}</div>
            <div class="lbl">错题总数</div>
          </div>
          <div class="s">
            <div id="wrongSubjects" class="val" style="color: #5d4037">{{ wrongSubjects }}</div>
            <div class="lbl">涉及学科</div>
          </div>
          <div class="s">
            <div id="wrongKnowledge" class="val" style="color: #8d6e63">{{ wrongKnowledge }}</div>
            <div class="lbl">薄弱知识点</div>
          </div>
        </div>

        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px; flex-wrap: wrap">
          <label style="color: #f3e5ab; font-size: 14px; font-weight: bold">📎 学科筛选：</label>
          <select
            id="subjectFilter"
            v-model="subjectFilter"
            style="background:#fdf5e6; border:1.5px solid #8d6e63; color:#5d4037; border-radius:6px; padding:6px 14px; font-size:14px; outline:none; cursor:pointer;"
          >
            <option value="all">全部学科</option>
            <option v-for="item in subjectOptions" :key="item" :value="item">{{ item }}</option>
          </select>
          <button
            v-if="filteredWrongs.length > 0"
            id="practiceBtn"
            class="btn-primary"
            style="margin-left: auto; padding: 8px 22px; font-size: 14px"
            @click="startWrongPractice"
          >
            ✏️ 练错题
          </button>
        </div>

        <div id="wrongContent">
          <template v-if="filteredWrongs.length === 0">
            <div class="empty-wrong">
              <div class="em">🪐</div>
              <h3 style="color: #f3e5ab">暂无错题记录</h3>
              <p>你的智慧闪耀如星！目前没有需要回顾的错误哦~</p>
              <button class="btn-primary" style="margin-top: 25px" @click="router.push('/exam')">前往试炼</button>
            </div>
          </template>

          <template v-else>
            <div v-for="item in filteredWrongs" :key="item.id" class="wrong-card">
              <div class="wrong-card-header">
                <div class="meta">
                  <span v-if="item.subject_name" class="tag-badge tag-subject">{{ item.subject_name }}</span>
                  <span v-if="item.category_name" class="tag-badge tag-category">{{ item.category_name }}</span>
                  <span
                    v-if="item.knowledge_name"
                    style="font-size: 13px; color: #8d6e63; font-weight: bold; margin-left: 5px"
                  >
                    📶 {{ item.knowledge_name }}
                  </span>
                </div>
                <div style="display: flex; align-items: center; gap: 10px">
                  <span class="tag-time">📮 {{ new Date(item.answered_at).toLocaleDateString('zh-CN') }}</span>
                  <button
                    style="font-size: 12px; padding: 4px 12px; background: #5d4037; color: #f3e5ab; border: none; border-radius: 4px; cursor: pointer"
                    @click="practiceOne(item.question_id)"
                  >
                    ✏️ 再练一次
                  </button>
                </div>
              </div>
              <div class="wrong-question">{{ item.question_content }}</div>
              <div class="options-review">
                <template v-for="option in ['a', 'b', 'c', 'd']" :key="option">
                  <div
                    v-if="item[`option_${option}`]"
                    class="opt-row"
                    :class="{
                      correct: option.toUpperCase() === item.correct_answer,
                      'wrong-sel': option.toUpperCase() === item.user_answer && option.toUpperCase() !== item.correct_answer
                    }"
                  >
                    {{ option.toUpperCase() }}. {{ item[`option_${option}`] }}
                  </div>
                </template>
              </div>
              <div class="answers-summary">
                <span>你的选择：<strong style="color: #c62828">{{ item.user_answer }}</strong></span>
                <span style="margin-left: 15px">正确归宿：<strong style="color: #2e7d32">{{ item.correct_answer }}</strong></span>
              </div>
              <div v-if="item.explanation" class="explanation-area">
                <strong>📉 智慧解析</strong>{{ item.explanation }}
              </div>
            </div>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.wrong-view {
  min-height: 100vh;
  background:
    linear-gradient(rgba(33, 22, 15, 0.62), rgba(33, 22, 15, 0.62)),
    url('/legacy-assets/study-bg.jpg') center/cover fixed !important;
  color: #f3e5ab;
  font-family: '楷体', 'STKaiti', serif;
}

.navbar {
  background: rgba(44, 30, 20, 0.9) !important;
  border-bottom: 2px solid #5d4037;
}

.container {
  animation: studyRoomFadeIn 1.5s ease-out;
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

.wrong-list {
  max-width: 800px;
  margin: 0 auto;
}

.stats-bar {
  display: flex;
  gap: 16px;
  background: #fdf5e6 !important;
  border: 2px solid #8d6e63 !important;
  border-radius: 12px;
  padding: 16px 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
}

.stats-bar .s {
  text-align: center;
  flex: 1;
}

.stats-bar .s .val {
  font-size: 24px;
  font-weight: 700;
  color: #5d4037;
}

.stats-bar .s .lbl {
  font-size: 13px;
  color: #8d6e63;
  margin-top: 4px;
  font-weight: bold;
}

.wrong-card {
  background: #fdf5e6 !important;
  border: 2px solid #8d6e63 !important;
  color: #3e2723 !important;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow:
    0 6px 12px rgba(0, 0, 0, 0.3),
    inset 0 0 40px rgba(141, 110, 99, 0.15);
}

.wrong-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  border-bottom: 1px solid rgba(141, 110, 99, 0.2);
  padding-bottom: 8px;
}

.tag-badge {
  padding: 3px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  border: 1px solid #8d6e63;
}

.tag-subject {
  background: #5d4037;
  color: #f3e5ab;
}

.tag-category {
  background: rgba(141, 110, 99, 0.1);
  color: #5d4037;
}

.tag-time {
  color: #8d6e63;
  font-size: 12px;
  font-family: 'Courier New', monospace;
}

.wrong-question {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  line-height: 1.6;
  color: #2c1e14;
}

.options-review {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 16px;
}

.opt-row {
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 14px;
  border: 1px solid rgba(141, 110, 99, 0.3);
  background: rgba(255, 255, 255, 0.3);
}

.opt-row.correct {
  background: #dcfce7 !important;
  border-color: #2e7d32 !important;
  color: #1b5e20 !important;
  font-weight: bold;
}

.opt-row.wrong-sel {
  background: #fee2e2 !important;
  border-color: #c62828 !important;
  color: #b71c1c !important;
  text-decoration: line-through;
}

.answers-summary {
  display: flex;
  gap: 20px;
  font-size: 15px;
  padding: 12px 0;
  border-top: 1px solid rgba(141, 110, 99, 0.2);
}

.answers-summary span {
  color: #5d4037;
}

.explanation-area {
  background: rgba(255, 248, 220, 0.6) !important;
  padding: 15px;
  border-radius: 6px;
  font-size: 14px;
  margin-top: 12px;
  border-left: 5px solid #8d6e63;
  box-shadow: inset 2px 2px 5px rgba(0, 0, 0, 0.05);
}

.explanation-area strong {
  display: block;
  margin-bottom: 6px;
  color: #5d4037;
  font-size: 15px;
}

.empty-wrong {
  text-align: center;
  padding: 80px 20px;
  color: #f3e5ab;
}

.empty-wrong .em {
  font-size: 60px;
  margin-bottom: 20px;
  filter: drop-shadow(0 0 10px gold);
}

.btn-primary {
  background: #5d4037 !important;
  border: 1px solid #8d6e63 !important;
  color: #f3e5ab !important;
  padding: 10px 24px;
  border-radius: 4px;
  cursor: pointer;
}

.btn-secondary {
  background: rgba(93, 64, 55, 0.8) !important;
  color: #f3e5ab !important;
  border: 1px solid #8d6e63 !important;
}
</style>
