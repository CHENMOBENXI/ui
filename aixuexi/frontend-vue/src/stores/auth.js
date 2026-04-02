import { defineStore } from 'pinia'
import { authApi } from '../services/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    initialized: false
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.user)
  },
  actions: {
    async restoreSession() {
      try {
        const data = await authApi.check()
        this.user = data.logged_in ? data.user : null
      } catch {
        this.user = null
      } finally {
        this.initialized = true
      }
    },
    async login(payload) {
      const data = await authApi.login(payload)
      this.user = data.user
      this.initialized = true
      return data
    },
    async register(payload) {
      return authApi.register(payload)
    },
    async logout() {
      await authApi.logout()
      this.user = null
    }
  }
})
