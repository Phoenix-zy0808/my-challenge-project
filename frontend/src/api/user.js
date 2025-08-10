import request from '@/utils/request'

// 登录方法
export function login(data) {
  return request({
    url: '/user/login', // 修改为真实后端登录接口地址
    method: 'post',
    data
  })
}

// 注册方法 (新增)
export function register(data) {
  return request({
    url: '/user/register', // 新增真实后端注册接口地址
    method: 'post',
    data
  })
}

// 获取用户信息的方法
export function getInfo(token) {
  return request({
    url: '/user/info', // 假设获取用户信息的地址是这个
    method: 'get',
    params: { token }
  })
}

// 登出方法
export function logout() {
  return request({
    url: '/user/logout', // 假设登出地址是这个
    method: 'post'
  })
}
