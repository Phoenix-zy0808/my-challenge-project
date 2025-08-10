<template>
  <div class="register-container">
    <div class="back-button-container">
      <el-button icon="el-icon-arrow-left" circle @click="goBack" />
    </div>

    <div class="register-form-wrapper">
      <el-form ref="registerForm" :model="registerForm" :rules="registerRules" class="register-form" autocomplete="on" label-position="left">

        <div class="title-container">
          <div class="logo-text">智途引擎</div>
          <h3 class="title">创建新账户</h3>
        </div>

        <el-form-item prop="username">
          <span class="svg-container">
            <svg-icon icon-class="user" />
          </span>
          <el-input
            ref="username"
            v-model="registerForm.username"
            placeholder="请输入用户名"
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
            v-model="registerForm.password"
            :type="passwordType"
            placeholder="请输入密码"
            name="password"
            tabindex="2"
            autocomplete="on"
          />
          <span class="show-pwd" @click="showPwd">
            <svg-icon :icon-class="passwordType === 'password' ? 'eye' : 'eye-open'" />
          </span>
        </el-form-item>

        <el-form-item prop="confirmPassword">
          <span class="svg-container">
            <svg-icon icon-class="password" />
          </span>
          <el-input
            :key="passwordType"
            ref="confirmPassword"
            v-model="registerForm.confirmPassword"
            :type="passwordType"
            placeholder="请确认密码"
            name="confirmPassword"
            tabindex="3"
            autocomplete="on"
            @keyup.enter.native="handleRegister"
          />
        </el-form-item>

        <el-button :loading="loading" type="primary" class="register-button" @click.native.prevent="handleRegister">
          注 册
        </el-button>

        <div class="tips">
          <span @click="$router.push('/login')">已有账号？返回登录</span>
        </div>

      </el-form>
    </div>

    <!-- 装饰性元素 -->
    <div class="decoration-circles">
      <div class="circle circle-1" />
      <div class="circle circle-2" />
      <div class="circle circle-3" />
      <div class="circle circle-4" />
    </div>
  </div>
</template>

<script>
import { register } from '@/api/user'

export default {
  name: 'Register',
  data() {
    // --- 新增：复杂的密码验证逻辑 ---
    const validatePassword = (rule, value, callback) => {
      if (!value) {
        return callback(new Error('密码不能为空'))
      }
      // 检查长度是否在8-18位之间
      if (value.length < 8 || value.length > 18) {
        return callback(new Error('密码长度必须在8-18位之间'))
      }
      // 使用正则表达式检查是否满足“字母、数字、特殊字符”中任意两种
      const regex = /^(?![a-zA-Z]+$)(?!\d+$)(?![^\da-zA-Z]+$).{8,18}$/
      if (!regex.test(value)) {
        // 这个就是您截图里要找的 msg
        return callback(new Error('密码必须由字母、数字、特殊字符中的任意2种组成'))
      }
      callback()
    }
    // --- 结束 ---

    // 自定义确认密码的验证规则
    const validateConfirmPassword = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再次输入密码'))
      } else if (value !== this.registerForm.password) {
        callback(new Error('两次输入的密码不一致!'))
      } else {
        callback()
      }
    }
    return {
      registerForm: {
        username: '',
        password: '',
        confirmPassword: ''
      },
      registerRules: {
        username: [{ required: true, message: '用户名不能为空', trigger: 'blur' }],
        // --- 修改：应用新的密码验证规则 ---
        password: [{ required: true, validator: validatePassword, trigger: 'blur' }],
        confirmPassword: [{ required: true, validator: validateConfirmPassword, trigger: 'blur' }]
      },
      passwordType: 'password',
      loading: false
    }
  },
  methods: {
    handleRegister() {
      this.$refs.registerForm.validate(valid => {
        if (valid) {
          this.loading = true
          register({
            username: this.registerForm.username,
            password1: this.registerForm.password,
            password2: this.registerForm.confirmPassword
          }).then(response => {
            if (response.code === 0) {
              this.$message.success('注册成功！即将跳转到登录页...')
              setTimeout(() => {
                this.$router.push('/login')
              }, 1500)
            } else {
              this.$message.error(response.msg || '注册失败')
              this.loading = false
            }
          }).catch(error => {
            console.error('捕获到的API请求错误详情: ', error)
            this.$message.error('注册请求失败，请检查网络或查看控制台')
            this.loading = false
          })
        } else {
          console.log('表单验证失败!!')
          return false
        }
      })
    },
    goBack() {
      // this.$router.push('/welcome') // 根据您的实际需要决定返回到哪里
      this.$router.back()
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
    }
  }
}
</script>

<style lang="scss">
/* 修复input 背景不协调 和光标变色 */
$cursor: #333;

@supports (-webkit-mask: none) and (not (cater-color: $cursor)) {
  .register-container .el-input input {
    color: $cursor;
  }
}

/* reset element-ui css */
.register-container {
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
    margin-bottom: 20px;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    &:hover {
      border-color: #67C23A;
      box-shadow: 0 4px 12px rgba(103, 194, 58, 0.15);
    }

    &:focus-within {
      border-color: #67C23A;
      box-shadow: 0 0 0 3px rgba(103, 194, 58, 0.1);
    }
  }
}
</style>

<style lang="scss" scoped>
@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-25px) rotate(180deg); }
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

.register-container {
  font-family: 'Noto Sans SC', sans-serif;
  min-height: 100vh;
  width: 100%;
  background: linear-gradient(135deg, #16a085 0%, #2c5aa0 100%);
  background-image:
    radial-gradient(circle at 25% 25%, rgba(103, 194, 58, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 75% 75%, rgba(52, 152, 219, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 50% 10%, rgba(155, 89, 182, 0.3) 0%, transparent 50%);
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
      border: 2px solid #67C23A;
      color: #67C23A;
      font-size: 20px;
      width: 55px;
      height: 55px;
      transition: all 0.3s ease;
      box-shadow: 0 4px 12px rgba(103, 194, 58, 0.2);

      &:hover {
        background: #67C23A;
        color: #ffffff;
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(103, 194, 58, 0.3);
      }
    }
  }

  .register-form-wrapper {
    background: #ffffff;
    border: 1px solid #e0e6ed;
    border-radius: 20px;
    padding: 40px 40px;
    width: 420px;
    max-width: 90vw;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    animation: slideUp 0.8s ease-out;
  }

  .title-container {
    text-align: center;
    margin-bottom: 35px;

    .logo-text {
      font-size: 28px;
      font-weight: 700;
      color: #16a085;
      margin-bottom: 12px;
      text-shadow: 0 2px 4px rgba(22, 160, 133, 0.1);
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
      color: #67C23A;
    }
  }

  .register-button {
    width: 100%;
    height: 50px;
    background: linear-gradient(135deg, #67C23A 0%, #16a085 100%);
    border: none;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 600;
    margin: 25px 0 20px 0;
    transition: all 0.3s ease;
    box-shadow: 0 8px 20px rgba(103, 194, 58, 0.3);

    &:hover {
      transform: translateY(-3px);
      box-shadow: 0 12px 35px rgba(103, 194, 58, 0.4);
      background: linear-gradient(135deg, #85d262 0%, #1abc9c 100%);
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
        color: #67C23A;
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
      animation: float 8s ease-in-out infinite;

      &.circle-1 {
        width: 100px;
        height: 100px;
        top: 15%;
        left: 15%;
        animation-delay: 0s;
        background: rgba(103, 194, 58, 0.15);
      }

      &.circle-2 {
        width: 80px;
        height: 80px;
        top: 70%;
        right: 20%;
        animation-delay: 2s;
        background: rgba(52, 152, 219, 0.15);
      }

      &.circle-3 {
        width: 120px;
        height: 120px;
        bottom: 25%;
        left: 70%;
        animation-delay: 4s;
        background: rgba(155, 89, 182, 0.15);
      }

      &.circle-4 {
        width: 60px;
        height: 60px;
        top: 30%;
        right: 30%;
        animation-delay: 6s;
        background: rgba(22, 160, 133, 0.15);
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .register-container {
    .register-form-wrapper {
      margin: 20px;
      padding: 35px 30px;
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
