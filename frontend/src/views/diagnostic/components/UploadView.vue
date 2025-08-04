<template>
  <el-row :gutter="30">
    <el-col :span="12">
      <el-card class="box-card" shadow="hover">
        <div slot="header" class="clearfix">
          <span>第一步：上传试卷或开始诊断</span>
        </div>
        <div class="upload-panel-content">
          <el-form :inline="true" size="small" :model="formData">
            <el-form-item label="学科/年级">
              <el-select v-model="formData.subject" placeholder="请选择" @change="handleSubjectChange">
                <el-option
                  v-for="subject in subjects"
                  :key="subject.value"
                  :label="subject.label"
                  :value="subject.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="诊断类型">
              <el-select v-model="formData.diagnosticType" placeholder="请选择诊断类型">
                <el-option label="知识掌握度诊断" value="knowledge_mastery" />
                <el-option label="学习能力诊断" value="learning_ability" />
                <el-option label="认知状态诊断" value="cognitive_state" />
                <el-option label="学习风格诊断" value="learning_style" />
              </el-select>
            </el-form-item>
          </el-form>

          <!-- 上传试卷模式 -->
          <div v-if="diagnosticMode === 'upload'" class="mode-content">
            <el-upload
              ref="upload"
              class="upload-component"
              drag
              :action="uploadUrl"
              :headers="uploadHeaders"
              :data="uploadData"
              :on-success="handleUploadSuccess"
              :on-error="handleUploadError"
              :before-upload="beforeUpload"
              :file-list="fileList"
              accept=".jpg,.jpeg,.png,.pdf,.doc,.docx"
            >
              <i class="el-icon-upload" />
              <div class="el-upload__text">将试卷拖到此处，或<em>点击上传</em></div>
              <div slot="tip" class="el-upload__tip">
                支持jpg、png、pdf、word格式，请确保照片清晰、光线充足
              </div>
            </el-upload>
          </div>

          <!-- 在线诊断模式 -->
          <div v-else class="mode-content">
            <div class="online-diagnostic">
              <i class="el-icon-edit-outline" style="font-size: 60px; color: #409EFF;" />
              <p>系统将根据您选择的学科和诊断类型，智能生成个性化测试题目</p>
              <p class="tip-text">预计用时：1-2分钟</p>
            </div>
          </div>

          <!-- 模式切换按钮 -->
          <div class="mode-switch">
            <el-radio-group v-model="diagnosticMode" size="small">
              <el-radio-button label="upload">上传试卷诊断</el-radio-button>
              <el-radio-button label="online">在线智能诊断</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </el-card>
    </el-col>

    <el-col :span="12">
      <el-card class="box-card" shadow="hover">
        <div slot="header" class="clearfix">
          <span>第二步：获取诊断报告</span>
        </div>
        <div class="report-panel-content">
          <div class="status-box">
            <!-- 不同状态的显示 -->
            <div v-if="currentStatus === 'waiting'" class="status-waiting">
              <i class="el-icon-document" style="font-size: 80px; color: #E4E7ED;" />
              <p>{{ diagnosticMode === 'upload' ? '上传试卷后开始分析' : '点击开始诊断' }}</p>
            </div>

            <div v-else-if="currentStatus === 'analyzing'" class="status-analyzing">
              <el-progress
                type="circle"
                :percentage="analysisProgress"
                :width="100"
                color="#409EFF"
              />
              <p style="margin-top: 20px;">{{ analysisMessage }}</p>
              <div class="ai-process">
                <div class="process-item" :class="{ active: currentStep >= 1 }">
                  <i class="el-icon-view" /> 内容识别
                </div>
                <div class="process-item" :class="{ active: currentStep >= 2 }">
                  <i class="el-icon-cpu" /> AI深度推理
                </div>
                <div class="process-item" :class="{ active: currentStep >= 3 }">
                  <i class="el-icon-data-analysis" /> 多智能体协同分析
                </div>
                <div class="process-item" :class="{ active: currentStep >= 4 }">
                  <i class="el-icon-s-data" /> 生成个性化报告
                </div>
              </div>
            </div>

            <div v-else-if="currentStatus === 'completed'" class="status-completed">
              <i class="el-icon-circle-check" style="font-size: 80px; color: #67C23A;" />
              <p>诊断分析完成！</p>
              <p class="accuracy-info">认知诊断准确率: {{ diagnosticAccuracy }}%</p>
            </div>

            <div v-else-if="currentStatus === 'error'" class="status-error">
              <i class="el-icon-circle-close" style="font-size: 80px; color: #F56C6C;" />
              <p>分析过程中出现错误</p>
              <p class="error-message">{{ errorMessage }}</p>
            </div>
          </div>

          <div class="button-group">
            <el-button
              v-if="currentStatus === 'waiting'"
              type="primary"
              :disabled="!canStartDiagnostic"
              @click="startDiagnostic"
            >
              {{ diagnosticMode === 'upload' ? '开始分析试卷' : '开始智能诊断' }}
            </el-button>

            <el-button
              v-else-if="currentStatus === 'completed'"
              type="success"
              @click="viewReport"
            >
              查看可视化报告
            </el-button>

            <el-button
              v-else-if="currentStatus === 'error'"
              type="primary"
              @click="retryDiagnostic"
            >
              重新尝试
            </el-button>

            <el-button
              v-if="currentStatus === 'analyzing'"
              type="info"
              plain
              @click="cancelDiagnostic"
            >
              取消分析
            </el-button>
          </div>
        </div>
      </el-card>
    </el-col>
  </el-row>
</template>

<script>

export default {
  data() {
    return {
      formData: {
        subject: '',
        diagnosticType: 'knowledge_mastery'
      },
      subjects: [
        { label: '数学 - 微积分', value: 'math_calculus' },
        { label: '数学 - 线性代数', value: 'math_linear' },
        { label: '计算机 - 数据结构', value: 'cs_data_structure' },
        { label: '计算机 - 算法', value: 'cs_algorithm' },
        { label: '物理 - 力学', value: 'physics_mechanics' },
        { label: '化学 - 有机化学', value: 'chemistry_organic' }
      ],
      diagnosticMode: 'online', // 'upload' 或 'online'
      currentStatus: 'waiting', // 'waiting', 'analyzing', 'completed', 'error'
      analysisProgress: 0,
      analysisMessage: '正在初始化...',
      currentStep: 0,
      diagnosticAccuracy: 0,
      errorMessage: '',
      fileList: [],
      uploadUrl: process.env.VUE_APP_BASE_API + '/diagnostic/upload',
      uploadHeaders: {
        'Authorization': 'Bearer ' + this.$store.getters.token
      },
      uploadData: {},
      diagnosticSession: null, // 诊断会话ID
      analysisTimer: null
    }
  },
  computed: {
    canStartDiagnostic() {
      if (this.diagnosticMode === 'upload') {
        return this.formData.subject && this.fileList.length > 0
      } else {
        return this.formData.subject && this.formData.diagnosticType
      }
    }
  },

  beforeDestroy() {
    this.clearTimer()
  },
  methods: {
    handleSubjectChange() {
      // 重置状态
      this.currentStatus = 'waiting'
      this.fileList = []
    },
    beforeUpload(file) {
      const isValidType = ['image/jpeg', 'image/png', 'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'].includes(file.type)
      const isLt10M = file.size / 1024 / 1024 < 10

      if (!isValidType) {
        this.$message.error('只能上传jpg、png、pdf、word格式的文件!')
        return false
      }
      if (!isLt10M) {
        this.$message.error('上传文件大小不能超过 10MB!')
        return false
      }

      // 添加额外的上传数据
      this.uploadData = {
        subject: this.formData.subject,
        diagnosticType: this.formData.diagnosticType
      }

      return true
    },

    handleUploadSuccess(response, file) {
      this.fileList.push(file)
      this.$message.success('文件上传成功！')

      // 如果是上传模式，自动开始分析
      if (this.diagnosticMode === 'upload') {
        this.diagnosticSession = response.data.sessionId
      }
    },

    handleUploadError(error) {
      this.$message.error('文件上传失败，请重试！')
      console.error('Upload error:', error)
    },

    async startDiagnostic() {
      try {
        this.currentStatus = 'analyzing'
        this.analysisProgress = 0
        this.currentStep = 0

        let apiCall
        if (this.diagnosticMode === 'upload') {
          // 上传模式：分析已上传的文件
          apiCall = diagnosticApi.analyzeUploadedFile({
            sessionId: this.diagnosticSession,
            subject: this.formData.subject,
            diagnosticType: this.formData.diagnosticType
          })
        } else {
          // 在线模式：开始智能诊断
          apiCall = diagnosticApi.startOnlineDiagnostic({
            subject: this.formData.subject,
            diagnosticType: this.formData.diagnosticType
          })
        }

        const response = await apiCall
        this.diagnosticSession = response.data.sessionId

        // 开始轮询分析进度
        this.startProgressPolling()
      } catch (error) {
        this.currentStatus = 'error'
        this.errorMessage = error.message || '启动诊断失败'
        this.$message.error('启动诊断失败，请重试')
      }
    },

    startProgressPolling() {
      this.analysisTimer = setInterval(async() => {
        try {
          const response = await diagnosticApi.getAnalysisProgress(this.diagnosticSession)
          const { progress, step, message, status, accuracy } = response.data

          this.analysisProgress = progress
          this.currentStep = step
          this.analysisMessage = message

          if (status === 'completed') {
            this.currentStatus = 'completed'
            this.diagnosticAccuracy = accuracy || 0
            this.clearTimer()
            this.$message.success('诊断分析完成！')
          } else if (status === 'error') {
            this.currentStatus = 'error'
            this.errorMessage = message
            this.clearTimer()
          }
        } catch (error) {
          this.currentStatus = 'error'
          this.errorMessage = '获取分析进度失败'
          this.clearTimer()
        }
      }, 2000) // 每2秒轮询一次
    },

    clearTimer() {
      if (this.analysisTimer) {
        clearInterval(this.analysisTimer)
        this.analysisTimer = null
      }
    },

    cancelDiagnostic() {
      this.clearTimer()
      // 调用取消API
      if (this.diagnosticSession) {
        diagnosticApi.cancelDiagnostic(this.diagnosticSession)
      }
      this.currentStatus = 'waiting'
      this.analysisProgress = 0
    },

    retryDiagnostic() {
      this.currentStatus = 'waiting'
      this.errorMessage = ''
      // 可以选择重新开始
    },

    viewReport() {
      // 发射事件到父组件，传递诊断会话ID
      this.$emit('show-report', {
        sessionId: this.diagnosticSession,
        subject: this.formData.subject,
        diagnosticType: this.formData.diagnosticType,
        accuracy: this.diagnosticAccuracy
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.box-card {
  height: 100%;
  border-radius: 8px;
}

.upload-panel-content, .report-panel-content {
  display: flex;
  flex-direction: column;
  min-height: 60vh;
}

.mode-content {
  flex-grow: 1;
  margin: 20px 0;
}

.online-diagnostic {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  text-align: center;
  color: #606266;

  .tip-text {
    color: #909399;
    font-size: 14px;
    margin-top: 10px;
  }
}

.mode-switch {
  margin-bottom: 20px;
  text-align: center;
}

.status-box {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  color: #909399;
}

.accuracy-info {
  color: #67C23A;
  font-weight: bold;
  margin-top: 10px;
}

.error-message {
  color: #F56C6C;
  font-size: 14px;
  margin-top: 10px;
}

.ai-process {
  margin-top: 30px;
  display: flex;
  flex-direction: column;
  gap: 10px;

  .process-item {
    display: flex;
    align-items: center;
    padding: 8px 16px;
    border-radius: 4px;
    background-color: #f5f7fa;
    color: #909399;
    transition: all 0.3s;

    &.active {
      background-color: #e6f7ff;
      color: #409EFF;
      font-weight: 500;
    }

    i {
      margin-right: 8px;
    }
  }
}

.button-group {
  margin-top: auto;
  padding-top: 20px;
}

.button-group .el-button {
  width: 100%;
  margin-bottom: 10px;
}
</style>
