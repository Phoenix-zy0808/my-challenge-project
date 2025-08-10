<template>
  <div class="diagnostic-main-page">
    <!-- 上传诊断页面 -->
    <UploadView
      v-if="currentView === 'upload'"
      @show-report="handleShowReport"
    />

    <!-- 错题分析报告页面 -->
    <ReportView
      v-else-if="currentView === 'report'"
      :report-data="reportData"
      @back-to-upload="handleBackToUpload"
    />
  </div>
</template>

<script>
// 引入同级目录下的页面组件
import UploadView from './components/UploadView.vue'
import ReportView from './components/ReportView.vue'

// 引入API (稍后创建)
// import { diagnosticApi } from '@/api/diagnostic'

export default {
  name: 'DiagnosticIndex',
  components: {
    UploadView,
    ReportView
  },
  data() {
    return {
      currentView: 'upload', // 'upload' | 'report'
      reportData: {},
      loading: false
    }
  },
  methods: {
    async handleShowReport(uploadData) {
      try {
        this.loading = true

        // 这里调用后端API获取错题分析报告
        // const response = await diagnosticApi.getErrorAnalysisReport(uploadData.sessionId)

        // 模拟API返回的数据（实际开发时替换为真实API调用）
        const mockReportData = this.generateMockReportData(uploadData)

        this.reportData = {
          ...uploadData,
          ...mockReportData
        }

        // 切换到报告页面
        this.currentView = 'report'
      } catch (error) {
        this.$message.error('获取分析报告失败，请重试')
        console.error('Get report error:', error)
      } finally {
        this.loading = false
      }
    },

    handleBackToUpload() {
      this.currentView = 'upload'
      this.reportData = {}
    },

    // 生成模拟数据（实际项目中删除此方法）
    generateMockReportData(uploadData) {
      // 模拟有错题的情况
      if (Math.random() > 0.3) {
        return {
          errorCount: 4,
          knowledgePointsCount: 6,
          avgDifficulty: 3.5,
          correctRate: 75,
          errors: [
            {
              questionNumber: 3,
              questionType: '计算题',
              knowledgePoints: ['导数与微分', '函数极值'],
              difficulty: 4,
              errorType: '计算错误',
              analysis: '在求导过程中，复合函数求导法则应用错误，导致最终结果不正确。',
              correctApproach: '应该先对外层函数求导，再乘以内层函数的导数。',
              detailedAnalysis: '该题考查复合函数的求导法则。学生在计算 d/dx[ln(x²+1)] 时，忘记了对内层函数 x²+1 求导，只计算了 1/(x²+1)，正确答案应该是 2x/(x²+1)。',
              solutionSteps: [
                '设 u = x²+1，则原函数为 ln(u)',
                '根据复合函数求导法则：d/dx[ln(u)] = (1/u) × (du/dx)',
                '计算 du/dx = d/dx(x²+1) = 2x',
                '因此 d/dx[ln(x²+1)] = (1/(x²+1)) × 2x = 2x/(x²+1)'
              ],
              similarQuestions: [
                '求 d/dx[ln(3x+2)] 的导数',
                '求 d/dx[ln(sin(x))] 的导数',
                '求 d/dx[ln(x³-2x)] 的导数'
              ],
              questionImage: null
            }
            // 可以添加更多错题数据
          ],
          knowledgePointErrors: [
            { name: '导数与微分', errorCount: 2 },
            { name: '定积分应用', errorCount: 1 },
            { name: '数学归纳法', errorCount: 1 },
            { name: '极限计算', errorCount: 1 }
          ],
          weakKnowledgePoints: [
            { name: '复合函数求导', errorCount: 2, errorRate: 40 },
            { name: '定积分应用', errorCount: 1, errorRate: 20 },
            { name: '数学归纳法', errorCount: 1, errorRate: 20 }
          ],
          masteredKnowledgePoints: [
            '基本积分公式', '函数连续性', '数列极限', '三角函数性质'
          ],
          recommendations: [
            {
              title: '加强复合函数求导练习',
              description: '针对复合函数求导法则掌握不熟练的问题',
              icon: 'el-icon-edit',
              actions: [
                '复习复合函数求导的基本法则',
                '完成20道相关练习题',
                '总结常见的复合函数类型'
              ]
            }
          ]
        }
      } else {
        // 模拟无错题的情况
        return {
          errorCount: 0,
          errors: [],
          analysisTime: uploadData.analysisTime || 15
        }
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.diagnostic-main-page {
  width: 100%;
  min-height: 100vh;
}
</style>
