<template>
  <div class="app-container">
    <report-view
      v-if="isShowReport"
      :diagnosis-result="diagnosisResult"
      :loading="loading"
      @back-to-upload="handleGoBack"
    />
    <upload-view
      v-else
      :loading="loading"
      @show-report="handleShowReport"
    />
  </div>
</template>

<script>
import UploadView from './components/UploadView.vue'
import ReportView from './components/ReportView.vue'
// 1. 导入API函数，确保文件名是 'diagnosis.js'
import { diagnosisRequest, mockResponse } from '@/api/diagnosis.js'

export default {
  name: 'Diagnostic',
  components: {
    UploadView,
    ReportView
  },
  data() {
    return {
      // 2. 将 isShowReport 改为 reportData，直接用数据驱动视图
      reportData: null // 默认为null，当它有数据时，就显示报告页
    }
  },
  methods: {
    // 3. 改造这个方法，让它调用API并把结果存起来
    async handleShowReport(diagnosisData) {
      this.reportData = {} // 立即传入一个空对象，让报告页先显示加载状态
      try {
        // 开发阶段使用模拟数据
        const result = await mockResponse(diagnosisData)

        if (result.success) {
          this.reportData = result.data // 将获取到的真实数据存入reportData
        } else {
          this.$message.error(result.message || '诊断失败，请重试')
          this.reportData = null // 失败了就退回上传页
        }
      } catch (error) {
        this.$message.error('网络错误，请检查连接后重试')
        this.reportData = null // 失败了就退回上传页
      }
    },
    handleGoBack() {
      this.reportData = null // 清空报告数据，从而切换回上传页
    }
  }
}
</script>

<style scoped>
.app-container {
  background-color: #f5f7fa;
}
</style>
