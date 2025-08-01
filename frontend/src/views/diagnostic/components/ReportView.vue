<template>
  <div class="report-container">
    <el-page-header content="可视化诊断报告" class="page-header" @back="goBack" />

    <el-row :gutter="30" class="top-section">
      <el-col :span="10">
        <el-card class="box-card chart-card">
          <div slot="header" class="clearfix">
            <span>知识点掌握情况</span>
          </div>
          <div ref="chart" style="width: 100%; height: 320px;" />
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card class="box-card summary-card">
          <div slot="header" class="clearfix">
            <span>诊断报告总结</span>
          </div>
          <div class="summary-text">
            <p>根据您上传的试卷分析，系统发现您在“函数”与“指针”相关的知识点上较为薄弱，但在“数组”方面的掌握情况良好。</p>
            <p>建议您优先针对下方罗列的薄弱知识点进行巩固练习，以快速弥补知识短板，提升综合能力。</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div class="bottom-section">
      <h2 class="section-title">针对性练习建议</h2>
      <el-row :gutter="30">
        <el-col :span="8">
          <el-card class="knowledge-card blue">
            <div class="card-title">
              <i class="el-icon-star-on icon" />
              优势知识点
            </div>
            <div class="card-subtitle">栈</div>
            <div class="card-content">
              <p><strong>学习建议:</strong></p>
              <ol>
                <li>可适当进行拔高练习。</li>
                <li>尝试将栈应用于解决实际问题。</li>
              </ol>
            </div>
            <el-button class="card-button" type="primary" plain>去练习</el-button>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="knowledge-card green">
            <div class="card-title">
              <i class="el-icon-warning-outline icon" />
              待提升知识点
            </div>
            <div class="card-subtitle">树、链表</div>
            <div class="card-content">
              <p><strong>学习建议:</strong></p>
              <ol>
                <li>建议重新观看基础教学视频。</li>
                <li>完成推荐的基础练习题。</li>
              </ol>
            </div>
            <el-button class="card-button" type="success" plain>去练习</el-button>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="knowledge-card pink">
            <div class="card-title">
              <i class="el-icon-error icon" />
              较薄弱知识点
            </div>
            <div class="card-subtitle">数组、指针</div>
            <div class="card-content">
              <p><strong>学习建议:</strong></p>
              <ol>
                <li>必须重新学习概念定义。</li>
                <li>完成所有推荐的基础练习。</li>
              </ol>
            </div>
            <el-button class="card-button" type="danger" plain>去练习</el-button>
          </el-card>
        </el-col>
      </el-row>
    </div>

  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  mounted() {
    this.initChart()
  },
  methods: {
    // 1. 返回方法
    goBack() {
      console.log('报告页(子组件)正在发出 back-to-upload 信号！')
      // 通知父组件将isShowReport变回false，从而返回上传页面
      this.$emit('back-to-upload')
    },
    initChart() {
      const chart = echarts.init(this.$refs.chart)
      const option = {
        tooltip: { trigger: 'item' },
        legend: { top: '5%', left: 'center', itemWidth: 15, itemHeight: 15 },
        series: [
          {
            name: '知识点掌握情况',
            type: 'pie',
            radius: ['50%', '80%'], // 调整内外半径，让环形更美观
            avoidLabelOverlap: false,
            itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
            label: { show: false, position: 'center' },
            emphasis: { label: { show: true, fontSize: 24, fontWeight: 'bold' }},
            labelLine: { show: false },
            color: ['#c23531', '#2f4554', '#61a0a8', '#d48265', '#91c7ae'], // 自定义颜色
            data: [
              { value: 25, name: '指针' },
              { value: 30, name: '数组' },
              { value: 10, name: '函数' },
              { value: 15, name: '链表' },
              { value: 20, name: '树' }
            ]
          }
        ]
      }
      chart.setOption(option)
    }
  }
}
</script>

<style lang="scss" scoped>
.report-container {
  animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.page-header {
  margin-bottom: 25px;
}

.box-card {
  border-radius: 12px;
  height: 100%;
}

.top-section {
  margin-bottom: 40px;
}

.summary-card {
  background-color: #fffef6;
  border: 1px solid #f2e5c2;
}

.summary-text {
  font-size: 16px;
  line-height: 1.9;
  color: #6a4f00;
  min-height: 250px; // 确保与图表卡片高度协调
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.section-title {
  font-size: 22px;
  font-weight: 500;
  margin-bottom: 20px;
  color: #303133;
}

.knowledge-card {
  border-radius: 12px;
  position: relative;
  padding-bottom: 60px; // 为按钮留出空间
  min-height: 250px; // 统一卡片高度

  &.blue { background-color: #f0faff; border-color: #b3e5fc; }
  &.green { background-color: #f6ffed; border-color: #d9f7be; }
  &.pink { background-color: #fff0f6; border-color: #ffc2d6; }
}

.card-title {
  font-size: 16px;
  font-weight: 500;
  color: #595959;
  display: flex;
  align-items: center;

  .icon {
    margin-right: 8px;
    font-size: 18px;
  }
}
.card-subtitle {
  font-size: 28px;
  font-weight: bold;
  margin: 15px 0;
}
.card-content {
  font-size: 15px;
  line-height: 1.7;
  color: #606266;
  ol { padding-left: 20px; }
}
.card-button {
  position: absolute;
  bottom: 20px;
  right: 20px;
}
</style>
