<template>
  <div class="error-report-container">
    <!-- 页面头部 -->
    <div class="report-header">
      <el-page-header class="page-header-component" @back="goBack">
        <template slot="content">
          <div class="header-content">
            <div class="title-section">
              <h1>错题分析报告</h1>
              <div class="meta-info">
                <el-tag type="success" size="medium">
                  识别准确率: {{ reportData.accuracy }}%
                </el-tag>
                <el-tag type="info" size="medium">
                  {{ reportData.subject }}
                </el-tag>
                <el-tag :type="reportData.paperType === 'corrected' ? 'warning' : 'primary'" size="medium">
                  {{ reportData.paperType === 'corrected' ? '已批改' : '未批改' }}
                </el-tag>
              </div>
            </div>
            <div class="action-section">
              <el-button type="primary" icon="el-icon-download" @click="exportReport">
                导出报告
              </el-button>
            </div>
          </div>
        </template>
      </el-page-header>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="loading-content">
        <el-skeleton :rows="6" animated />
        <div class="loading-text">正在生成详细分析报告...</div>
      </div>
    </div>

    <!-- 无错题状态 -->
    <div v-else-if="!hasErrors" class="no-errors-container">
      <div class="no-errors-content">
        <div class="success-icon">
          <i class="el-icon-circle-check" />
        </div>
        <h2>恭喜！没有发现错题</h2>
        <p class="desc">经过AI深度分析，该试卷图片中未发现任何被标记的错题。</p>
        <div class="analysis-details">
          <div class="detail-item">
            <i class="el-icon-view" />
            <span>图像识别完整度: 100%</span>
          </div>
          <div class="detail-item">
            <i class="el-icon-cpu" />
            <span>AI分析准确率: {{ reportData.accuracy }}%</span>
          </div>
          <div class="detail-item">
            <i class="el-icon-time" />
            <span>分析耗时: {{ reportData.analysisTime }}秒</span>
          </div>
        </div>
        <div class="suggestions">
          <h3>学习建议</h3>
          <ul>
            <li>继续保持良好的学习状态</li>
            <li>可以尝试更有挑战性的题目</li>
            <li>定期复习巩固已掌握的知识点</li>
          </ul>
        </div>
        <el-button type="primary" class="upload-btn" @click="uploadAnother">
          分析其他试卷
        </el-button>
      </div>
    </div>

    <!-- 错题分析内容 -->
    <div v-else class="report-content">
      <!-- 概览统计 -->
      <el-row :gutter="20" class="overview-section">
        <el-col :span="6">
          <div class="stats-card error-count">
            <div class="stats-icon">
              <i class="el-icon-warning" />
            </div>
            <div class="stats-content">
              <div class="stats-number">{{ reportData.errorCount || 0 }}</div>
              <div class="stats-label">错题总数</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stats-card knowledge-points">
            <div class="stats-icon">
              <i class="el-icon-collection" />
            </div>
            <div class="stats-content">
              <div class="stats-number">{{ reportData.knowledgePointsCount || 0 }}</div>
              <div class="stats-label">涉及知识点</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stats-card difficulty">
            <div class="stats-icon">
              <i class="el-icon-star-off" />
            </div>
            <div class="stats-content">
              <div class="stats-number">{{ reportData.avgDifficulty || 0 }}</div>
              <div class="stats-label">平均难度</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stats-card accuracy">
            <div class="stats-icon">
              <i class="el-icon-success" />
            </div>
            <div class="stats-content">
              <div class="stats-number">{{ reportData.correctRate || 0 }}%</div>
              <div class="stats-label">正确率</div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 错题详细分析 -->
      <div class="errors-section">
        <div class="section-header">
          <h2>错题详细分析</h2>
          <div class="header-actions">
            <el-radio-group v-model="viewMode" size="small">
              <el-radio-button label="list">列表视图</el-radio-button>
              <el-radio-button label="card">卡片视图</el-radio-button>
            </el-radio-group>
          </div>
        </div>

        <!-- 列表视图 -->
        <div v-if="viewMode === 'list'" class="list-view">
          <el-table :data="reportData.errors" style="width: 100%" class="errors-table">
            <el-table-column prop="questionNumber" label="题号" width="80" align="center">
              <template slot-scope="scope">
                <el-tag type="danger" size="small">{{ scope.row.questionNumber }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="questionType" label="题型" width="100">
              <template slot-scope="scope">
                <el-tag :type="getQuestionTypeTag(scope.row.questionType)" size="small">
                  {{ scope.row.questionType }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="knowledgePoints" label="知识点" width="150">
              <template slot-scope="scope">
                <el-tooltip effect="dark" placement="top">
                  <div slot="content">
                    <div v-for="point in scope.row.knowledgePoints" :key="point">{{ point }}</div>
                  </div>
                  <el-tag v-for="(point, index) in scope.row.knowledgePoints.slice(0, 2)" :key="index" size="mini">
                    {{ point }}
                  </el-tag>
                  <span v-if="scope.row.knowledgePoints.length > 2">+{{ scope.row.knowledgePoints.length - 2 }}</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="difficulty" label="难度" width="100" align="center">
              <template slot-scope="scope">
                <el-rate :value="scope.row.difficulty" disabled show-score text-color="#ff9900" />
              </template>
            </el-table-column>
            <el-table-column prop="errorType" label="错误类型" width="120">
              <template slot-scope="scope">
                <el-tag :type="getErrorTypeTag(scope.row.errorType)" size="small">
                  {{ scope.row.errorType }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" align="center">
              <template slot-scope="scope">
                <el-button type="text" size="small" @click="viewErrorDetail(scope.row)">
                  查看详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 卡片视图 -->
        <div v-else class="card-view">
          <el-row :gutter="20">
            <el-col v-for="(error, index) in reportData.errors" :key="index" :span="12">
              <div class="error-card">
                <div class="error-header">
                  <div class="question-info">
                    <span class="question-number">第{{ error.questionNumber }}题</span>
                    <el-tag :type="getQuestionTypeTag(error.questionType)" size="small">
                      {{ error.questionType }}
                    </el-tag>
                  </div>
                  <div class="difficulty-rating">
                    <el-rate :value="error.difficulty" disabled />
                  </div>
                </div>

                <div class="error-content">
                  <div class="knowledge-points">
                    <span class="label">知识点：</span>
                    <el-tag v-for="point in error.knowledgePoints" :key="point" size="mini" class="point-tag">
                      {{ point }}
                    </el-tag>
                  </div>

                  <div class="error-analysis">
                    <span class="label">错误分析：</span>
                    <p class="analysis-text">{{ error.analysis }}</p>
                  </div>

                  <div class="correct-approach">
                    <span class="label">正确思路：</span>
                    <p class="approach-text">{{ error.correctApproach }}</p>
                  </div>
                </div>

                <div class="error-footer">
                  <el-tag :type="getErrorTypeTag(error.errorType)" size="small">
                    {{ error.errorType }}
                  </el-tag>
                  <el-button type="text" size="small" @click="viewErrorDetail(error)">
                    详细解析 <i class="el-icon-arrow-right" />
                  </el-button>
                </div>
              </div>
            </el-col>
          </el-row>
        </div>
      </div>

      <!-- 知识点分析 -->
      <div class="knowledge-analysis-section">
        <div class="section-header">
          <h2>知识点掌握分析</h2>
        </div>
        <el-row :gutter="20">
          <el-col :span="16">
            <div class="knowledge-chart">
              <div ref="knowledgeChart" style="height: 400px;" />
            </div>
          </el-col>
          <el-col :span="8">
            <div class="knowledge-summary">
              <h3>薄弱知识点</h3>
              <div class="weak-points">
                <div
                  v-for="point in reportData.weakKnowledgePoints"
                  :key="point.name"
                  class="weak-point-item"
                >
                  <div class="point-info">
                    <span class="point-name">{{ point.name }}</span>
                    <span class="error-count">{{ point.errorCount }}个错误</span>
                  </div>
                  <div class="point-bar">
                    <div class="bar-fill" :style="{ width: point.errorRate + '%' }" />
                  </div>
                </div>
              </div>

              <h3 class="mastered-title">掌握良好</h3>
              <div class="mastered-points">
                <el-tag
                  v-for="point in reportData.masteredKnowledgePoints"
                  :key="point"
                  type="success"
                  size="small"
                  class="mastered-tag"
                >
                  {{ point }}
                </el-tag>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- AI学习建议 -->
      <div class="recommendations-section">
        <div class="section-header">
          <h2>AI个性化学习建议</h2>
          <el-tag type="info" size="mini">基于多智能体协同分析</el-tag>
        </div>
        <el-row :gutter="20">
          <el-col v-for="(recommendation, index) in reportData.recommendations" :key="index" :span="8">
            <div class="recommendation-card">
              <div class="rec-icon">
                <i :class="recommendation.icon" />
              </div>
              <h3>{{ recommendation.title }}</h3>
              <p>{{ recommendation.description }}</p>
              <ul class="rec-actions">
                <li v-for="action in recommendation.actions" :key="action">{{ action }}</li>
              </ul>
              <el-button type="primary" plain size="small" @click="implementRecommendation(recommendation)">
                开始实施
              </el-button>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>

    <!-- 错题详情对话框 -->
    <el-dialog
      title="错题详细解析"
      :visible.sync="detailDialogVisible"
      width="800px"
      class="error-detail-dialog"
    >
      <div v-if="currentError" class="error-detail-content">
        <div class="question-header">
          <h3>第{{ currentError.questionNumber }}题 - {{ currentError.questionType }}</h3>
          <div class="question-meta">
            <el-rate :value="currentError.difficulty" disabled />
            <el-tag :type="getErrorTypeTag(currentError.errorType)">{{ currentError.errorType }}</el-tag>
          </div>
        </div>

        <div v-if="currentError.questionImage" class="question-image">
          <img :src="currentError.questionImage" alt="题目图片">
        </div>

        <div class="analysis-sections">
          <div class="section">
            <h4><i class="el-icon-warning" /> 错误分析</h4>
            <p>{{ currentError.detailedAnalysis }}</p>
          </div>

          <div class="section">
            <h4><i class="el-icon-check" /> 正确解法</h4>
            <div class="solution-steps">
              <div v-for="(step, index) in currentError.solutionSteps" :key="index" class="step">
                <span class="step-number">{{ index + 1 }}</span>
                <span class="step-content">{{ step }}</span>
              </div>
            </div>
          </div>

          <div class="section">
            <h4><i class="el-icon-star-on" /> 关键知识点</h4>
            <div class="knowledge-details">
              <el-tag v-for="point in currentError.knowledgePoints" :key="point" class="knowledge-tag">
                {{ point }}
              </el-tag>
            </div>
          </div>

          <div class="section">
            <h4><i class="el-icon-question" /> 类似题目练习</h4>
            <div class="similar-questions">
              <p>为加强对此知识点的理解，建议练习以下类型题目：</p>
              <ul>
                <li v-for="question in currentError.similarQuestions" :key="question">{{ question }}</li>
              </ul>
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
  name: 'ErrorAnalysisReport',
  props: {
    reportData: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    return {
      loading: false,
      viewMode: 'card', // list or card
      detailDialogVisible: false,
      currentError: null,
      knowledgeChart: null
    }
  },
  computed: {
    hasErrors() {
      return this.reportData.errors && this.reportData.errors.length > 0
    }
  },
  mounted() {
    if (this.hasErrors) {
      this.$nextTick(() => {
        this.initKnowledgeChart()
      })
    }
  },
  beforeDestroy() {
    if (this.knowledgeChart) {
      this.knowledgeChart.dispose()
    }
  },
  methods: {
    goBack() {
      this.$emit('back-to-upload')
    },

    getQuestionTypeTag(type) {
      const typeMap = {
        '选择题': 'primary',
        '填空题': 'success',
        '计算题': 'warning',
        '证明题': 'danger',
        '应用题': 'info'
      }
      return typeMap[type] || 'info'
    },

    getErrorTypeTag(type) {
      const typeMap = {
        '计算错误': 'danger',
        '概念错误': 'warning',
        '方法错误': 'info',
        '粗心错误': 'success'
      }
      return typeMap[type] || 'info'
    },

    viewErrorDetail(error) {
      this.currentError = error
      this.detailDialogVisible = true
    },

    initKnowledgeChart() {
      if (!this.$refs.knowledgeChart) return

      this.knowledgeChart = echarts.init(this.$refs.knowledgeChart)

      const option = {
        title: {
          text: '知识点错误分布',
          left: 'center',
          textStyle: {
            fontSize: 16,
            fontWeight: 'normal'
          }
        },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b}: {c}个错误 ({d}%)'
        },
        legend: {
          bottom: '5%',
          left: 'center'
        },
        series: [
          {
            name: '知识点错误',
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 6,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: false,
              position: 'center'
            },
            emphasis: {
              label: {
                show: true,
                fontSize: 20,
                fontWeight: 'bold'
              }
            },
            labelLine: {
              show: false
            },
            data: this.formatChartData()
          }
        ]
      }

      this.knowledgeChart.setOption(option)

      // 响应式
      window.addEventListener('resize', () => {
        this.knowledgeChart && this.knowledgeChart.resize()
      })
    },

    formatChartData() {
      if (!this.reportData.knowledgePointErrors) {
        return [
          { value: 3, name: '函数与极限' },
          { value: 2, name: '导数与微分' },
          { value: 4, name: '积分' },
          { value: 1, name: '级数' }
        ]
      }

      return this.reportData.knowledgePointErrors.map(point => ({
        value: point.errorCount,
        name: point.name
      }))
    },

    implementRecommendation(recommendation) {
      this.$message.success(`开始实施：${recommendation.title}`)
      // 这里可以跳转到相关的学习资源或练习页面
    },

    uploadAnother() {
      this.$emit('back-to-upload')
    },

    async exportReport() {
      try {
        this.$message.info('正在生成报告...')
        // 调用导出API
        // const response = await diagnosticApi.exportErrorReport(this.reportData.sessionId)
        // 模拟导出
        setTimeout(() => {
          this.$message.success('报告导出成功')
        }, 2000)
      } catch (error) {
        this.$message.error('导出失败，请重试')
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.error-report-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding-bottom: 40px;
}

.report-header {
  background: white;
  padding: 20px 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

  .page-header-component {
    border: none;
  }

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;

    .title-section {
      h1 {
        font-size: 24px;
        color: #2c3e50;
        margin: 0 0 12px 0;
      }

      .meta-info {
        display: flex;
        gap: 12px;
      }
    }
  }
}

.loading-container {
  padding: 40px;
  max-width: 800px;
  margin: 40px auto;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

  .loading-text {
    text-align: center;
    color: #606266;
    margin-top: 20px;
  }
}

.no-errors-container {
  max-width: 600px;
  margin: 40px auto;
  padding: 40px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  text-align: center;

  .success-icon {
    i {
      font-size: 80px;
      color: #67c23a;
    }
  }

  h2 {
    color: #2c3e50;
    margin: 20px 0 12px 0;
  }

  .desc {
    color: #606266;
    font-size: 16px;
    line-height: 1.6;
    margin-bottom: 30px;
  }

  .analysis-details {
    display: flex;
    justify-content: center;
    gap: 30px;
    margin-bottom: 30px;

    .detail-item {
      display: flex;
      align-items: center;
      color: #606266;

      i {
        margin-right: 8px;
        color: #409eff;
      }
    }
  }

  .suggestions {
    text-align: left;
    background: #f8f9fa;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 30px;

    h3 {
      color: #2c3e50;
      margin: 0 0 15px 0;
    }

    ul {
      margin: 0;
      padding-left: 20px;

      li {
        color: #606266;
        margin-bottom: 8px;
        line-height: 1.5;
      }
    }
  }

  .upload-btn {
    background: linear-gradient(135deg, #667eea, #764ba2);
    border: none;
    padding: 12px 30px;
    font-size: 16px;
  }
}

.report-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px;
}

.overview-section {
  margin-bottom: 30px;

  .stats-card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
    display: flex;
    align-items: center;
    transition: transform 0.3s;

    &:hover {
      transform: translateY(-2px);
    }

    .stats-icon {
      width: 60px;
      height: 60px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-right: 20px;

      i {
        font-size: 24px;
        color: white;
      }
    }

    .stats-content {
      .stats-number {
        font-size: 28px;
        font-weight: bold;
        color: #2c3e50;
        line-height: 1;
      }

      .stats-label {
        color: #909399;
        font-size: 14px;
        margin-top: 4px;
      }
    }

    &.error-count .stats-icon {
      background: linear-gradient(135deg, #ff6b6b, #ee5a52);
    }

    &.knowledge-points .stats-icon {
      background: linear-gradient(135deg, #4ecdc4, #44a08d);
    }

    &.difficulty .stats-icon {
      background: linear-gradient(135deg, #feca57, #ff9ff3);
    }

    &.accuracy .stats-icon {
      background: linear-gradient(135deg, #48dbfb, #0abde3);
    }
  }
}

.errors-section, .knowledge-analysis-section, .recommendations-section {
  background: white;
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 2px solid #f5f7fa;

    h2 {
      color: #2c3e50;
      margin: 0;
      font-size: 20px;
      font-weight: 600;
    }
  }
}

.errors-table {
  .el-table th {
    background-color: #fafbfc;
    color: #606266;
    font-weight: 600;
  }
}

.card-view {
  .error-card {
    background: #fafbfc;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    border: 1px solid #e4e7ed;
    transition: all 0.3s;

    &:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      border-color: #409eff;
    }

    .error-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;

      .question-info {
        display: flex;
        align-items: center;
        gap: 12px;

        .question-number {
          font-weight: 600;
          color: #2c3e50;
        }
      }
    }

    .error-content {
      .label {
        font-weight: 600;
        color: #606266;
        margin-right: 8px;
      }

      .knowledge-points {
        margin-bottom: 12px;

        .point-tag {
          margin-right: 6px;
        }
      }

      .error-analysis, .correct-approach {
        margin-bottom: 12px;

        p {
          margin: 4px 0 0 0;
          color: #606266;
          line-height: 1.6;
        }
      }

      .analysis-text {
        color: #f56c6c;
      }

      .approach-text {
        color: #67c23a;
      }
    }

    .error-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 16px;
      border-top: 1px solid #e4e7ed;
    }
  }
}

.knowledge-analysis-section {
  .knowledge-summary {
    h3 {
      color: #2c3e50;
      font-size: 16px;
      margin: 0 0 16px 0;

      &.mastered-title {
        margin-top: 30px;
      }
    }

    .weak-points {
      .weak-point-item {
        margin-bottom: 16px;

        .point-info {
          display: flex;
          justify-content: space-between;
          margin-bottom: 6px;

          .point-name {
            font-weight: 500;
            color: #2c3e50;
          }

          .error-count {
            color: #f56c6c;
            font-size: 12px;
          }
        }

        .point-bar {
          height: 6px;
          background: #f5f7fa;
          border-radius: 3px;
          overflow: hidden;

          .bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #ff6b6b, #ee5a52);
            transition: width 0.3s;
          }
        }
      }
    }

    .mastered-points {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      .mastered-tag {
        margin: 0;
      }
    }
  }
}

.recommendations-section {
  .recommendation-card {
    background: #fafbfc;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    border: 1px solid #e4e7ed;
    transition: all 0.3s;
    height: 100%;

    &:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      border-color: #409eff;
    }

    .rec-icon {
      width: 60px;
      height: 60px;
      border-radius: 50%;
      background: linear-gradient(135deg, #667eea, #764ba2);
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 20px;

      i {
        font-size: 24px;
        color: white;
      }
    }

    h3 {
      color: #2c3e50;
      margin: 0 0 12px 0;
      font-size: 16px;
    }

    p {
      color: #606266;
      line-height: 1.6;
      margin-bottom: 16px;
    }

    .rec-actions {
      text-align: left;
      margin: 16px 0 20px 0;
      padding-left: 20px;

      li {
        color: #606266;
        margin-bottom: 6px;
        font-size: 14px;
      }
    }
  }
}

.error-detail-dialog {
  .error-detail-content {
    .question-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding-bottom: 16px;
      border-bottom: 2px solid #f5f7fa;

      h3 {
        color: #2c3e50;
        margin: 0;
      }

      .question-meta {
        display: flex;
        align-items: center;
        gap: 12px;
      }
    }

    .question-image {
      text-align: center;
      margin-bottom: 24px;

      img {
        max-width: 100%;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      }
    }

    .analysis-sections {
      .section {
        margin-bottom: 24px;

        h4 {
          color: #2c3e50;
          margin: 0 0 12px 0;
          display: flex;
          align-items: center;

          i {
            margin-right: 8px;
            font-size: 16px;
          }
        }

        p {
          color: #606266;
          line-height: 1.6;
          margin: 0;
        }

        .solution-steps {
          .step {
            display: flex;
            margin-bottom: 12px;

            .step-number {
              width: 24px;
              height: 24px;
              border-radius: 50%;
              background: #409eff;
              color: white;
              display: flex;
              align-items: center;
              justify-content: center;
              font-size: 12px;
              margin-right: 12px;
              flex-shrink: 0;
            }

            .step-content {
              color: #606266;
              line-height: 1.6;
            }
          }
        }

        .knowledge-details {
          .knowledge-tag {
            margin-right: 8px;
            margin-bottom: 8px;
          }
        }

        .similar-questions {
          p {
            margin-bottom: 12px;
          }

          ul {
            margin: 0;
            padding-left: 20px;

            li {
              color: #606266;
              margin-bottom: 8px;
            }
          }
        }
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .report-content {
    padding: 20px;
  }

  .overview-section {
    .el-col {
      margin-bottom: 16px;
    }
  }

  .header-content {
    flex-direction: column;
    gap: 16px;

    .title-section, .action-section {
      width: 100%;
      text-align: center;
    }
  }

  .card-view .el-col {
    span: 24;
  }
}
</style>
