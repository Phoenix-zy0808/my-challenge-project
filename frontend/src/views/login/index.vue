<template>
  <div class="login-container">
    <div class="back-button-container">
      <el-button icon="el-icon-arrow-left" circle @click="goBack" />
    </div>

    <div class="login-form-wrapper">
      <el-form ref="loginForm" :model="loginForm" class="login-form" autocomplete="on" label-position="left">

        <div class="title-container">
          <div class="logo-text">智途引擎</div>
          <h3 class="title">用户登录</h3>
        </div>

        <el-form-item prop="username">
          <span class="svg-container">
            <svg-icon icon-class="user" />
          </span>
          <el-input
            ref="username"
            v-model="loginForm.username"
            placeholder="用户名"
            name="username"
            type="text"
            tabindex="1"
            autocomplete="on"
          />
        </el-form-item>

        <el-form-item prop="password">
          <span class="svg-container">
            <svg-icon icon-class="password" />
          </span>
          <el-input
            :key="passwordType"
            ref="password"
            v-model="loginForm.password"
            :type="passwordType"
            placeholder="密码"
            name="password"
            tabindex="2"
            autocomplete="on"
            @keyup.enter.native="handleLogin"
          />
          <span class="show-pwd" @click="showPwd">
            <svg-icon :icon-class="passwordType === 'password' ? 'eye' : 'eye-open'" />
          </span>
        </el-form-item>

        <el-button :loading="loading" type="primary" class="login-button" @click.prevent="handleLogin">
          登 录
        </el-button>

        <div class="tips">
          <span @click="$router.push('/register')">还没有账号？立即注册</span>
        </div>

      </el-form>
    </div>

    <!-- 装饰性元素 -->
    <div class="decoration-circles">
      <div class="circle circle-1" />
      <div class="circle circle-2" />
      <div class="circle circle-3" />
    </div>
  </div>
</template>

<script>
import { validUsername } from '@/utils/validate'
export default {
  name: 'Login',
  data() {
    const validateUsername = (rule, value, callback) => {
      if (!validUsername(value)) {
        callback(new Error('Please enter the correct user name'))
      } else {
        callback()
      }
    }
    const validatePassword = (rule, value, callback) => {
      if (value.length < 6) {
        callback(new Error('The password can not be less than 6 digits'))
      } else {
        callback()
      }
    }
    return {
      loginForm: {
        username: 'admin',
        password: '123456'
      },
      loginRules: {
        username: [{ required: true, trigger: 'blur', validator: validateUsername }],
        password: [{ required: true, trigger: 'blur', validator: validatePassword }]
      },
      passwordType: 'password',
      capsTooltip: false,
      loading: false,
      showDialog: false,
      redirect: undefined,
      otherQuery: {}
    }
  },
  watch: {
    $route: {
      handler: function(route) {
        const query = route.query
        if (query) {
          this.redirect = query.redirect
          this.otherQuery = this.getOtherQuery(query)
        }
      },
      immediate: true
    }
  },
  created() {
    // window.addEventListener('storage', this.afterQRScan)
  },
  mounted() {
    if (this.loginForm.username === '') {
      this.$refs.username.focus()
    } else if (this.loginForm.password === '') {
      this.$refs.password.focus()
    }
  },
  destroyed() {
    // window.removeEventListener('storage', this.afterQRScan)
  },
  methods: {
    checkCapslock(e) {
      const { key } = e
      this.capsTooltip = key && key.length === 1 && (key >= 'A' && key <= 'Z')
    },
    showPwd() {
      if (this.passwordType === 'password') {
        this.passwordType = ''
      } else {
        this.passwordType = 'password'
      }
      this.$nextTick(() => {
        this.$refs.password.focus()
      })
    },
    handleLogin() {
      this.$refs.loginForm.validate(valid => {
        if (valid) {
          this.loading = true
          this.$store.dispatch('user/login', this.loginForm)
            .then(() => {
              this.$router.push({ path: this.redirect || '/', query: this.otherQuery })
              this.loading = false
            })
            .catch(() => {
              this.loading = false
            })
        } else {
          console.log('error submit!!')
          return false
        }
      })
    },
    goBack() {
      this.$router.push('/welcome')
    },
    getOtherQuery(query) {
      return Object.keys(query).reduce((acc, cur) => {
        if (cur !== 'redirect') {
          acc[cur] = query[cur]
        }
        return acc
      }, {})
    }
  }
}
</script>

<style lang="scss">
/* 修复input 背景不协调 和光标变色 */
$cursor: #333;

@supports (-webkit-mask: none) and (not (cater-color: $cursor)) {
  .login-container .el-input input {
    color: $cursor;
  }
}

/* reset element-ui css */
.login-container {
  .el-input {
    display: inline-block;
    height: 50px;
    width: 85%;

    input {
      background: transparent;
      border: 0px;
      -webkit-appearance: none;
      border-radius: 0px;
      padding: 12px 5px 12px 15px;
      color: #333;
      height: 50px;
      caret-color: $cursor;
      font-size: 16px;
      font-weight: 500;

      &:-webkit-autofill {
        box-shadow: 0 0 0px 1000px #fff inset !important;
        -webkit-text-fill-color: #333 !important;
      }

      &::placeholder {
        color: #999;
        font-weight: 400;
      }
    }
  }

  .el-form-item {
    border: 2px solid #e0e6ed;
    background: #ffffff;
    border-radius: 12px;
    margin-bottom: 24px;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    &:hover {
      border-color: #409EFF;
      box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
    }

    &:focus-within {
      border-color: #409EFF;
      box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.1);
    }
  }
}
</style>

<style lang="scss" scoped>
@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(40px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.login-container {
  font-family: 'Noto Sans SC', sans-serif;
  min-height: 100vh;
  width: 100%;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  background-image:
    radial-gradient(circle at 20% 50%, rgba(64, 158, 255, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(129, 236, 236, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 40% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%);
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;

  .back-button-container {
    position: absolute;
    top: 30px;
    left: 30px;
    z-index: 100;

    .el-button {
      background: #ffffff;
      border: 2px solid #409EFF;
      color: #409EFF;
      font-size: 20px;
      width: 55px;
      height: 55px;
      transition: all 0.3s ease;
      box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);

      &:hover {
        background: #409EFF;
        color: #ffffff;
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(64, 158, 255, 0.3);
      }
    }
  }

  .login-form-wrapper {
    background: #ffffff;
    border: 1px solid #e0e6ed;
    border-radius: 20px;
    padding: 50px 40px;
    width: 420px;
    max-width: 90vw;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    animation: slideUp 0.8s ease-out;
  }

  .title-container {
    text-align: center;
    margin-bottom: 40px;

    .logo-text {
      font-size: 28px;
      font-weight: 700;
      color: #1e3c72;
      margin-bottom: 12px;
      text-shadow: 0 2px 4px rgba(30, 60, 114, 0.1);
    }

    .title {
      font-size: 18px;
      color: #666;
      margin: 0;
      font-weight: 500;
    }
  }

  .svg-container {
    padding: 6px 5px 6px 20px;
    color: #666;
    vertical-align: middle;
    width: 30px;
    display: inline-block;
  }

  .show-pwd {
    position: absolute;
    right: 15px;
    top: 12px;
    font-size: 16px;
    color: #999;
    cursor: pointer;
    user-select: none;
    transition: color 0.3s ease;

    &:hover {
      color: #409EFF;
    }
  }

  .login-button {
    width: 100%;
    height: 50px;
    background: linear-gradient(135deg, #409EFF 0%, #1e3c72 100%);
    border: none;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 600;
    margin: 30px 0;
    transition: all 0.3s ease;
    box-shadow: 0 8px 20px rgba(64, 158, 255, 0.3);

    &:hover {
      transform: translateY(-3px);
      box-shadow: 0 12px 35px rgba(64, 158, 255, 0.4);
      background: linear-gradient(135deg, #5dade2 0%, #2471a3 100%);
    }

    &:active {
      transform: translateY(-1px);
    }
  }

  .tips {
    text-align: center;
    font-size: 14px;
    color: #666;

    span {
      cursor: pointer;
      transition: color 0.3s ease;
      font-weight: 500;

      &:hover {
        color: #409EFF;
        text-decoration: underline;
      }
    }
  }

  // 装饰性圆圈
  .decoration-circles {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    z-index: -1;

    .circle {
      position: absolute;
      border-radius: 50%;
      animation: float 6s ease-in-out infinite;

      &.circle-1 {
        width: 120px;
        height: 120px;
        top: 10%;
        left: 10%;
        background: rgba(64, 158, 255, 0.15);
        animation-delay: 0s;
      }

      &.circle-2 {
        width: 80px;
        height: 80px;
        top: 60%;
        right: 15%;
        background: rgba(129, 236, 236, 0.15);
        animation-delay: 2s;
      }

      &.circle-3 {
        width: 100px;
        height: 100px;
        bottom: 20%;
        left: 60%;
        background: rgba(120, 119, 198, 0.15);
        animation-delay: 4s;
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .login-container {
    .login-form-wrapper {
      margin: 20px;
      padding: 40px 30px;
    }

    .back-button-container {
      top: 20px;
      left: 20px;

      .el-button {
        width: 50px;
        height: 50px;
        font-size: 18px;
      }
    }
  }
}
</style>
