<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const props = defineProps({
  title: {
    type: String,
    required: true
  }
})

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const navigation = computed(() => [
  { label: '总览', path: '/dashboard' },
  { label: '练习', path: '/exam' },
  { label: '错题', path: '/wrong' },
  { label: '管理端', path: '/manage-ax2024' }
])

async function handleLogout() {
  await authStore.logout()
  router.push('/')
}
</script>

<template>
  <div class="shell">
    <aside class="shell-sidebar">
      <div>
        <p class="shell-kicker">AI Learning</p>
        <h1 class="shell-brand">学习诊断系统</h1>
      </div>
      <nav class="shell-nav">
        <button
          v-for="item in navigation"
          :key="item.path"
          class="shell-link"
          :class="{ active: route.path === item.path }"
          @click="router.push(item.path)"
        >
          {{ item.label }}
        </button>
      </nav>
      <div class="shell-user">
        <p>{{ authStore.user?.username || '未登录' }}</p>
        <button class="ghost-button" @click="handleLogout">退出登录</button>
      </div>
    </aside>

    <main class="shell-main">
      <header class="shell-header">
        <div>
          <p class="section-eyebrow">Workspace</p>
          <h2>{{ props.title }}</h2>
        </div>
      </header>
      <slot />
    </main>
  </div>
</template>
