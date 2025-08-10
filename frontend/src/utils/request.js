import axios from 'axios'
import { MessageBox, Message } from 'element-ui'
import store from '@/store'
import { getToken } from '@/utils/auth'

// 添加一个标志位，防止重复弹出"重新登录"的对话框
let isReloginMessageBoxShowing = false

// create an axios instance
const service = axios.create({
  baseURL: process.env.VUE_APP_BASE_API,
  timeout: 10000 // 增加超时时间到10秒
})

// request interceptor
service.interceptors.request.use(
  config => {
    const token = store.getters.token

    console.log('📤 发送请求:', config.method.toUpperCase(), config.url)
    console.log('📤 请求参数:', config.params || config.data)

    if (token) {
      // 【关键】确保正确设置认证头
      config.headers['Authorization'] = 'Bearer ' + token
      console.log('📤 携带认证头:', 'Bearer ' + token.substring(0, 20) + '...')
    } else {
      console.log('⚠️ 没有token，发送匿名请求')
    }

    console.log('📤 最终请求头:', config.headers)

    return config
  },
  error => {
    console.log('📤 请求拦截器错误:', error)
    return Promise.reject(error)
  }
)

// response interceptor
service.interceptors.response.use(
  response => {
    const res = response.data
    const config = response.config

    console.log('📥 收到响应:', response.status, config.url)
    console.log('📥 响应数据:', res)

    // 绿色通道，用于登录等不需要统一处理code的接口
    if (config.url.includes('/user/login') || config.url.includes('/user/register')) {
      return res
    }

    // 与后端约定，code为1代表业务成功
    if (res.code !== 1) {
      console.log('❌ 业务失败:', res.code, res.msg)

      Message({
        message: res.msg || 'Error',
        type: 'error',
        duration: 5 * 1000
      })

      // 检查Token相关的错误码
      if (res.code === 401 || res.code === 50008 || res.code === 50012 || res.code === 50014) {
        console.log('🔐 认证失败，需要重新登录')

        if (!isReloginMessageBoxShowing) {
          isReloginMessageBoxShowing = true
          MessageBox.confirm('登录已过期，请重新登录', '确认登出', {
            confirmButtonText: '重新登录',
            cancelButtonText: '取消',
            type: 'warning'
          }).then(() => {
            store.dispatch('user/resetToken').then(() => {
              location.reload()
            })
          }).catch(() => {
            isReloginMessageBoxShowing = false
          })
        }
      }
      return Promise.reject(new Error(res.msg || 'Error'))
    } else {
      console.log('✅ 业务成功')
      return res
    }
  },
  error => {
    console.log('📥 响应错误详情:')
    console.log('  URL:', error.config?.url)
    console.log('  方法:', error.config?.method)
    console.log('  状态码:', error.response?.status)
    console.log('  响应数据:', error.response?.data)
    console.log('  错误信息:', error.message)

    if (error.response) {
      const status = error.response.status

      // 特别处理401错误
      if (status === 401) {
        console.log('🔐 收到401错误，认证失败')
        console.log('  当前token存在:', !!store.getters.token)
        console.log('  可能原因:')
        console.log('    1. token已过期')
        console.log('    2. token格式不正确')
        console.log('    3. 后端认证配置有问题')
        console.log('    4. 尚未登录')

        if (!isReloginMessageBoxShowing) {
          isReloginMessageBoxShowing = true

          const currentToken = store.getters.token
          let message = '认证失败，需要重新登录'

          if (!currentToken) {
            message = '尚未登录，请先登录'
          } else if (currentToken.includes('fake')) {
            message = '当前使用的是测试token，请使用真实账号登录'
          }

          MessageBox.confirm(message, '认证失败', {
            confirmButtonText: '去登录',
            cancelButtonText: '取消',
            type: 'warning'
          }).then(() => {
            store.dispatch('user/resetToken').then(() => {
              // 跳转到登录页面
              this.$router.push('/login')
              // 或者刷新页面
              // location.reload()
            })
          }).catch(() => {
            isReloginMessageBoxShowing = false
          })
        }
      } else {
        // 其他HTTP错误
        let message = `请求失败 (${status})`

        switch (status) {
          case 403:
            message = '权限不足'
            break
          case 404:
            message = '接口不存在'
            break
          case 500:
            message = '服务器内部错误'
            break
        }

        Message({
          message: message,
          type: 'error',
          duration: 5 * 1000
        })
      }
    } else if (error.request) {
      console.log('🌐 网络错误，没有收到响应')
      console.log('  检查项目:')
      console.log('    1. cpolar地址是否有效:', 'http://4d147d8a.r30.cpolar.top')
      console.log('    2. 后端服务是否正常运行')
      console.log('    3. 网络连接是否正常')

      Message({
        message: '网络连接失败，请检查后端服务',
        type: 'error',
        duration: 5 * 1000
      })
    } else {
      console.log('⚙️ 请求配置错误:', error.message)
      Message({
        message: error.message,
        type: 'error',
        duration: 5 * 1000
      })
    }

    return Promise.reject(error)
  }
)

export default service
