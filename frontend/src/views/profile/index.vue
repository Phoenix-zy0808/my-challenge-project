<template>
  <div class="app-container profile-page">
    <el-row :gutter="20">

      <el-col :span="8">
        <el-card class="box-card user-card">
          <div slot="header" class="clearfix">
            <span>个人资料</span>
          </div>
          <div class="user-profile">
            <el-avatar :size="100" :src="avatarUrl" />
            <div class="user-info">
              <div class="user-name">智慧学习者 (admin)</div>
              <div class="user-detail">上次登录: 2025-07-31</div>
            </div>
          </div>
        </el-card>

        <el-card class="box-card timeline-card">
          <div slot="header" class="clearfix">
            <span>最近学习动态</span>
          </div>
          <el-timeline>
            <el-timeline-item
              v-for="(activity, index) in activities"
              :key="index"
              :icon="activity.icon"
              :type="activity.type"
              :timestamp="activity.timestamp"
            >
              {{ activity.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-row :gutter="20" class="stats-row">
          <el-col :span="8">
            <div class="stat-box">
              <div class="value">49分钟</div>
              <div class="label">累积学习</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-box">
              <div class="value">4天</div>
              <div class="label">累积学习</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-box">
              <div class="value">3天</div>
              <div class="label">连续学习</div>
            </div>
          </el-col>
        </el-row>

        <el-card class="box-card">
          <el-row :gutter="20">
            <el-col :span="14">
              <h3 class="card-title">学习曲线</h3>
              <div ref="chart" style="height: 250px" />
            </el-col>
            <el-col :span="10">
              <h3 class="card-title">阶段目标</h3>
              <div class="goals-container">
                <div v-for="goal in goals" :key="goal.name" class="goal-item">
                  <span>{{ goal.name }}</span>
                  <el-progress :percentage="goal.percentage" :color="goal.color" />
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <el-card class="box-card">
          <h3 class="card-title">成就徽章</h3>
          <div class="badge-container">
            <div v-for="badge in badges" :key="badge.name" class="badge-item" :class="{ unlocked: badge.unlocked }">
              <div class="badge-icon">
                <i :class="badge.icon" />
              </div>
              <div class="badge-name">{{ badge.name }}</div>
            </div>
          </div>
        </el-card>
      </el-col>

    </el-row>
  </div>
</template>

<script>
import avatarImage from '@/assets/images/avatar.jpg'
import * as echarts from 'echarts'
require('echarts/theme/macarons') // optional theme

export default {
  name: 'Profile',
  data() {
    return {
      // --- 以下为模拟数据，将来应从后端API获取 ---
      avatar: avatarImage,
      activities: [
        { content: '完成了“线性代数”第一单元测试', timestamp: '2小时前', type: 'primary', icon: 'el-icon-circle-check' },
        { content: '学习了“函数与极限”', timestamp: '昨天', icon: 'el-icon-reading' },
        { content: '上传了一份历史错题卷', timestamp: '3天前', icon: 'el-icon-upload' }
      ],
      goals: [
        { name: '第一阶段', percentage: 100, color: '#67c23a' },
        { name: '第二阶段', percentage: 40, color: '#409eff' },
        { name: '第三阶段', percentage: 0, color: '#e6a23c' }
      ],
      badges: [
        { name: '初学者', icon: 'el-icon-medal-1', unlocked: true },
        { name: '连续学习7天', icon: 'el-icon-s-flag', unlocked: true },
        { name: '学霸', icon: 'el-icon-s-opportunity', unlocked: true },
        { name: '错题终结者', icon: 'el-icon-s-claim', unlocked: false },
        { name: '夜猫子', icon: 'el-icon-moon', unlocked: false }
      ]
    }
  },
  mounted() {
    this.$nextTick(() => {
      this.initChart()
    })
  },
  methods: {
    initChart() {
      const chart = echarts.init(this.$refs.chart, 'macarons')
      chart.setOption({
        xAxis: { type: 'category', data: ['一月', '二月', '三月', '四月', '五月', '六月'] },
        yAxis: { type: 'value' },
        tooltip: { trigger: 'axis' },
        grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
        series: [
          { name: '掌握知识点数', type: 'line', smooth: true, data: [12, 32, 28, 45, 65, 70] },
          { name: '平均得分', type: 'line', smooth: true, data: [40, 45, 52, 65, 70, 82] }
        ]
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.profile-page {
  padding: 20px;
}
.box-card {
  margin-bottom: 20px;
  border-radius: 12px;
}
.clearfix:before, .clearfix:after { display: table; content: ""; }
.clearfix:after { clear: both }

.user-card .user-profile {
  display: flex;
  align-items: center;
}
.user-card .user-info {
  margin-left: 20px;
}
.user-card .user-name {
  font-size: 20px;
  font-weight: bold;
}
.user-card .user-detail {
  font-size: 14px;
  color: #909399;
  margin-top: 8px;
}

.timeline-card .el-timeline {
  padding-left: 10px;
}

.stats-row {
  margin-bottom: 20px;
}
.stat-box {
  background-color: #f5f7fa;
  border-radius: 12px;
  padding: 25px;
  text-align: center;
  .value { font-size: 32px; font-weight: bold; }
  .label { font-size: 14px; color: #606266; margin-top: 5px; }
}

.card-title {
  margin: 0 0 20px 0;
  font-size: 18px;
  font-weight: 500;
}

.goals-container {
  .goal-item {
    display: flex;
    align-items: center;
    margin-bottom: 15px;
    span {
      width: 80px;
      font-size: 14px;
    }
    .el-progress {
      flex-grow: 1;
    }
  }
}

.badge-container {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}
.badge-item {
  text-align: center;
  color: #c0c4cc; // 默认灰色
  .badge-icon {
    font-size: 48px;
    margin-bottom: 10px;
  }
  .badge-name {
    font-size: 14px;
  }
  &.unlocked {
    color: #f7ba2a; // 解锁后变为金色
  }
}
</style>
