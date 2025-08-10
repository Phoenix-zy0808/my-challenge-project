<template>
  <div class="dashboard-container">
    <div class="container">
      <!-- 头部欢迎区域 -->
      <div class="welcome-card">
        <div class="welcome-content">
          <div class="welcome-text">
            <h1 class="welcome-title">
              欢迎回来，{{ userName }}同学！ 👋
            </h1>
            <p class="welcome-subtitle">
              现在是 {{ currentDate }} {{ currentTime }}
            </p>
          </div>
          <div class="study-time-card">
            <div class="study-time-label">今日学习时长</div>
            <div class="study-time-value">{{ todayStudyTime }}小时</div>
            <button
              class="study-control-btn"
              :class="{ 'studying': isStudying }"
              @click="isStudying ? stopStudying() : startStudying()"
            >
              {{ isStudying ? '停止学习' : '开始学习' }}
            </button>
          </div>
        </div>
      </div>

      <!-- AI智能分析区域 -->
      <div class="ai-analysis-card">
        <div class="ai-analysis-content">
          <div class="ai-info">
            <div class="ai-icon" :class="{ 'ai-analyzing': aiAnalyzing }">
              🧠
            </div>
            <div class="ai-text">
              <h2 class="ai-title">AI智能诊断系统</h2>
              <p class="ai-subtitle">深度推理大模型为您提供个性化学习分析</p>
            </div>
          </div>
          <button
            class="ai-btn"
            :class="{ 'ai-btn-disabled': aiAnalyzing }"
            :disabled="aiAnalyzing"
            @click="triggerAIAnalysis"
          >
            <span v-if="aiAnalyzing" class="ai-loading">
              <div class="spinner" />
              分析中...
            </span>
            <span v-else>开始智能分析</span>
          </button>
        </div>
      </div>

      <div class="main-grid">
        <!-- 个性化学习路径 -->
        <div class="learning-path-card">
          <div class="card-header">
            <h2 class="card-title">
              📚 个性化学习路径
            </h2>
            <span class="card-subtitle">AI动态规划</span>
          </div>

          <div class="path-container">
            <!-- 进度线 -->
            <div class="progress-line" />

            <!-- 学习节点 -->
            <div class="path-nodes">
              <div
                v-for="(stage, index) in learningPath"
                :key="stage.id"
                class="path-node"
                :class="getNodeClass(stage.status)"
                @click="openStageModal(stage)"
              >
                <div class="node-circle" :style="{ backgroundColor: getStatusColor(stage.status) }">
                  <span v-if="stage.status === 'completed'">✓</span>
                  <span v-else-if="stage.status === 'current'">{{ stage.id }}</span>
                  <span v-else>🔒</span>
                </div>

                <div class="node-label">
                  <div class="node-name">{{ stage.name }}</div>
                  <div class="node-difficulty">{{ getDifficultyIcon(stage.difficulty) }}</div>
                  <div v-if="stage.status === 'current'" class="node-progress">
                    {{ stage.progress }}%
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 在这里添加新内容 - 就是在第88行上面 -->
          <!-- 添加学习建议卡片 -->
          <div class="learning-suggestions">
            <h3 class="suggestions-title">📖 当前阶段学习建议</h3>
            <div class="suggestion-cards">
              <div class="suggestion-card">
                <span class="suggestion-icon">⏰</span>
                <div class="suggestion-text">
                  <div class="suggestion-label">建议学习时间</div>
                  <div class="suggestion-value">每日2-3小时</div>
                </div>
              </div>
              <div class="suggestion-card">
                <span class="suggestion-icon">📚</span>
                <div class="suggestion-text">
                  <div class="suggestion-label">重点知识点</div>
                  <div class="suggestion-value">二重积分计算</div>
                </div>
              </div>
              <div class="suggestion-card">
                <span class="suggestion-icon">🎯</span>
                <div class="suggestion-text">
                  <div class="suggestion-label">练习目标</div>
                  <div class="suggestion-value">掌握率达80%</div>
                </div>
              </div>
            </div>
          </div>

          <!-- 学习统计小卡片 - 在学习建议下面添加 -->
          <div class="quick-stats">
            <div class="quick-stat-item">
              <span class="stat-number">{{ learningPath.filter(s => s.status === 'completed').length }}</span>
              <span class="stat-label">已完成阶段</span>
            </div>
            <div class="quick-stat-item">
              <span class="stat-number">{{ Math.round(overallProgress) }}%</span>
              <span class="stat-label">总体进度</span>
            </div>
            <div class="quick-stat-item">
              <span class="stat-number">65%</span>
              <span class="stat-label">当前阶段</span>
            </div>
          </div>

          <!-- 整体进度 -->
          <div class="overall-progress">
            <div class="progress-header">
              <span class="progress-label">总体学习进度</span>
              <span class="progress-value">{{ overallProgress }}%</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: overallProgress + '%' }" />
            </div>
          </div>
        </div>

        <!-- AI智能推荐 -->
        <div class="recommendations-card">
          <h2 class="card-title">
            ⚡ AI智能推荐
          </h2>

          <div class="recommendations-list">
            <div
              v-for="(rec, index) in aiRecommendations"
              :key="index"
              class="recommendation-item"
              :class="getRecommendationClass(rec.type)"
            >
              <div class="rec-content">
                <div class="rec-icon" :class="getRecommendationIconClass(rec.type)">
                  {{ getRecommendationIcon(rec.type) }}
                </div>
                <div class="rec-text">
                  <h3 class="rec-title">{{ rec.title }}</h3>
                  <p class="rec-description">{{ rec.content }}</p>
                </div>
                <div class="rec-arrow">›</div>
              </div>
              <button
                class="rec-button"
                :class="getRecommendationButtonClass(rec.type)"
                @click="handleRecommendationAction(rec)"
              >
                {{ rec.action }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="bottom-grid">
        <!-- 认知能力分析 -->
        <div class="ability-card">
          <h2 class="card-title">
            📊 认知能力分析
          </h2>

          <div class="ability-list">
            <div
              v-for="(ability, index) in abilityData"
              :key="index"
              class="ability-item"
            >
              <div class="ability-info">
                <span class="ability-name">{{ ability.name }}</span>
                <span class="ability-score" :style="{ color: ability.color }">{{ ability.score }}%</span>
              </div>
              <div class="ability-bar">
                <div
                  class="ability-fill"
                  :style="{
                    width: ability.score + '%',
                    backgroundColor: ability.color
                  }"
                />
              </div>
            </div>
          </div>

          <div class="overall-ability">
            <div class="overall-score">{{ overallAbilityScore }}</div>
            <div class="overall-label">综合认知水平</div>
            <div class="overall-improvement">↗ 较上周提升 {{ weeklyImprovement }}%</div>
          </div>
        </div>

        <!-- 学习统计 -->
        <div class="stats-card">
          <h2 class="card-title">
            ⏰ 学习数据统计
          </h2>

          <div class="stats-grid">
            <div
              v-for="(stat, index) in learningStats"
              :key="index"
              class="stat-item"
              :class="stat.bgClass"
            >
              <div class="stat-value" :class="stat.textClass">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>

          <div class="weekly-goal">
            <h3 class="goal-title">本周学习目标</h3>
            <div class="goal-progress">
              <div class="goal-info">
                <span class="goal-text">完成练习题</span>
                <span class="goal-numbers">{{ weeklyGoal.completed }}/{{ weeklyGoal.total }}</span>
              </div>
              <div class="goal-bar">
                <div
                  class="goal-fill"
                  :style="{ width: (weeklyGoal.completed / weeklyGoal.total * 100) + '%' }"
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 阶段详情模态框 -->
      <div
        v-if="showStageModal"
        class="modal-overlay"
        @click.self="closeStageModal"
      >
        <div class="modal-content">
          <h3 class="modal-title" :style="{ color: selectedStage && selectedStage.color }">
            阶段 {{ selectedStage && selectedStage.id }}
          </h3>
          <h4 class="modal-subtitle">{{ selectedStage && selectedStage.name }}</h4>
          <p class="modal-status">状态：{{ selectedStage && getStatusText(selectedStage.status) }}</p>

          <div v-if="selectedStage && selectedStage.status === 'current'" class="modal-progress">
            <div class="modal-progress-header">
              <span class="modal-progress-label">完成进度</span>
              <span class="modal-progress-value">{{ selectedStage.progress }}%</span>
            </div>
            <div class="modal-progress-bar">
              <div
                class="modal-progress-fill"
                :style="{ width: selectedStage.progress + '%' }"
              />
            </div>
          </div>

          <div class="modal-buttons">
            <button
              v-if="selectedStage && selectedStage.status === 'completed'"
              class="modal-btn modal-btn-danger"
              @click="resetStage"
            >
              重置阶段
            </button>
            <button
              v-else-if="selectedStage && selectedStage.status === 'current'"
              class="modal-btn modal-btn-success"
              @click="completeStage"
            >
              完成阶段
            </button>
            <button
              class="modal-btn modal-btn-default"
              @click="closeStageModal"
            >
              关闭
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AIStudentDashboard',
  data() {
    return {
      userName: '小明',
      currentTime: '',
      currentDate: '',
      studyStartTime: null,
      studyDuration: 0, // 以秒为单位
      isStudying: false,
      todayStudyTime: '0.0',
      aiAnalyzing: false,
      showStageModal: false,
      selectedStage: null,
      overallProgress: 54,
      overallAbilityScore: 78.2,
      weeklyImprovement: 5.2,

      learningPath: [
        { id: 1, name: '基础入门', status: 'completed', progress: 100, difficulty: 'easy' },
        { id: 2, name: '核心概念', status: 'completed', progress: 100, difficulty: 'medium' },
        { id: 3, name: '进阶应用', status: 'completed', progress: 100, difficulty: 'medium' },
        { id: 4, name: '当前阶段', status: 'current', progress: 65, difficulty: 'hard' },
        { id: 5, name: '高级技能', status: 'locked', progress: 0, difficulty: 'hard' },
        { id: 6, name: '专家级别', status: 'locked', progress: 0, difficulty: 'expert' },
        { id: 7, name: '大师境界', status: 'locked', progress: 0, difficulty: 'master' }
      ],

      abilityData: [
        { name: '逻辑推理', score: 85, color: '#4ECDC4' },
        { name: '数学计算', score: 72, color: '#45B7D1' },
        { name: '概念理解', score: 90, color: '#96CEB4' },
        { name: '应用能力', score: 68, color: '#FFEAA7' },
        { name: '创新思维', score: 75, color: '#DDA0DD' }
      ],

      aiRecommendations: [
        {
          type: 'urgent',
          title: '薄弱环节检测',
          content: '二重积分计算准确率较低，建议加强练习',
          action: '开始练习'
        },
        {
          type: 'suggestion',
          title: 'AI学习建议',
          content: '根据您的学习模式，推荐晚上8-10点学习效果最佳',
          action: '查看详情'
        },
        {
          type: 'achievement',
          title: '学习成就',
          content: '恭喜！您的线性代数掌握度达到90%',
          action: '继续保持'
        }
      ],

      learningStats: [
        { value: '127', label: '累计学习天数', bgClass: 'stat-blue', textClass: 'text-blue' },
        { value: '89.5%', label: '平均正确率', bgClass: 'stat-green', textClass: 'text-green' },
        { value: '2,456', label: '解题数量', bgClass: 'stat-purple', textClass: 'text-purple' },
        { value: '15', label: '知识点掌握', bgClass: 'stat-yellow', textClass: 'text-yellow' }
      ],

      weeklyGoal: {
        completed: 15,
        total: 20
      }
    }
  },

  mounted() {
    this.updateTime()
    setInterval(this.updateTime, 1000)
  },
  methods: {
    updateStudyTime() {
      let totalSeconds = this.studyDuration / 1000 // 已累计的学习时长

      // 如果正在学习，加上当前这次的时长
      if (this.isStudying && this.studyStartTime) {
        const currentSessionTime = (Date.now() - this.studyStartTime) / 1000
        totalSeconds += currentSessionTime
      }

      // 转换为小时并保留一位小数
      this.todayStudyTime = (totalSeconds / 3600).toFixed(1)
    },
    // 开始学习
    startStudying() {
      this.isStudying = true
      this.studyStartTime = Date.now()
      console.log('开始学习')
    },

    // 停止学习
    stopStudying() {
      if (this.isStudying && this.studyStartTime) {
        this.studyDuration += Date.now() - this.studyStartTime
        this.isStudying = false
        this.studyStartTime = null
        console.log('停止学习，累计时长：', this.todayStudyTime, '小时')
      }
    },
    updateTime() {
      const now = new Date()
      this.currentDate = now.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long'
      })
      this.currentTime = now.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
      })
      this.updateStudyTime()
    },

    triggerAIAnalysis() {
      this.aiAnalyzing = true
      setTimeout(() => {
        this.aiAnalyzing = false
        alert('AI分析完成！发现2个优化建议')
      }, 2000)
    },

    getStatusColor(status) {
      switch (status) {
        case 'completed': return '#2ECC71'
        case 'current': return '#4ECDC4'
        case 'locked': return '#BDC3C7'
        default: return '#BDC3C7'
      }
    },

    getNodeClass(status) {
      return {
        'node-completed': status === 'completed',
        'node-current': status === 'current',
        'node-locked': status === 'locked'
      }
    },

    getDifficultyIcon(difficulty) {
      switch (difficulty) {
        case 'easy': return '⭐'
        case 'medium': return '⭐⭐'
        case 'hard': return '⭐⭐⭐'
        case 'expert': return '⭐⭐⭐⭐'
        case 'master': return '⭐⭐⭐⭐⭐'
        default: return '⭐'
      }
    },

    getStatusText(status) {
      switch (status) {
        case 'completed': return '已完成'
        case 'current': return '进行中'
        case 'locked': return '未解锁'
        default: return '未知'
      }
    },

    openStageModal(stage) {
      this.selectedStage = {
        ...stage,
        color: this.getStatusColor(stage.status)
      }
      this.showStageModal = true
    },

    closeStageModal() {
      this.showStageModal = false
      this.selectedStage = null
    },

    completeStage() {
      const stage = this.learningPath.find(s => s.id === this.selectedStage.id)
      if (stage) {
        stage.status = 'completed'
        stage.progress = 100

        const nextStage = this.learningPath.find(s => s.id === this.selectedStage.id + 1)
        if (nextStage && nextStage.status === 'locked') {
          nextStage.status = 'current'
          nextStage.progress = 0
        }

        this.updateOverallProgress()
      }
      this.closeStageModal()
    },

    resetStage() {
      const stage = this.learningPath.find(s => s.id === this.selectedStage.id)
      if (stage) {
        stage.status = 'current'
        stage.progress = 0

        this.learningPath.forEach(s => {
          if (s.id > this.selectedStage.id) {
            s.status = 'locked'
            s.progress = 0
          }
        })

        this.updateOverallProgress()
      }
      this.closeStageModal()
    },

    updateOverallProgress() {
      const completedStages = this.learningPath.filter(s => s.status === 'completed').length
      const currentStage = this.learningPath.find(s => s.status === 'current')
      const currentProgress = currentStage ? currentStage.progress / 100 : 0
      this.overallProgress = Math.round(((completedStages + currentProgress) / this.learningPath.length) * 100)
    },

    getRecommendationClass(type) {
      return {
        'rec-urgent': type === 'urgent',
        'rec-suggestion': type === 'suggestion',
        'rec-achievement': type === 'achievement'
      }
    },

    getRecommendationIconClass(type) {
      return {
        'icon-urgent': type === 'urgent',
        'icon-suggestion': type === 'suggestion',
        'icon-achievement': type === 'achievement'
      }
    },

    getRecommendationIcon(type) {
      switch (type) {
        case 'urgent': return '🎯'
        case 'suggestion': return '💡'
        case 'achievement': return '🏆'
        default: return '📌'
      }
    },

    getRecommendationButtonClass(type) {
      return {
        'btn-urgent': type === 'urgent',
        'btn-suggestion': type === 'suggestion',
        'btn-achievement': type === 'achievement'
      }
    },

    handleRecommendationAction(rec) {
      alert('正在执行：' + rec.action)
    }
  }
}
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  gap: 20px;
}

/* 卡片基础样式 */
.welcome-card, .ai-analysis-card, .learning-path-card, .recommendations-card,
.ability-card, .stats-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
}

.welcome-card:hover, .ai-analysis-card:hover, .learning-path-card:hover,
.recommendations-card:hover, .ability-card:hover, .stats-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.15);
}

/* 头部欢迎区域 */
.welcome-card {
  padding: 20px;
}

.welcome-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-left: 20px;
}

.welcome-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
}

.welcome-subtitle {
  color: #666;
  font-size: 16px;
}

.study-time-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  border-radius: 12px;
  text-align: center;
}

.study-time-label {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 5px;
}

.study-time-value {
  font-size: 24px;
  font-weight: bold;
}

.study-control-btn {
  background: rgba(255, 255, 255, 0.3);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  margin-top: 10px;
  transition: all 0.3s ease;
}

.study-control-btn:hover {
  background: rgba(255, 255, 255, 0.4);
}

.study-control-btn.studying {
  background: rgba(255, 0, 0, 0.3);
  animation: pulse 2s infinite;
}

/* AI分析区域 */
.ai-analysis-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 30px;
}

.ai-analysis-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ai-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.ai-icon {
  background: rgba(255, 255, 255, 0.2);
  padding: 15px;
  border-radius: 12px;
  font-size: 32px;
  transition: all 0.3s ease;
}

.ai-analyzing {
  animation: pulse 2s infinite;
}

.ai-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 5px;
}

.ai-subtitle {
  opacity: 0.9;
  font-size: 14px;
}

.ai-btn {
  background: rgba(255, 255, 255, 0.2);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.ai-btn:hover:not(.ai-btn-disabled) {
  background: rgba(255, 255, 255, 0.3);
}

.ai-btn-disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.ai-loading {
  display: flex;
  align-items: center;
  gap: 8px;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

/* 主要网格布局 */
.main-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
}

.bottom-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

/* 学习路径 */
.learning-path-card {
  padding: 30px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.card-title {
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.card-subtitle {
  font-size: 14px;
  color: #666;
}

.path-container {
  position: relative;
  margin-bottom: 30px;
}

.progress-line {
  position: absolute;
  top: 32px;
  left: 0;
  right: 0;
  height: 2px;
  background: #e0e0e0;
  border-radius: 1px;
}

.path-nodes {
  display: flex;
  justify-content: space-between;
  position: relative;
  z-index: 10;
}

.path-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.node-circle {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 18px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  transition: all 0.3s ease;
  position: relative;
}

.node-circle:hover {
  transform: scale(1.1);
}

.node-current .node-circle {
  animation: pulse 2s infinite;
  box-shadow: 0 0 20px rgba(78, 205, 196, 0.5);
}

.node-label {
  text-align: center;
}

.node-name {
  font-weight: 600;
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
}

.node-difficulty {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.node-progress {
  font-size: 12px;
  color: #4ECDC4;
  font-weight: bold;
}

/* 整体进度 */
.overall-progress {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.progress-label {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.progress-value {
  font-size: 14px;
  font-weight: bold;
  color: #667eea;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background: #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  border-radius: 4px;
  transition: width 0.5s ease;
}

.learning-suggestions {
  margin-bottom: 20px;
  padding: 20px;
  background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.suggestions-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 15px;
}

.suggestion-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.suggestion-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.suggestion-icon {
  font-size: 20px;
}

.suggestion-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 2px;
}

.suggestion-value {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

/* 添加统计卡片样式 */
.quick-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.quick-stat-item {
  flex: 1;
  text-align: center;
  padding: 16px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.stat-number {
  display: block;
  font-size: 24px;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

/* AI推荐 */
.recommendations-card {
  padding: 30px;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recommendation-item {
  padding: 16px;
  border-radius: 12px;
  border-left: 4px solid transparent;
  transition: all 0.3s ease;
}

.rec-urgent {
  background: #fef2f2;
  border-left-color: #ef4444;
}

.rec-suggestion {
  background: #eff6ff;
  border-left-color: #3b82f6;
}

.rec-achievement {
  background: #f0fdf4;
  border-left-color: #22c55e;
}

.rec-content {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.rec-icon {
  padding: 8px;
  border-radius: 8px;
  font-size: 20px;
  min-width: 36px; /* 添加最小宽度，保证图标区域大小一致 */
  text-align: center; /* 让图标居中显示 */
}

.icon-urgent {
  background: #fee2e2;
}

.icon-suggestion {
  background: #dbeafe;
}

.icon-achievement {
  background: #dcfce7;
}

.rec-text {
  flex: 1;
}

.rec-title {
  font-weight: 600;
  font-size: 16px;
  color: #333;
  margin-bottom: 4px;
}

.rec-description {
  font-size: 14px;
  color: #666;
  line-height: 1.4;
}

.rec-arrow {
  color: #999;
  font-size: 18px;
}

.rec-button {
  font-size: 14px;
  padding: 8px 16px;
  border-radius: 20px;
  border: none;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-urgent {
  background: #fee2e2;
  color: #dc2626;
}

.btn-urgent:hover {
  background: #fecaca;
}

.btn-suggestion {
  background: #dbeafe;
  color: #2563eb;
}

.btn-suggestion:hover {
  background: #bfdbfe;
}

.btn-achievement {
  background: #dcfce7;
  color: #16a34a;
}

.btn-achievement:hover {
  background: #bbf7d0;
}

/* 认知能力分析 */
.ability-card {
  padding: 30px;
}

.ability-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 30px;
}

.ability-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ability-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ability-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.ability-score {
  font-size: 14px;
  font-weight: bold;
}

.ability-bar {
  width: 100%;
  height: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.ability-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s ease;
}

.overall-ability {
  background: linear-gradient(135deg, #f0f9ff 0%, #faf5ff 100%);
  padding: 20px;
  border-radius: 12px;
  text-align: center;
}

.overall-score {
  font-size: 32px;
  font-weight: bold;
  color: #333;
  margin-bottom: 8px;
}

.overall-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.overall-improvement {
  font-size: 12px;
  color: #22c55e;
  font-weight: 600;
}

/* 学习统计 */
.stats-card {
  padding: 30px;
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  border-radius: 12px;
}

.stat-blue {
  background: #eff6ff;
}

.stat-green {
  background: #f0fdf4;
}

.stat-purple {
  background: #faf5ff;
}

.stat-yellow {
  background: #fefce8;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 8px;
}

.text-blue {
  color: #2563eb;
}

.text-green {
  color: #16a34a;
}

.text-purple {
  color: #9333ea;
}

.text-yellow {
  color: #ca8a04;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.weekly-goal {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
}

.goal-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  font-size: 16px;
}

.goal-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.goal-text {
  font-size: 14px;
  color: #666;
}

.goal-numbers {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.goal-bar {
  width: 100%;
  height: 6px;
  background: #e0e0e0;
  border-radius: 3px;
  overflow: hidden;
}

.goal-fill {
  height: 100%;
  background: #3b82f6;
  border-radius: 3px;
  transition: width 0.5s ease;
}

/* 模态框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 16px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3);
  text-align: center;
  max-width: 400px;
  width: 90%;
}

.modal-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 8px;
}

.modal-subtitle {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.modal-status {
  color: #666;
  margin-bottom: 20px;
}

.modal-progress {
  margin-bottom: 20px;
}

.modal-progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.modal-progress-label {
  font-size: 14px;
  color: #666;
}

.modal-progress-value {
  font-size: 14px;
  font-weight: bold;
  color: #3b82f6;
}

.modal-progress-bar {
  width: 100%;
  height: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.modal-progress-fill {
  height: 100%;
  background: #3b82f6;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.modal-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.modal-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.modal-btn-danger {
  background: #ef4444;
  color: white;
}

.modal-btn-danger:hover {
  background: #dc2626;
}

.modal-btn-success {
  background: #22c55e;
  color: white;
}

.modal-btn-success:hover {
  background: #16a34a;
}

.modal-btn-default {
  background: #6b7280;
  color: white;
}

.modal-btn-default:hover {
  background: #4b5563;
}

/* 动画 */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .main-grid, .bottom-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .welcome-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .ai-analysis-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .path-nodes {
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
