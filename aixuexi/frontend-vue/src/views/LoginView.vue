<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '../services/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const authVisible = ref(false)
const loginMaskVisible = ref(false)
const hintVisible = ref(true)
const registerOpen = ref(false)
const forgotVisible = ref(false)
const whiteFlash = ref(false)
const doorsOpened = ref(false)
const doorFilter = ref('none')

const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  password: '',
  password2: '',
  email: ''
})

const forgotEmail = ref('')
const loginMsg = reactive({ text: '', type: '' })
const registerMsg = reactive({ text: '', type: '' })
const forgotMsg = reactive({ text: '', type: '' })

const doorLeftUrl = '/legacy-assets/door-left.png'
const doorRightUrl = '/legacy-assets/door-right.png'
const gardenBgUrl = computed(() => ({
  backgroundImage: "url('/legacy-assets/garden-bg.png')"
}))

let enterTimeouts = []

function handleKnock() {
  if (authVisible.value) {
    return
  }

  authVisible.value = true
  loginMaskVisible.value = true
  hintVisible.value = false
  doorFilter.value = 'blur(8px) brightness(0.5)'
}

function closeAuth() {
  authVisible.value = false
  loginMaskVisible.value = false
  hintVisible.value = true
  registerOpen.value = false
  forgotVisible.value = false
  doorFilter.value = 'none'
  registerMsg.text = ''
  forgotMsg.text = ''
}

function setMsg(target, text, type) {
  target.text = text
  target.type = type
}

function openRegister() {
  registerOpen.value = true
  forgotVisible.value = false
}

function closeRegister() {
  registerOpen.value = false
  registerMsg.text = ''
}

function showForgot() {
  forgotVisible.value = true
  forgotMsg.text = ''
}

function hideForgot() {
  forgotVisible.value = false
}

function openDoorAndEnter() {
  authVisible.value = false
  loginMaskVisible.value = false
  doorFilter.value = 'none'

  enterTimeouts.push(
    setTimeout(() => {
      doorsOpened.value = true
    }, 300)
  )

  enterTimeouts.push(
    setTimeout(() => {
      whiteFlash.value = true
    }, 1300)
  )

  enterTimeouts.push(
    setTimeout(() => {
      router.push('/dashboard')
    }, 2300)
  )
}

async function doLogin() {
  if (!loginForm.username.trim() || !loginForm.password) {
    setMsg(loginMsg, '请填写用户名和密码', 'error')
    return
  }

  try {
    await authStore.login({
      username: loginForm.username.trim(),
      password: loginForm.password
    })
    setMsg(loginMsg, '', '')
    openDoorAndEnter()
  } catch (error) {
    setMsg(loginMsg, error.message || '用户名或密码错误', 'error')
  }
}

async function doRegister() {
  const username = registerForm.username.trim()
  const email = registerForm.email.trim()

  if (!username || !registerForm.password) {
    setMsg(registerMsg, '请填写用户名和密码', 'error')
    return
  }
  if (registerForm.password.length < 6) {
    setMsg(registerMsg, '密码至少6位', 'error')
    return
  }
  if (registerForm.password !== registerForm.password2) {
    setMsg(registerMsg, '两次密码不一致', 'error')
    return
  }

  try {
    await authStore.register({
      username,
      password: registerForm.password,
      email
    })
    setMsg(registerMsg, '注册成功，正在进入书房...', 'success')
    setTimeout(() => openDoorAndEnter(), 800)
  } catch (error) {
    setMsg(registerMsg, error.message || '注册失败', 'error')
  }
}

async function doForgot() {
  if (!forgotEmail.value.trim()) {
    setMsg(forgotMsg, '请输入注册邮箱', 'error')
    return
  }

  try {
    await authApi.forgotPassword({ email: forgotEmail.value.trim() })
    setMsg(forgotMsg, '重置邮件已发送，请查收', 'success')
  } catch (error) {
    setMsg(forgotMsg, error.message || '发送失败，请确认邮箱是否正确', 'error')
  }
}

function onKeydown(event) {
  if (event.key !== 'Enter' || !authVisible.value) {
    return
  }
  if (forgotVisible.value) {
    doForgot()
    return
  }
  if (registerOpen.value) {
    doRegister()
    return
  }
  doLogin()
}

onMounted(() => {
  document.addEventListener('keydown', onKeydown)
})

onBeforeUnmount(() => {
  document.removeEventListener('keydown', onKeydown)
  enterTimeouts.forEach((timeoutId) => clearTimeout(timeoutId))
})
</script>

<template>
  <div class="login-view">
    <div class="white-flash" :class="{ active: whiteFlash }"></div>

    <div class="stage">
      <div class="door-leaf door-left" :class="{ open: doorsOpened }" :style="{ filter: doorFilter }">
        <img :src="doorLeftUrl" alt="" />
      </div>
      <div class="door-leaf door-right" :class="{ open: doorsOpened }" :style="{ filter: doorFilter }">
        <img :src="doorRightUrl" alt="" />
      </div>
      <div class="bg-overlay" :style="gardenBgUrl"></div>
      <div id="circleL" class="door-circle" @click="handleKnock"></div>
      <div id="circleR" class="door-circle" @click="handleKnock"></div>
      <div v-if="hintVisible" class="hint-text">点击门环登录</div>
      <div v-if="loginMaskVisible" class="login-mask active" @click="closeAuth"></div>

      <div class="auth-container" :class="{ active: authVisible }">
        <div class="auth-box">
          <div class="panel-side" :class="{ active: !registerOpen, inactive: registerOpen }">
            <div class="panel-track" :class="{ shifted: registerOpen }">
              <section class="panel-face panel-face-form">
                <div class="panel-title">欢迎回来</div>
                <div class="panel-sub">登录你的书房，继续学习之旅</div>
                <div class="form-group">
                  <label>用户名</label>
                  <input v-model="loginForm.username" type="text" placeholder="请输入用户名" />
                </div>
                <div class="form-group">
                  <label>密码</label>
                  <input v-model="loginForm.password" type="password" placeholder="请输入密码" />
                </div>
                <button class="btn-main" @click="doLogin">进入书房</button>
                <div class="row-between row-left">
                  <button class="link-btn" @click="showForgot">忘记密码？</button>
                </div>
                <div class="msg" :class="loginMsg.type">{{ loginMsg.text }}</div>

                <div class="forgot-overlay" :class="{ show: forgotVisible }">
                  <div class="panel-title">找回密码</div>
                  <div class="panel-sub">输入注册时的邮箱，我们将发送重置链接</div>
                  <div class="form-group">
                    <label>注册邮箱</label>
                    <input v-model="forgotEmail" type="email" placeholder="your@email.com" />
                  </div>
                  <button class="btn-main" @click="doForgot">发送重置邮件</button>
                  <button class="btn-ghost" @click="hideForgot">返回登录</button>
                  <div class="msg" :class="forgotMsg.type">{{ forgotMsg.text }}</div>
                </div>
              </section>

              <section class="panel-face panel-face-switch">
                <div class="switch-panel">
                  <div class="switch-badge">登录入口</div>
                  <div class="switch-title">已经有账号？</div>
                  <div class="switch-sub">回到左侧书房门内，继续你之前的学习进度。</div>
                  <button class="btn-ghost switch-btn" @click="closeRegister">切换到登录</button>
                </div>
              </section>
            </div>
          </div>

          <div class="panel-side" :class="{ active: registerOpen, inactive: !registerOpen }">
            <div class="panel-track" :class="{ shifted: registerOpen }">
              <section class="panel-face panel-face-switch">
                <div class="switch-panel">
                  <div class="switch-badge">注册入口</div>
                  <div class="switch-title">还没有账号？</div>
                  <div class="switch-sub">右侧为新旅程预留了位置，点击后切换成注册表单。</div>
                  <button class="btn-ghost switch-btn" @click="openRegister">切换到注册</button>
                </div>
              </section>

              <section class="panel-face panel-face-form">
                <div class="panel-title">创建账号</div>
                <div class="panel-sub">加入书房，开启你的学习旅程</div>
                <div class="form-group">
                  <label>用户名</label>
                  <input v-model="registerForm.username" type="text" placeholder="请输入用户名" />
                </div>
                <div class="form-group">
                  <label>密码</label>
                  <input v-model="registerForm.password" type="password" placeholder="至少6位" />
                </div>
                <div class="form-group">
                  <label>确认密码</label>
                  <input v-model="registerForm.password2" type="password" placeholder="再次输入密码" />
                </div>
                <div class="form-group">
                  <label>邮箱（用于找回密码）</label>
                  <input v-model="registerForm.email" type="email" placeholder="your@email.com" />
                </div>
                <button class="btn-main" @click="doRegister">立即注册</button>
                <div class="msg" :class="registerMsg.type">{{ registerMsg.text }}</div>
              </section>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-view,
.stage {
  width: 100%;
  min-height: 100vh;
}

.login-view {
  overflow: hidden;
  background: #000;
}

.stage {
  position: relative;
  width: 100vw;
  height: 100vh;
  perspective: 2000px;
}

.bg-overlay {
  position: absolute;
  inset: 0;
  background-position: center;
  background-repeat: no-repeat;
  background-size: cover;
  z-index: 20;
  pointer-events: none;
}

.door-leaf {
  position: absolute;
  top: 0;
  height: 100%;
  width: 50%;
  transition:
    transform 2s cubic-bezier(0.4, 0, 0.2, 1),
    filter 0.5s;
  z-index: 10;
  overflow: hidden;
}

.door-left {
  left: 0;
  transform-origin: left center;
}

.door-right {
  right: 0;
  transform-origin: right center;
}

.door-left img {
  position: absolute;
  width: 200%;
  height: 110%;
  top: 1.67vh;
  left: -11.1%;
  object-fit: fill;
  display: block;
  pointer-events: none;
}

.door-right img {
  position: absolute;
  width: 200%;
  height: 111%;
  top: 0.71vh;
  right: -11.3%;
  object-fit: fill;
  display: block;
  pointer-events: none;
}

.door-left.open {
  transform: rotateY(-110deg);
}

.door-right.open {
  transform: rotateY(110deg);
}

.door-circle {
  position: fixed;
  z-index: 50;
  border-radius: 50%;
  cursor: pointer;
  border: none;
  background: transparent;
  width: 9vw;
  height: 9vw;
  transform: translate(-50%, -50%);
}

#circleL {
  left: 44.16vw;
  top: 58.25vh;
}

#circleR {
  left: 55.9vw;
  top: 58.66vh;
}

.login-mask {
  position: fixed;
  inset: 0;
  z-index: 150;
  display: none;
}

.login-mask.active {
  display: block;
}

.white-flash {
  position: fixed;
  inset: 0;
  background: white;
  z-index: 1000;
  opacity: 0;
  pointer-events: none;
  transition: opacity 1s;
}

.white-flash.active {
  opacity: 1;
}

.hint-text {
  position: fixed;
  bottom: 8vh;
  left: 50%;
  transform: translateX(-50%);
  z-index: 40;
  color: #fff;
  font-size: 1.6vw;
  font-weight: bold;
  letter-spacing: 0.3em;
  text-shadow:
    0 0 10px rgba(255, 220, 100, 0.9),
    0 0 25px rgba(255, 180, 0, 0.7),
    0 0 50px rgba(255, 140, 0, 0.4);
  white-space: nowrap;
  pointer-events: none;
  animation: flicker 1.5s ease-in-out infinite;
}

@keyframes flicker {
  0%,
  45%,
  55%,
  100% {
    opacity: 1;
  }

  50% {
    opacity: 0.1;
  }
}

.auth-container {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%) scale(0.85);
  z-index: 200;
  opacity: 0;
  pointer-events: none;
  transition: all 0.5s;
  width: 760px;
}

.auth-container.active {
  opacity: 1;
  transform: translate(-50%, -50%) scale(1);
  pointer-events: auto;
}

.auth-box {
  background: rgba(255, 255, 255, 0.96);
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
  display: flex;
  overflow: hidden;
  min-height: 420px;
}

.panel-side {
  position: relative;
  flex: 1;
  min-width: 0;
  overflow: hidden;
  transition:
    background 0.35s ease,
    color 0.35s ease;
}

.panel-side:first-child {
  border-right: 1px solid #f0e8d8;
}

.panel-side.inactive {
  background: linear-gradient(135deg, rgba(93, 64, 55, 0.96), rgba(62, 39, 35, 0.94));
  color: #fdf5e6;
}

.panel-side.active {
  background: rgba(255, 255, 255, 0.96);
  color: #3e2723;
}

.panel-track {
  display: flex;
  width: 200%;
  height: 100%;
  transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.panel-track.shifted {
  transform: translateX(-50%);
}

.panel-face {
  width: 50%;
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.panel-face-switch {
  align-items: center;
}

.panel-title {
  font-size: 20px;
  font-weight: bold;
  color: #3e2723;
  margin-bottom: 4px;
}

.panel-sub {
  font-size: 13px;
  color: #999;
  margin-bottom: 24px;
}

.form-group {
  margin-bottom: 14px;
}

.form-group label {
  display: block;
  font-size: 13px;
  color: #555;
  margin-bottom: 5px;
}

.form-group input {
  width: 100%;
  padding: 9px 12px;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
  background: #fafafa;
}

.form-group input:focus {
  border-color: #8d6e63;
  background: #fff;
}

.btn-main {
  width: 100%;
  padding: 11px;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.2s;
  margin-top: 4px;
  background: #5d4037;
  color: #f3e5ab;
}

.btn-main:hover {
  background: #4e342e;
}

.btn-ghost {
  width: 100%;
  padding: 11px;
  border: 1.5px solid #8d6e63;
  border-radius: 8px;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.2s;
  margin-top: 10px;
  background: transparent;
  color: #8d6e63;
}

.btn-ghost:hover {
  background: #fdf5e6;
}

.link-btn {
  background: none;
  border: none;
  color: #8d6e63;
  font-size: 13px;
  cursor: pointer;
  padding: 0;
  text-decoration: underline;
  transition: color 0.2s;
}

.link-btn:hover {
  color: #5d4037;
}

.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  gap: 12px;
}

.row-left {
  justify-content: flex-start;
}

.msg {
  font-size: 12px;
  margin-top: 8px;
  min-height: 16px;
}

.msg.error {
  color: #e53e3e;
}

.msg.success {
  color: #38a169;
}

.forgot-overlay {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.98);
  border-radius: 20px 0 0 20px;
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s;
}

.forgot-overlay.show {
  opacity: 1;
  pointer-events: auto;
}

.switch-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 16px;
}

.switch-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 96px;
  height: 32px;
  padding: 0 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.25);
  color: #fdf5e6;
  font-size: 12px;
  letter-spacing: 0.08em;
}

.switch-title {
  font-size: 24px;
  font-weight: bold;
}

.switch-sub {
  font-size: 14px;
  line-height: 1.7;
  color: rgba(253, 245, 230, 0.88);
}

.switch-btn {
  max-width: 220px;
  width: 100%;
  margin-top: 4px;
  border-color: rgba(253, 245, 230, 0.65);
  color: #fdf5e6;
}

.switch-btn:hover {
  background: rgba(253, 245, 230, 0.12);
}

@media (max-width: 820px) {
  .auth-container {
    width: calc(100vw - 32px);
  }

  .auth-box {
    flex-direction: column;
  }

  .panel-side:first-child {
    border-right: 0;
    border-bottom: 1px solid #f0e8d8;
  }

  .hint-text {
    font-size: 14px;
    bottom: 40px;
  }
}
</style>
