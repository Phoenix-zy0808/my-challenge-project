<template>
  <div class="welcome-container">
    <div class="main-content">
      <div class="logo-container">
        <span class="logo-text">智途引擎</span>
      </div>
      <h1 class="main-title">多智能体协同的自适应学习导航系统</h1>
      <div class="button-group">
        <el-button class="glass-button" @click="goToLogin">登录</el-button>
        <el-button class="glass-button" @click="goToRegister">注册</el-button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Welcome',
  methods: {
    goToLogin() {
      this.$router.push({ path: '/login' }) // 点击后，跳转到原始登录页
    },
    goToRegister() {
      this.$router.push({ path: '/register' }) // 确保这里是指向'/register'
      // 以后可以跳转到: this.$router.push({ path: '/register' })
    }
  }
}
</script>

<style lang="scss" scoped>
// --- 动画效果定义 (不变) ---
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes slideUp { from { transform: translateY(30px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }

.welcome-container {
  font-family: 'Noto Sans SC', sans-serif;
  height: 100vh;
  width: 100%;
  background-image: url('~@/assets/login-bg/login-bg.png'); // 请确保背景图路径正确
  background-size: cover;
  background-position: center center;
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;

  .main-content {
    text-align: center;
  }

  // --- Logo样式微调 ---
  .logo-container {
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    margin-bottom: 20px;
    animation: slideUp 1s ease-out;
  }

  .logo-text {
    font-size: 36px; // 稍微加大字号
    font-weight: 700; // 加粗
  }

  // --- 主标题样式微调 ---
  .main-title {
    color: #fff;
    font-size: 52px; // 稍微加大字号
    font-weight: 700; // 加粗
    letter-spacing: 1px; // 减小字间距
    margin: 0 0 60px 0; // 增加与按钮的距离
    line-height: 1.3;
    text-shadow: 2px 2px 12px rgba(0, 0, 0, 0.7);
    animation: slideUp 1s ease-out 0.1s;
    animation-fill-mode: backwards;
  }

  .button-group {
    animation: slideUp 1s ease-out 0.2s;
    animation-fill-mode: backwards;
  }

  // --- 按钮样式微调，使其更像图片中的效果 ---
  .glass-button {
    background: rgba(255, 255, 255, 0.1); // 降低背景透明度，使其更透明
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: white;
    font-size: 16px; // 减小字号
    font-weight: 400; // 字体变细
    padding: 10px 60px; // 调整内边距，使其更细长
    border-radius: 50px;
    margin: 0 15px;
    transition: all 0.3s ease;
  }

  .glass-button:hover {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.5);
    transform: translateY(-3px) scale(1.03);
    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
  }
}

// 响应式部分保持不变
@media (max-width: 768px) {
  .welcome-container {
    .main-title { font-size: 36px; padding: 0 20px; }
    .logo-text { font-size: 28px; }
    .button-group { flex-direction: column; align-items: center; width: 100%; }
    .glass-button { width: 80%; max-width: 300px; margin: 10px 0; }
  }
}
</style>
