<template>
  <div class="app-container">
    <report-view v-if="isShowReport" @back-to-upload="handleGoBack" />
    <upload-view v-else @show-report="handleShowReport" />
  </div>
</template>

<script>
import UploadView from './components/UploadView.vue'
import ReportView from './components/ReportView.vue'

export default {
  name: 'Diagnostic',
  components: {
    UploadView,
    ReportView
  },
  data() {
    return {
      isShowReport: false
    }
  },
  methods: {
    handleShowReport() {
      this.isShowReport = true
    },
    // 新增一个返回方法
    handleGoBack() {
      console.log('诊断页(父组件)已收到信号，准备切换回上传界面！')
      this.isShowReport = false
    }
  }
}
</script>
