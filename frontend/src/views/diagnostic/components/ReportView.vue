<template>
  <div class="report-container">
    <el-page-header content="可视化诊断报告" class="page-header" @back="$emit('back-to-upload')">
      <template slot="content">
        <span>可视化诊断报告</span>
        <el-tag type="success" style="margin-left: 12px;">
          准确率: {{ reportData.accuracy || 0 }}%
        </el-tag>
      </template>
    </el-page-header>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 报告内容 -->
    <div v-else>
      <!-- 顶部概览区域 -->
      <el-row :gutter="30" class="top-section">
        <el-col :span="10">
          <el-card class="box-card chart-card">
            <div slot="header" class="clearfix">
              <span>知识点掌握情况</span>
              <el-dropdown style="float: right;" @command="handleChartCommand">
                <el-button type="text" size="small">
                  <i class="el-icon-more" />
                </el-button>
                <el-dropdown-menu slot="dropdown">
                  <el-dropdown-item command="refresh">刷新图表</el-dropdown-item>
                  <el-dropdown-item command="export">导出图片</el-dropdown-item>
                </el-dropdown-menu>
              </el-dropdown>
            </div>
            <div ref="chart" style="width: 100%; height: 320px;" />
          </el-card>
        </el-col>

        <el-col :span="14">
          <el-card class="box-card summary-card">
            <div slot="header" class="clearfix">
              <span>AI智能分析总结</span>
              <el-tag size="mini" type="info">基于{{ reportData.aiModel }}生成</el-tag>
            </div>
            <div class="summary-content">
              <div class="summary-text">
                <p v-for="(paragraph, index) in reportData.summary" :key="index">
                  {{ paragraph }}
                </p>
              </div>

              <!-- 关键指标 -->
              <div class="key-metrics">
                <div class="metric-item">
                  <div class="metric-value">{{ reportData.overallScore || 0 }}</div>
                  <div class="metric-label">综合得分</div>
                </div>
                <div class="metric-item">
                  <div class="metric-value">{{ reportData.masteredCount || 0 }}</div>
                  <div class="metric-label">掌握知识点</div>
                </div>
                <div class="metric-item">
                  <div class="metric-value">{{ reportData.weakCount || 0 }}</div>
                  <div class="metric-label">薄弱知识点</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 学习路径推荐 -->
      <el-row :gutter="30" class="middle-section">
        <el-col :span="24">
          <el-card class="box-card">
            <div slot="header" class="clearfix">
              <span>个性化学习路径</span>
              <el-tag size="mini" type="success">匹配度: {{ reportData.pathMatchRate || 0 }}%</el-tag>
            </div>
            <div class="learning-path">
              <div class="path-timeline">
                <div
                  v-for="(step, index) in reportData.learningPath"
                  :key="index"
                  class="path-step"
                  :class="{ 'completed': step.status === 'completed', 'current': step.status === 'current' }"
                >
                  <div class="step-number">{{ index + 1 }}</div>
                  <div class="step-content">
                    <h4>{{ step.title }}</h4>
                    <p>{{ step.description }}</p>
                    <div class="step-meta">
                      <el-tag size="mini" :type="getStepType(step.difficulty)">
                        {{ step.difficulty }}
                      </el-tag>
                      <span class="duration">预计{{ step.duration }}</span>
                    </div>
                  </div>
                  <div class="step-actions">
                    <el-button size="mini" type="primary" plain @click="startLearning(step)">
                      开始学习
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 针对性练习建议 -->
      <div class="bottom-section">
        <h2 class="section-title">针对性练习建议</h2>
        <el-row :gutter="30">
          <el-col
            v-for="(category, index) in reportData.practiceCategories"
            :key="index"
            :span="8"
          >
            <el-card :class="['knowledge-card', category.type]">
              <div class="card-title">
                <i :class="category.icon" class="icon" />
                {{ category.title }}
              </div>
              <div class="card-subtitle">{{ category.knowledgePoints.join('、') }}</div>
              <div class="card-content">
                <p><strong>学习建议:</strong></p>
                <ol>
                  <li v-for="(suggestion, idx) in category.suggestions" :key="idx">
                    {{ suggestion }}
                  </li>
                </ol>

                <!-- 推荐资源 -->
                <div class="recommended-resources">
                  <h5>推荐资源:</h5>
                  <div class="resource-tags">
                    <el-tag
                      v-for="resource in category.resources"
                      :key="resource.id"
                      size="mini"
                      type="info"
                      style="cursor: pointer; margin: 2px;"
                      @click="openResource(resource)"
                    >
                      {{ resource.name }}
                    </el-tag>
                  </div>
                </div>
              </div>
              <el-button
                class="card-button"
                :type="category.buttonType"
                plain
                @click="startPractice(category)"
              >
                去练习
              </el-button>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 多智能体分析结果 -->
      <el-row :gutter="30" class="agent-section">
        <el-col :span="24">
          <el-card class="box-card">
            <div slot="header" class="clearfix">
              <span>多智能体协同分析</span>
              <el-button type="text" size="small" @click="showAgentDetails">
                查看详细过程 <i class="el-icon-arrow-right" />
              </el-button>
            </div>
            <div class="agent-analysis">
              <el-row :gutter="20">
                <el-col
                  v-for="agent in reportData.agentAnalysis"
                  :key="agent.id"
                  :span="6"
                >
                  <div class="agent-card">
                    <div class="agent-avatar">
                      <i :class="agent.icon" />
                    </div>
                    <h4>{{ agent.name }}</h4>
                    <p>{{ agent.conclusion }}</p>
                    <div class="confidence">
                      置信度: {{ agent.confidence }}%
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 操作按钮区域 -->
      <div class="action-section">
        <el-button type="primary" @click="generateLearningPlan">
          生成学习计划
        </el-button>
        <el-button type="success" @click="exportReport">
          导出报告
        </el-button>
        <el-button type="info" plain @click="saveFeedback">
          提交反馈
        </el-button>
        <el-button plain @click="retakeDiagnostic">
          重新诊断
        </el-button>
      </div>
    </div>

    <!-- 反馈对话框 -->
    <el-dialog
      title="诊断反馈"
      :visible.sync="feedbackVisible"
      width="500px"
    >
      <el-form :model="feedbackForm" label-width="100px">
        <el-form-item label="满意度">
          <el-rate v-model="feedbackForm.rating" show-text />
        </el-form-item>
        <el-form-item label="意见建议">
          <el-input
            v-model="feedbackForm.comment"
            type="textarea"
            :rows="4"
            placeholder="请输入您的意见建议"
          />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button @click="feedbackVisible = false">取 消</el-button>
        <el-button type="primary" @click="submitFeedback">确 定</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  props: {
    // 将 diagnosisResult 改名为 reportData，更清晰
    reportData: {
      type: Object,
      default: () => null
    }
  },
  data() {
    return {
      chart: null,
      feedbackVisible: false,
      feedbackForm: {
        rating: 5,
        comment: ''
      }
    }
  },
  watch: {
    // 监听父组件传来的数据变化，当数据加载完成后再初始化图表
    reportData(newData) {
      if (newData && Object.keys(newData).length > 0) {
        this.$nextTick(() => {
          this.initChart()
        })
      }
    }
  },
  beforeDestroy() {
    if (this.chart) {
      this.chart.dispose()
    }
  },
  methods: {
    async loadReportData() {
      if (!this.sessionId) {
        this.$message.error('会话ID不存在')
        return
      }

      this.loading = true
      try {
        const response = await diagnosticApi.getDiagnosticReport(this.sessionId)
        // 合并传入的数据和API返回的数据
        Object.assign(this.reportData, response.data)

        // 初始化图表
        this.$nextTick(() => {
          this.initChart()
        })
      } catch (error) {
        this.$message.error('加载报告数据失败')
        console.error('Load report error:', error)
      } finally {
        this.loading = false
      }
    },

    initChart() {
      if (!this.$refs.chart) return

      this.chart = echarts.init(this.$refs.chart)

      const option = {
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
          top: '5%',
          left: 'center',
          itemWidth: 15,
          itemHeight: 15
        },
        series: [
          {
            name: '知识点掌握情况',
            type: 'pie',
            radius: ['50%', '80%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 8,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: { show: false, position: 'center' },
            emphasis: {
              label: {
                show: true,
                fontSize: 20,
                fontWeight: 'bold'
              }
            },
            labelLine: { show: false },
            color: ['#5cb87a', '#f56c6c', '#e6a23c', '#409eff', '#909399'],
            data: this.formatChartData()
          }
        ]
      }

      this.chart.setOption(option)

      // 监听窗口大小变化
      window.addEventListener('resize', () => {
        this.chart && this.chart.resize()
      })
    },

    formatChartData() {
      if (!this.reportData.knowledgePoints) {
        return [
          { value: 25, name: '掌握良好' },
          { value: 30, name: '基本掌握' },
          { value: 20, name: '待提升' },
          { value: 15, name: '薄弱' },
          { value: 10, name: '未掌握' }
        ]
      }

      return this.reportData.knowledgePoints.map(point => ({
        value: point.score,
        name: point.name
      }))
    },

    getStepType(difficulty) {
      const typeMap = {
        '简单': 'success',
        '中等': 'warning',
        '困难': 'danger'
      }
      return typeMap[difficulty] || 'info'
    },

    handleChartCommand(command) {
      switch (command) {
        case 'refresh':
          this.initChart()
          break
        case 'export':
          this.exportChartImage()
          break
      }
    },

    exportChartImage() {
      if (this.chart) {
        const url = this.chart.getDataURL({
          type: 'png',
          pixelRatio: 2,
          backgroundColor: '#fff'
        })

        const link = document.createElement('a')
        link.download = '知识点掌握情况.png'
        link.href = url
        link.click()
      }
    },

    startLearning(step) {
      this.$message.success(`开始学习: ${step.title}`)
      // 这里可以跳转到具体的学习页面
      this.$router.push({
        name: 'CourseStudy',
        params: {
          stepId: step.id,
          sessionId: this.sessionId
        }
      })
    },

    startPractice(category) {
      this.$message.success(`开始练习: ${category.title}`)
      // 跳转到练习页面
      this.$router.push({
        name: 'Practice',
        params: {
          category: category.type,
          knowledgePoints: category.knowledgePoints,
          sessionId: this.sessionId
        }
      })
    },

    openResource(resource) {
      if (resource.url) {
        window.open(resource.url, '_blank')
      } else {
        this.$message.info('资源链接暂未配置')
      }
    },

    showAgentDetails() {
      this.$router.push({
        name: 'MultiAgentAnalysis',
        params: { sessionId: this.sessionId }
      })
    },

    async generateLearningPlan() {
      try {
        this.$message.info('正在生成个性化学习计划...')
        const response = await diagnosticApi.getLearningPath(this.sessionId)

        this.$router.push({
          name: 'LearningPath',
          params: {
            sessionId: this.sessionId,
            planData: response.data
          }
        })
      } catch (error) {
        this.$message.error('生成学习计划失败')
      }
    },

    async exportReport() {
      try {
        this.$message.info('正在导出报告...')
        const response = await diagnosticApi.exportReport(this.sessionId, 'pdf')

        // 创建下载链接
        const blob = new Blob([response], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `诊断报告_${new Date().getTime()}.pdf`
        link.click()
        window.URL.revokeObjectURL(url)

        this.$message.success('报告导出成功')
      } catch (error) {
        this.$message.error('导出报告失败')
      }
    },

    saveFeedback() {
      this.feedbackVisible = true
    },

    async submitFeedback() {
      try {
        await diagnosticApi.saveFeedback(this.sessionId, this.feedbackForm)
        this.$message.success('反馈提交成功，感谢您的建议！')
        this.feedbackVisible = false
      } catch (error) {
        this.$message.error('提交反馈失败')
      }
    },

    retakeDiagnostic() {
      this.$confirm('重新诊断将清空当前结果，是否继续？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.$emit('back-to-upload')
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.report-container {
  animation: fadeIn 0.5s ease-in-out;
  min-height: 100vh;
  padding-bottom: 40px;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.loading-container {
  padding: 40px;
}

.page-header {
  margin-bottom: 25px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.box-card {
  border-radius: 12px;
  height: 100%;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.3s;

  &:hover {
    box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.15);
  }
}

.top-section, .middle-section {
  margin-bottom: 30px;
}

.summary-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;

  .summary-content {
    display: flex;
    flex-direction: column;
    height: 100%;
  }

  .summary-text {
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 20px;
    flex-grow: 1;
  }

  .key-metrics {
    display: flex;
    justify-content: space-around;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.2);

    .metric-item {
      text-align: center;

      .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #fff;
      }

      .metric-label {
        font-size: 12px;
        color: rgba(255, 255, 255, 0.8);
        margin-top: 5px;
      }
    }
  }
}

.learning-path {
  .path-timeline {
    display: flex;
    flex-direction: column;
    gap: 20px;

    .path-step {
      display: flex;
      align-items: flex-start;
      padding: 20px;
      border: 2px solid #e4e7ed;
      border-radius: 12px;
      transition: all 0.3s;
      position: relative;

      &.current {
        border-color: #409eff;
        background-color: #ecf5ff;
      }

      &.completed {
        border-color: #67c23a;
        background-color: #f0f9ff;
      }

      .step-number {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background-color: #e4e7ed;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        margin-right: 20px;
        flex-shrink: 0;
      }

      .step-content {
        flex-grow: 1;

        h4 {
          margin: 0 0 8px 0;
          color: #303133;
        }

        p {
          margin: 0 0 12px 0;
          color: #606266;
          line-height: 1.6;
        }

        .step-meta {
          display: flex;
          align-items: center;
          gap: 12px;

          .duration {
            color: #909399;
            font-size: 14px;
          }
        }
      }

      .step-actions {
        flex-shrink: 0;
      }

      &.current .step-number {
        background-color: #409eff;
        color: white;
      }

      &.completed .step-number {
        background-color: #67c23a;
        color: white;
      }
    }
  }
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
  padding-bottom: 60px;
  min-height: 280px;
  transition: transform 0.3s;

  &:hover {
    transform: translateY(-5px);
  }

  &.blue {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
  }
  &.green {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
  }
  &.pink {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
  }
}

.card-title {
  font-size: 16px;
  font-weight: 500;
  display: flex;
  align-items: center;
  margin-bottom: 10px;

  .icon {
    margin-right: 8px;
    font-size: 18px;
  }
}

.card-subtitle {
  font-size: 24px;
  font-weight: bold;
  margin: 15px 0;
}

.card-content {
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 20px;

  ol {
    padding-left: 20px;
    margin-bottom: 15px;
  }

  .recommended-resources {
    h5 {
      margin: 10px 0 8px 0;
      font-size: 14px;
    }

    .resource-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
  }
}

.card-button {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background-color: rgba(255, 255, 255, 0.2) !important;
  border-color: rgba(255, 255, 255, 0.5) !important;
  color: white !important;

  &:hover {
    background-color: rgba(255, 255, 255, 0.3) !important;
  }
}

.agent-section {
  margin: 30px 0;

  .agent-analysis {
    .agent-card {
      text-align: center;
      padding: 20px;
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      transition: all 0.3s;

      &:hover {
        border-color: #409eff;
        box-shadow: 0 2px 12px 0 rgba(64, 158, 255, 0.1);
      }

      .agent-avatar {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background-color: #409eff;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 15px;

        i {
          font-size: 24px;
          color: white;
        }
      }

      h4 {
        margin: 0 0 10px 0;
        color: #303133;
      }

      p {
        color: #606266;
        font-size: 14px;
        line-height: 1.5;
        margin-bottom: 10px;
      }

      .confidence {
        color: #67c23a;
        font-weight: bold;
        font-size: 14px;
      }
    }
  }
}

.action-section {
  margin-top: 40px;
  text-align: center;
  padding: 30px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);

  .el-button {
    margin: 0 10px;
  }
}

.dialog-footer {
  text-align: right;
}
</style>
