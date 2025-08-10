import { login, logout } from '@/api/user'
import { getToken, setToken, removeToken } from '@/utils/auth'
import router, { resetRouter } from '@/router'
import request from '@/utils/request'

const state = {
  token: getToken(),
  name: '',
  avatar: '',
  introduction: '',
  roles: []
}

const mutations = {
  SET_TOKEN: (state, token) => {
    state.token = token
  },
  SET_INTRODUCTION: (state, introduction) => {
    state.introduction = introduction
  },
  SET_NAME: (state, name) => {
    state.name = name
  },
  SET_AVATAR: (state, avatar) => {
    state.avatar = avatar
  },
  SET_ROLES: (state, roles) => {
    state.roles = roles
  }
}

const actions = {
  // 真实登录
  login({ commit }, userInfo) {
    const { username, password } = userInfo
    return new Promise((resolve, reject) => {
      console.log('🔐 开始真实登录:', username)

      // 调用真实的登录API
      request({
        url: '/user/login',  // 确保这个路径与后端一致
        method: 'post',
        data: {
          username: username.trim(),
          password: password
        }
      }).then(response => {
        console.log('🔐 登录响应:', response)

        // 根据你的后端响应格式处理
        let token = null

        if (response.code === 1 && response.data) {
          // 格式1: {code: 1, data: {token: "xxx"}}
          token = response.data.token || response.data
        } else if (response.token) {
          // 格式2: {token: "xxx"}
          token = response.token
        } else if (typeof response === 'string') {
          // 格式3: 直接返回token字符串
          token = response
        }

        if (token) {
          console.log('✅ 登录成功，获取到token:', token.substring(0, 20) + '...')
          commit('SET_TOKEN', token)
          setToken(token)
          resolve()
        } else {
          console.error('❌ 登录响应中没有找到token:', response)
          reject(new Error(response.msg || response.message || '登录失败，未获取到token'))
        }
      }).catch(error => {
        console.error('❌ 登录请求失败:', error)

        if (error.response) {
          const errorMsg = error.response.data?.msg || error.response.data?.message || `登录失败 (${error.response.status})`
          reject(new Error(errorMsg))
        } else {
          reject(new Error('网络错误，登录请求失败'))
        }
      })
    })
  },

  // 获取用户信息
  getInfo({ commit, state }) {
    return new Promise((resolve, reject) => {
      console.log('👤 开始获取用户信息...')

      // 先尝试调用真实的用户信息接口
      request({
        url: '/user/info',  // 或 /user/profile, /auth/userinfo 等，根据你的后端调整
        method: 'get'
      }).then(response => {
        console.log('👤 用户信息响应:', response)

        let userData = null

        if (response.code === 1 && response.data) {
          userData = response.data
        } else if (response.name || response.username) {
          userData = response
        }

        if (userData) {
          const { roles, name, avatar, introduction, username } = userData

          // 处理角色信息
          let userRoles = roles || ['user']  // 默认角色
          if (typeof userRoles === 'string') {
            userRoles = [userRoles]
          }

          commit('SET_ROLES', userRoles)
          commit('SET_NAME', name || username || '用户')
          commit('SET_AVATAR', avatar || require('@/assets/images/avatar.jpg'))
          commit('SET_INTRODUCTION', introduction || '欢迎使用智途引擎！')

          console.log('✅ 用户信息设置成功')
          resolve(userData)
        } else {
          console.error('❌ 用户信息响应格式异常:', response)
          reject(new Error('获取用户信息失败'))
        }
      }).catch(error => {
        console.error('❌ 获取用户信息失败:', error)

        // 如果用户信息接口不存在或失败，使用基础用户信息
        if (error.response && error.response.status === 404) {
          console.log('🔧 用户信息接口不存在，使用基础信息')
          const basicUserData = {
            roles: ['user'],
            name: '用户',
            avatar: require('@/assets/images/avatar.jpg'),
            introduction: '欢迎使用智途引擎！'
          }

          commit('SET_ROLES', basicUserData.roles)
          commit('SET_NAME', basicUserData.name)
          commit('SET_AVATAR', basicUserData.avatar)
          commit('SET_INTRODUCTION', basicUserData.introduction)

          resolve(basicUserData)
        } else {
          reject(error)
        }
      })
    })
  },

  // 用户登出
  logout({ commit, state, dispatch }) {
    return new Promise((resolve, reject) => {
      console.log('👋 开始登出...')

      // 可选：调用后端登出接口
      request({
        url: '/user/logout',
        method: 'post'
      }).then(() => {
        console.log('✅ 后端登出成功')
      }).catch(error => {
        console.log('⚠️ 后端登出接口调用失败，继续前端登出流程:', error.message)
      }).finally(() => {
        // 无论后端登出是否成功，都执行前端登出
        commit('SET_TOKEN', '')
        commit('SET_ROLES', [])
        removeToken()
        resetRouter()

        // 重置访问的视图和缓存视图
        dispatch('tagsView/delAllViews', null, { root: true })

        console.log('✅ 前端登出完成')
        resolve()
      })
    })
  },

  // 重置token
  resetToken({ commit }) {
    return new Promise(resolve => {
      console.log('🔄 重置token...')
      commit('SET_TOKEN', '')
      commit('SET_ROLES', [])
      removeToken()
      resolve()
    })
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions
}
