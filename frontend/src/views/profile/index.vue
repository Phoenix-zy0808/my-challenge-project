<template>
  <div class="app-container profile-page">
    <el-row :gutter="20">
      <!-- 左侧个人信息区域 -->
      <el-col :span="8">
        <!-- 个人资料卡片 -->
        <el-card class="user-profile-card">
          <div class="profile-header">
            <div class="avatar-container">
              <el-avatar :size="120" :src="avatarUrl" class="user-avatar" />
              <div class="level-badge">
                <span class="level-text">Lv.{{ userLevel }}</span>
              </div>
            </div>
            <div class="user-info">
              <h2 class="user-name">{{ userName }}</h2>
              <div class="user-title">{{ userTitle }}</div>
              <div class="user-stats">
                <span class="stat-item">
                  <i class="el-icon-trophy"></i>
                  {{ totalAchievements }}个成就
                </span>
                <span class="stat-item">
                  <i class="el-icon-star-on"></i>
                  {{ userExp }} EXP
                </span>
              </div>
            </div>
          </div>

          <!-- 经验值条 -->
          <div class="exp-bar-container">
            <div class="exp-info">
              <span>经验值</span>
              <span>{{ userExp }}/{{ nextLevelExp }}</span>
            </div>
            <el-progress
              :percentage="expPercentage"
              :stroke-width="8"
              color="#FFD700"
              class="exp-bar"
            />
            <div class="next-level-info">距离下一级还需 {{ nextLevelExp - userExp }} EXP</div>
          </div>
        </el-card>

        <!-- 知识点天梯排名 -->
        <el-card class="ranking-card">
          <div slot="header" class="card-header">
            <span class="header-title">🏆 知识点天梯</span>
            <el-button type="text" size="small" @click="refreshRanking">刷新</el-button>
          </div>
          <div class="ranking-list">
            <div v-for="rank in knowledgeRanking" :key="rank.subject" class="ranking-item">
              <div class="rank-subject">{{ rank.subject }}</div>
              <div class="rank-score">掌握度: {{ rank.mastery }}</div>
              <div class="rank-percentile">
                <i class="el-icon-trophy-1" :class="getRankIcon(rank.percentile)"></i>
                超过全国 {{ rank.percentile }}% 用户
              </div>
              <el-progress
                :percentage="rank.mastery * 100"
                :color="getRankColor(rank.percentile)"
                :stroke-width="6"
              />
            </div>
          </div>
        </el-card>

        <!-- 最近学习动态 -->
        <el-card class="timeline-card">
          <div slot="header" class="card-header">
            <span class="header-title">📈 最近学习动态</span>
          </div>
          <el-timeline class="activity-timeline">
            <el-timeline-item
              v-for="(activity, index) in activities"
              :key="index"
              :icon="activity.icon"
              :type="activity.type"
              :timestamp="activity.timestamp"
              :color="activity.color"
            >
              <div class="activity-content">
                <div class="activity-text">{{ activity.content }}</div>
                <div v-if="activity.reward" class="activity-reward">
                  <i class="el-icon-coin"></i>
                  +{{ activity.reward }} EXP
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>

      <!-- 右侧主要内容区域 -->
      <el-col :span="16">
        <!-- 学习统计卡片 -->
        <el-row :gutter="15" class="stats-row">
          <el-col :span="6">
            <div class="stat-card study-time">
              <div class="stat-icon">⏱️</div>
              <div class="stat-value">{{ todayStudyTime }}</div>
              <div class="stat-label">今日学习</div>
              <div class="stat-trend">+15min vs 昨天</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card streak">
              <div class="stat-icon">🔥</div>
              <div class="stat-value">{{ studyStreak }}天</div>
              <div class="stat-label">连续学习</div>
              <div class="stat-trend">保持连胜！</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card accuracy">
              <div class="stat-icon">🎯</div>
              <div class="stat-value">{{ accuracyRate }}%</div>
              <div class="stat-label">平均正确率</div>
              <div class="stat-trend">+5% vs 上周</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card problems">
              <div class="stat-icon">📝</div>
              <div class="stat-value">{{ totalProblems }}</div>
              <div class="stat-label">累计题目</div>
              <div class="stat-trend">本周+127</div>
            </div>
          </el-col>
        </el-row>

        <!-- 学习数据分析 -->
        <el-card class="chart-card">
          <el-row :gutter="20">
            <el-col :span="14">
              <div class="chart-section">
                <h3 class="section-title">📊 学习趋势分析</h3>
                <div class="chart-tabs">
                  <el-radio-group v-model="chartType" size="small">
                    <el-radio-button label="week">本周</el-radio-button>
                    <el-radio-button label="month">本月</el-radio-button>
                    <el-radio-button label="year">本年</el-radio-button>
                  </el-radio-group>
                </div>
                <div ref="learningChart" style="height: 300px"></div>
              </div>
            </el-col>
            <el-col :span="10">
              <div class="goals-section">
                <h3 class="section-title">🎯 学习目标</h3>
                <div class="goals-container">
                  <div v-for="goal in studyGoals" :key="goal.id" class="goal-item">
                    <div class="goal-header">
                      <span class="goal-name">{{ goal.name }}</span>
                      <span class="goal-progress">{{ goal.current }}/{{ goal.target }}</span>
                    </div>
                    <el-progress
                      :percentage="(goal.current / goal.target) * 100"
                      :color="goal.color"
                      :stroke-width="8"
                    />
                    <div class="goal-reward">
                      完成奖励: <i class="el-icon-coin"></i>{{ goal.reward }} EXP
                    </div>
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <!-- 成就系统 -->
        <el-card class="achievements-card">
          <div slot="header" class="card-header">
            <span class="header-title">🏅 成就徽章 ({{ unlockedAchievements }}/{{ totalAchievementsCount }})</span>
            <el-select v-model="achievementFilter" size="small" style="width: 120px">
              <el-option label="全部" value="all"></el-option>
              <el-option label="已解锁" value="unlocked"></el-option>
              <el-option label="未解锁" value="locked"></el-option>
            </el-select>
          </div>

          <div class="achievement-categories">
            <el-tabs v-model="activeAchievementTab" type="card">
              <el-tab-pane label="学习成就" name="study">
                <div class="achievements-grid">
                  <div
                    v-for="achievement in filteredStudyAchievements"
                    :key="achievement.id"
                    class="achievement-item"
                    :class="{
                      'unlocked': achievement.unlocked,
                      'rare': achievement.rarity === 'rare',
                      'epic': achievement.rarity === 'epic',
                      'legendary': achievement.rarity === 'legendary'
                    }"
                    @click="showAchievementDetails(achievement)"
                  >
                    <div class="achievement-icon">
                      <i :class="achievement.icon"></i>
                      <div v-if="achievement.unlocked" class="unlock-glow"></div>
                    </div>
                    <div class="achievement-info">
                      <div class="achievement-name">{{ achievement.name }}</div>
                      <div class="achievement-desc">{{ achievement.description }}</div>
                      <div v-if="achievement.progress !== undefined" class="achievement-progress">
                        <el-progress
                          :percentage="(achievement.progress / achievement.target) * 100"
                          :stroke-width="4"
                          :show-text="false"
                        />
                        <span class="progress-text">{{ achievement.progress }}/{{ achievement.target }}</span>
                      </div>
                      <div class="achievement-reward">
                        <i class="el-icon-coin"></i>{{ achievement.reward }} EXP
                      </div>
                    </div>
                  </div>
                </div>
              </el-tab-pane>

              <el-tab-pane label="挑战成就" name="challenge">
                <div class="achievements-grid">
                  <div
                    v-for="achievement in filteredChallengeAchievements"
                    :key="achievement.id"
                    class="achievement-item"
                    :class="{
                      'unlocked': achievement.unlocked,
                      'rare': achievement.rarity === 'rare',
                      'epic': achievement.rarity === 'epic'
                    }"
                  >
                    <div class="achievement-icon">
                      <i :class="achievement.icon"></i>
                    </div>
                    <div class="achievement-info">
                      <div class="achievement-name">{{ achievement.name }}</div>
                      <div class="achievement-desc">{{ achievement.description }}</div>
                      <div class="achievement-reward">
                        <i class="el-icon-coin"></i>{{ achievement.reward }} EXP
                      </div>
                    </div>
                  </div>
                </div>
              </el-tab-pane>

              <el-tab-pane label="特殊成就" name="special">
                <div class="achievements-grid">
                  <div
                    v-for="achievement in filteredSpecialAchievements"
                    :key="achievement.id"
                    class="achievement-item"
                    :class="{
                      'unlocked': achievement.unlocked,
                      'legendary': achievement.rarity === 'legendary'
                    }"
                  >
                    <div class="achievement-icon">
                      <i :class="achievement.icon"></i>
                    </div>
                    <div class="achievement-info">
                      <div class="achievement-name">{{ achievement.name }}</div>
                      <div class="achievement-desc">{{ achievement.description }}</div>
                      <div class="achievement-reward">
                        <i class="el-icon-coin"></i>{{ achievement.reward }} EXP
                      </div>
                    </div>
                  </div>
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 成就详情弹窗 -->
    <el-dialog
      :title="achievementDetail.name"
      :visible.sync="showAchievementDialog"
      width="500px"
      class="achievement-dialog"
    >
      <div class="achievement-detail-content">
        <div class="detail-icon">
          <i :class="achievementDetail.icon"></i>
        </div>
        <div class="detail-info">
          <p class="detail-desc">{{ achievementDetail.description }}</p>
          <div class="detail-stats">
            <div class="stat-row">
              <span>稀有度:</span>
              <span :class="'rarity-' + achievementDetail.rarity">{{ getRarityText(achievementDetail.rarity) }}</span>
            </div>
            <div class="stat-row">
              <span>奖励:</span>
              <span><i class="el-icon-coin"></i>{{ achievementDetail.reward }} EXP</span>
            </div>
            <div v-if="achievementDetail.unlockDate" class="stat-row">
              <span>解锁时间:</span>
              <span>{{ achievementDetail.unlockDate }}</span>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'ProfilePage',
  data() {
    return {
      // 用户基本信息
      userName: '智慧学习者',
      userTitle: '数学探索者',
      userLevel: 15,
      userExp: 2340,
      nextLevelExp: 2500,
      avatarUrl: require('@/assets/images/avatar.jpg'),

      // 学习统计数据
      todayStudyTime: '2.5小时',
      studyStreak: 12,
      accuracyRate: 87,
      totalProblems: 1248,

      // 图表类型
      chartType: 'week',

      // 成就筛选
      achievementFilter: 'all',
      activeAchievementTab: 'study',
      showAchievementDialog: false,
      achievementDetail: {},

      // 知识点排名数据
      knowledgeRanking: [
        {
          subject: '函数求导法则',
          mastery: 0.87,
          percentile: 85,
          improvement: '+12%'
        },
        {
          subject: '二重积分计算',
          mastery: 0.65,
          percentile: 72,
          improvement: '+8%'
        },
        {
          subject: '极限运算',
          mastery: 0.92,
          percentile: 94,
          improvement: '+3%'
        },
        {
          subject: '微分方程',
          mastery: 0.43,
          percentile: 38,
          improvement: '+25%'
        }
      ],

      // 学习动态
      activities: [
        {
          content: '获得"零失误"勋章 - 线性代数单元测试',
          timestamp: '1小时前',
          type: 'success',
          icon: 'el-icon-medal',
          color: '#67C23A',
          reward: 50
        },
        {
          content: '完成每日学习目标',
          timestamp: '2小时前',
          type: 'primary',
          icon: 'el-icon-circle-check',
          color: '#409EFF',
          reward: 20
        },
        {
          content: '解锁新成就："根除者" - 函数求导掌握度提升',
          timestamp: '昨天',
          type: 'warning',
          icon: 'el-icon-trophy',
          color: '#E6A23C',
          reward: 100
        },
        {
          content: '连续学习12天！',
          timestamp: '昨天',
          type: 'success',
          icon: 'el-icon-s-flag',
          color: '#67C23A',
          reward: 30
        }
      ],

      // 学习目标
      studyGoals: [
        {
          id: 1,
          name: '每日学习时长',
          current: 150,
          target: 180,
          color: '#67C23A',
          reward: 25,
          unit: '分钟'
        },
        {
          id: 2,
          name: '本周练习题目',
          current: 68,
          target: 100,
          color: '#409EFF',
          reward: 50,
          unit: '题'
        },
        {
          id: 3,
          name: '知识点掌握',
          current: 23,
          target: 30,
          color: '#E6A23C',
          reward: 75,
          unit: '个'
        }
      ],

      // 学习成就
      studyAchievements: [
        {
          id: 1,
          name: '零失误',
          description: '在一次测试中，某个学科的所有题目零错误',
          icon: 'el-icon-medal-1',
          unlocked: true,
          rarity: 'rare',
          reward: 50,
          unlockDate: '2025-01-08'
        },
        {
          id: 2,
          name: '根除者',
          description: '将某个知识点的掌握度从低于0.3提升到0.9以上',
          icon: 'el-icon-trophy',
          unlocked: true,
          rarity: 'epic',
          reward: 100,
          unlockDate: '2025-01-07'
        },
        {
          id: 3,
          name: '学习狂人',
          description: '单日学习时长超过8小时',
          icon: 'el-icon-time',
          unlocked: false,
          rarity: 'rare',
          reward: 75,
          progress: 6.5,
          target: 8
        },
        {
          id: 4,
          name: '完美主义者',
          description: '连续10次测试都获得95分以上',
          icon: 'el-icon-star-on',
          unlocked: false,
          rarity: 'epic',
          reward: 150,
          progress: 7,
          target: 10
        },
        {
          id: 5,
          name: '知识收集者',
          description: '掌握100个不同的知识点',
          icon: 'el-icon-collection',
          unlocked: false,
          rarity: 'common',
          reward: 80,
          progress: 67,
          target: 100
        }
      ],

      // 挑战成就
      challengeAchievements: [
        {
          id: 6,
          name: '速度之王',
          description: '在限时模式下，5分钟内完成20道题目',
          icon: 'el-icon-lightning',
          unlocked: false,
          rarity: 'epic',
          reward: 120
        },
        {
          id: 7,
          name: '逆转大师',
          description: '在落后20分的情况下反超获胜',
          icon: 'el-icon-refresh',
          unlocked: true,
          rarity: 'rare',
          reward: 90,
          unlockDate: '2025-01-05'
        },
        {
          id: 8,
          name: '不屈不挠',
          description: '连续答错5题后，接下来连对10题',
          icon: 'el-icon-s-opportunity',
          unlocked: false,
          rarity: 'rare',
          reward: 85
        }
      ],

      // 特殊成就
      specialAchievements: [
        {
          id: 9,
          name: '天才学者',
          description: '智商测试达到140以上',
          icon: 'el-icon-magic-stick',
          unlocked: false,
          rarity: 'legendary',
          reward: 500
        },
        {
          id: 10,
          name: '传奇导师',
          description: '帮助10名同学提升成绩',
          icon: 'el-icon-s-custom',
          unlocked: false,
          rarity: 'legendary',
          reward: 300
        }
      ]
    }
  },

  computed: {
    expPercentage() {
      return (this.userExp / this.nextLevelExp) * 100
    },

    totalAchievements() {
      return [...this.studyAchievements, ...this.challengeAchievements, ...this.specialAchievements]
        .filter(a => a.unlocked).length
    },

    totalAchievementsCount() {
      return this.studyAchievements.length + this.challengeAchievements.length + this.specialAchievements.length
    },

    unlockedAchievements() {
      return this.totalAchievements
    },

    filteredStudyAchievements() {
      return this.filterAchievements(this.studyAchievements)
    },

    filteredChallengeAchievements() {
      return this.filterAchievements(this.challengeAchievements)
    },

    filteredSpecialAchievements() {
      return this.filterAchievements(this.specialAchievements)
    }
  },

  mounted() {
    this.$nextTick(() => {
      this.initChart()
    })
  },

  methods: {
    initChart() {
      const chart = echarts.init(this.$refs.learningChart)

      const option = {
        tooltip: {
          trigger: 'axis',
          backgroundColor: 'rgba(0,0,0,0.8)',
          textStyle: { color: '#fff' }
        },
        legend: {
          data: ['学习时长', '正确率', '完成题目'],
          textStyle: { color: '#666' }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
          axisLine: { lineStyle: { color: '#ddd' } }
        },
        yAxis: [
          {
            type: 'value',
            name: '时长(分钟)',
            axisLine: { lineStyle: { color: '#ddd' } }
          },
          {
            type: 'value',
            name: '正确率(%)',
            axisLine: { lineStyle: { color: '#ddd' } }
          }
        ],
        series: [
          {
            name: '学习时长',
            type: 'bar',
            data: [120, 95, 180, 165, 140, 220, 180],
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: '#83bff6' },
                { offset: 1, color: '#188df0' }
              ])
            }
          },
          {
            name: '正确率',
            type: 'line',
            yAxisIndex: 1,
            data: [85, 82, 89, 92, 87, 94, 91],
            lineStyle: { color: '#67C23A', width: 3 },
            itemStyle: { color: '#67C23A' }
          },
          {
            name: '完成题目',
            type: 'line',
            data: [45, 38, 62, 58, 52, 75, 68],
            lineStyle: { color: '#E6A23C', width: 3 },
            itemStyle: { color: '#E6A23C' }
          }
        ]
      }

      chart.setOption(option)
    },

    filterAchievements(achievements) {
      if (this.achievementFilter === 'all') return achievements
      if (this.achievementFilter === 'unlocked') return achievements.filter(a => a.unlocked)
      if (this.achievementFilter === 'locked') return achievements.filter(a => !a.unlocked)
      return achievements
    },

    getRankIcon(percentile) {
      if (percentile >= 90) return 'gold'
      if (percentile >= 70) return 'silver'
      if (percentile >= 50) return 'bronze'
      return ''
    },

    getRankColor(percentile) {
      if (percentile >= 90) return '#FFD700'
      if (percentile >= 70) return '#C0C0C0'
      if (percentile >= 50) return '#CD7F32'
      return '#909399'
    },

    getRarityText(rarity) {
      const rarityMap = {
        common: '普通',
        rare: '稀有',
        epic: '史诗',
        legendary: '传说'
      }
      return rarityMap[rarity] || '普通'
    },

    showAchievementDetails(achievement) {
      this.achievementDetail = achievement
      this.showAchievementDialog = true
    },

    refreshRanking() {
      this.$message.success('排名数据已刷新')
      // 这里可以调用API刷新排名数据
    }
  }
}
</script>
<style lang="scss" scoped>
.profile-page {
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;

  .el-card {
    border-radius: 16px;
    border: none;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    margin-bottom: 20px;
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.15);
    }
  }
}

// 用户资料卡片
.user-profile-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;

  .profile-header {
    display: flex;
    align-items: center;
    margin-bottom: 20px;
  }

  .avatar-container {
    position: relative;
    margin-right: 20px;

    .user-avatar {
      border: 4px solid rgba(255, 255, 255, 0.3);
      box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
    }

    .level-badge {
      position: absolute;
      bottom: -5px;
      right: -5px;
      background: linear-gradient(45deg, #FFD700, #FFA500);
      border-radius: 20px;
      padding: 4px 12px;
      font-size: 12px;
      font-weight: bold;
      color: #333;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);

      .level-text {
        font-size: 14px;
        font-weight: bold;
      }
    }
  }

  .user-info {
    flex: 1;

    .user-name {
      font-size: 24px;
      font-weight: bold;
      margin: 0 0 5px 0;
      text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }

    .user-title {
      font-size: 16px;
      opacity: 0.9;
      margin-bottom: 15px;
      color: #E6F7FF;
    }

    .user-stats {
      display: flex;
      gap: 20px;

      .stat-item {
        display: flex;
        align-items: center;
        gap: 5px;
        font-size: 14px;
        opacity: 0.9;

        i {
          color: #FFD700;
        }
      }
    }
  }

  .exp-bar-container {
    .exp-info {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      font-size: 14px;
      opacity: 0.9;
    }

    .exp-bar {
      margin-bottom: 5px;

      ::v-deep .el-progress-bar__outer {
        background-color: rgba(255, 255, 255, 0.2);
      }
    }

    .next-level-info {
      font-size: 12px;
      opacity: 0.8;
      text-align: center;
    }
  }
}

// 知识点天梯卡片
.ranking-card {
  .ranking-list {
    .ranking-item {
      padding: 15px;
      border-radius: 12px;
      background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
      margin-bottom: 15px;
      border-left: 4px solid transparent;
      transition: all 0.3s ease;

      &:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      }

      .rank-subject {
        font-size: 16px;
        font-weight: 600;
        color: #333;
        margin-bottom: 5px;
      }

      .rank-score {
        font-size: 14px;
        color: #666;
        margin-bottom: 5px;
      }

      .rank-percentile {
        font-size: 13px;
        color: #409EFF;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 5px;

        i.gold { color: #FFD700; }
        i.silver { color: #C0C0C0; }
        i.bronze { color: #CD7F32; }
      }
    }
  }
}

// 活动时间线
.timeline-card {
  .activity-timeline {
    padding-left: 10px;

    .activity-content {
      .activity-text {
        font-size: 14px;
        color: #333;
        margin-bottom: 5px;
      }

      .activity-reward {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        background: linear-gradient(45deg, #FFD700, #FFA500);
        color: #333;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
      }
    }
  }
}

// 统计卡片行
.stats-row {
  margin-bottom: 20px;

  .stat-card {
    background: white;
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 4px;
      background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }

    &:hover {
      transform: translateY(-3px);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
    }

    .stat-icon {
      font-size: 28px;
      margin-bottom: 10px;
    }

    .stat-value {
      font-size: 28px;
      font-weight: bold;
      color: #333;
      margin-bottom: 5px;
    }

    .stat-label {
      font-size: 14px;
      color: #666;
      margin-bottom: 5px;
    }

    .stat-trend {
      font-size: 12px;
      color: #67C23A;
      font-weight: 500;
    }

    &.study-time::before { background: linear-gradient(90deg, #409EFF 0%, #36CFC9 100%); }
    &.streak::before { background: linear-gradient(90deg, #FF6B6B 0%, #FF8E8E 100%); }
    &.accuracy::before { background: linear-gradient(90deg, #67C23A 0%, #85CE61 100%); }
    &.problems::before { background: linear-gradient(90deg, #E6A23C 0%, #EEBE77 100%); }
  }
}

// 图表卡片
.chart-card {
  .chart-section {
    .section-title {
      font-size: 18px;
      font-weight: 600;
      color: #333;
      margin-bottom: 15px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .chart-tabs {
      margin-bottom: 20px;
    }
  }

  .goals-section {
    .section-title {
      font-size: 18px;
      font-weight: 600;
      color: #333;
      margin-bottom: 15px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .goals-container {
      .goal-item {
        background: #f8f9ff;
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 15px;
        border-left: 4px solid #409EFF;

        .goal-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 10px;

          .goal-name {
            font-size: 14px;
            font-weight: 600;
            color: #333;
          }

          .goal-progress {
            font-size: 12px;
            color: #666;
          }
        }

        .goal-reward {
          font-size: 12px;
          color: #E6A23C;
          margin-top: 8px;
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
  }
}

// 成就系统
.achievements-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .header-title {
      font-size: 18px;
      font-weight: 600;
      color: #333;
    }
  }

  .achievement-categories {
    .achievements-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 15px;
      margin-top: 20px;
    }

    .achievement-item {
      background: #f8f9ff;
      border-radius: 12px;
      padding: 15px;
      display: flex;
      align-items: center;
      gap: 15px;
      transition: all 0.3s ease;
      cursor: pointer;
      position: relative;
      border: 2px solid transparent;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
      }

      // 稀有度样式
      &.rare {
        background: linear-gradient(135deg, #E6F7FF 0%, #BAE7FF 100%);
        border-color: #40A9FF;
      }

      &.epic {
        background: linear-gradient(135deg, #F6FFED 0%, #D9F7BE 100%);
        border-color: #73D13D;
      }

      &.legendary {
        background: linear-gradient(135deg, #FFF7E6 0%, #FFE7BA 100%);
        border-color: #FFAD15;

        &::before {
          content: '✨';
          position: absolute;
          top: 5px;
          right: 5px;
          font-size: 16px;
        }
      }

      &.unlocked {
        .achievement-icon {
          color: #FFD700;
        }

        .unlock-glow {
          position: absolute;
          inset: -2px;
          border-radius: 50%;
          background: linear-gradient(45deg, #FFD700, #FFA500);
          opacity: 0.3;
          animation: glow 2s ease-in-out infinite alternate;
        }
      }

      &:not(.unlocked) {
        opacity: 0.6;

        .achievement-icon {
          color: #999;
        }
      }

      .achievement-icon {
        font-size: 36px;
        position: relative;

        i {
          display: block;
        }
      }

      .achievement-info {
        flex: 1;

        .achievement-name {
          font-size: 16px;
          font-weight: 600;
          color: #333;
          margin-bottom: 5px;
        }

        .achievement-desc {
          font-size: 13px;
          color: #666;
          line-height: 1.4;
          margin-bottom: 8px;
        }

        .achievement-progress {
          margin-bottom: 8px;

          .progress-text {
            font-size: 12px;
            color: #666;
            margin-left: 10px;
          }
        }

        .achievement-reward {
          font-size: 12px;
          color: #E6A23C;
          font-weight: 600;
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
  }
}

// 成就详情弹窗
.achievement-dialog {
  .achievement-detail-content {
    text-align: center;

    .detail-icon {
      font-size: 64px;
      color: #FFD700;
      margin-bottom: 20px;
    }

    .detail-info {
      .detail-desc {
        font-size: 16px;
        color: #666;
        line-height: 1.6;
        margin-bottom: 20px;
      }

      .detail-stats {
        .stat-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 8px 0;
          border-bottom: 1px solid #f0f0f0;

          &:last-child {
            border-bottom: none;
          }

          .rarity-common { color: #909399; }
          .rarity-rare { color: #409EFF; }
          .rarity-epic { color: #67C23A; }
          .rarity-legendary { color: #E6A23C; }
        }
      }
    }
  }
}

// 卡片头部样式
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;

  .header-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
  }
}

// 动画效果
@keyframes glow {
  from {
    box-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
  }
  to {
    box-shadow: 0 0 20px rgba(255, 215, 0, 0.8);
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

// 响应式设计
@media (max-width: 1200px) {
  .achievements-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)) !important;
  }
}

@media (max-width: 768px) {
  .profile-page {
    padding: 10px;

    .stats-row {
      .el-col {
        margin-bottom: 10px;
      }
    }

    .profile-header {
      flex-direction: column;
      text-align: center;

      .avatar-container {
        margin-right: 0;
        margin-bottom: 15px;
      }
    }

    .achievements-grid {
      grid-template-columns: 1fr !important;
    }

    .chart-card {
      .el-row {
        flex-direction: column;

        .el-col {
          width: 100% !important;
          margin-bottom: 20px;
        }
      }
    }
  }
}

// Element UI 组件样式覆盖
::v-deep {
  .el-card__header {
    border-bottom: 1px solid #f0f0f0;
    padding: 18px 20px;
    background: #fafafa;
  }

  .el-tabs__header {
    margin-bottom: 20px;
  }

  .el-tabs__item {
    font-weight: 500;
  }

  .el-progress-bar__outer {
    border-radius: 10px;
  }

  .el-progress-bar__inner {
    border-radius: 10px;
  }

  .el-timeline-item__timestamp {
    color: #909399;
    font-size: 12px;
  }

  .el-avatar {
    border: 3px solid rgba(255, 255, 255, 0.3);
  }

  .el-dialog {
    border-radius: 16px;
    overflow: hidden;
  }

  .el-dialog__header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;

    .el-dialog__title {
      color: white;
      font-weight: 600;
    }

    .el-dialog__close {
      color: white;
      font-size: 20px;

      &:hover {
        color: #FFD700;
      }
    }
  }
}

// 新增特效样式
.sparkle-effect {
  position: relative;

  &::before, &::after {
    content: '✨';
    position: absolute;
    animation: sparkle 2s ease-in-out infinite;
  }

  &::before {
    top: -10px;
    left: -10px;
    animation-delay: 0s;
  }

  &::after {
    bottom: -10px;
    right: -10px;
    animation-delay: 1s;
  }
}

@keyframes sparkle {
  0%, 100% {
    opacity: 0;
    transform: scale(0.5);
  }
  50% {
    opacity: 1;
    transform: scale(1);
  }
}

// 等级进度条特效
.level-progress-glow {
  position: relative;

  &::before {
    content: '';
    position: absolute;
    top: -2px;
    left: -2px;
    right: -2px;
    bottom: -2px;
    background: linear-gradient(45deg, #FFD700, #FFA500, #FF6B6B, #67C23A);
    border-radius: inherit;
    z-index: -1;
    opacity: 0.7;
    animation: rainbow 3s linear infinite;
  }
}

@keyframes rainbow {
  0% { filter: hue-rotate(0deg); }
  100% { filter: hue-rotate(360deg); }
}
</style>
