<template>
  <div class="upload-container">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="main-title">智能错题诊断</h1>
          <p class="subtitle">基于深度推理大模型的多智能体协同分析</p>
        </div>
        <div class="ai-badge">
          <i class="el-icon-cpu" />
          <span>AI驱动</span>
        </div>
      </div>
    </div>

    <el-row :gutter="30" class="main-content">
      <!-- 左侧上传区域 -->
      <el-col :span="14">
        <el-card class="upload-card" shadow="hover">
          <div slot="header" class="card-header">
            <div class="header-left">
              <i class="el-icon-upload2" />
              <span>上传试卷开始诊断</span>
            </div>
            <el-tag type="info" size="mini">第一步</el-tag>
          </div>

          <div class="upload-content">
            <!-- 表单配置区域 -->
            <div class="config-section">
              <el-form :model="formData" label-width="80px" size="medium">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="学科类别">
                      <el-select
                        v-model="formData.category"
                        placeholder="请选择学科类别"
                        style="width: 100%"
                        @change="handleCategoryChange"
                      >
                        <el-option
                          v-for="category in subjectCategories"
                          :key="category.value"
                          :label="category.label"
                          :value="category.value"
                        >
                          <span style="float: left">{{ category.label }}</span>
                          <span style="float: right; color: #8492a6; font-size: 13px">
                            {{ category.count }}门课程
                          </span>
                        </el-option>
                      </el-select>
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="具体学科">
                      <el-select
                        v-model="formData.subject"
                        placeholder="请选择具体学科"
                        :disabled="!formData.category"
                        style="width: 100%"
                      >
                        <el-option
                          v-for="subject in currentSubjects"
                          :key="subject.value"
                          :label="subject.label"
                          :value="subject.value"
                        />
                      </el-select>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row>
                  <el-col :span="12">
                    <el-form-item label="试卷类型">
                      <el-radio-group v-model="formData.paperType" size="medium">
                        <el-radio-button label="corrected">已批改</el-radio-button>
                        <el-radio-button label="uncorrected">未批改</el-radio-button>
                      </el-radio-group>
                    </el-form-item>
                  </el-col>
                </el-row>
              </el-form>
            </div>

            <!-- 上传区域 -->
            <div class="upload-area">
              <el-upload
                ref="upload"
                class="upload-dragger"
                drag
                :action="uploadUrl"
                :headers="uploadHeaders"
                :data="uploadData"
                :on-success="handleUploadSuccess"
                :on-error="handleUploadError"
                :before-upload="beforeUpload"
                :file-list="fileList"
                :disabled="uploading"
                accept=".jpg,.jpeg,.png,.pdf,.doc,.docx"
                list-type="picture-card"
              >
                <div v-if="!uploading" class="upload-content-area">
                  <i class="el-icon-upload upload-icon" />
                  <div class="upload-text">
                    <p class="main-text">拖拽试卷到此处</p>
                    <p class="sub-text">或 <em>点击上传</em></p>
                  </div>
                </div>
                <div v-else class="uploading-content">
                  <i class="el-icon-loading upload-icon" />
                  <p>正在上传...</p>
                </div>
              </el-upload>

              <div class="upload-tips">
                <div class="tip-item">
                  <i class="el-icon-document" />
                  <span>支持格式：JPG、PNG、PDF、Word</span>
                </div>
                <div class="tip-item">
                  <i class="el-icon-picture-outline" />
                  <span>建议：照片清晰、光线充足、文字完整</span>
                </div>
                <div class="tip-item">
                  <i class="el-icon-warning-outline" />
                  <span>文件大小不超过10MB</span>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧状态区域 -->
      <el-col :span="10">
        <el-card class="status-card" shadow="hover">
          <div slot="header" class="card-header">
            <div class="header-left">
              <i class="el-icon-data-analysis" />
              <span>分析状态</span>
            </div>
            <el-tag type="success" size="mini">第二步</el-tag>
          </div>

          <div class="status-content">
            <!-- 等待状态 -->
            <div v-if="currentStatus === 'waiting'" class="status-waiting">
              <div class="status-icon">
                <i class="el-icon-document-add" />
              </div>
              <h3>准备就绪</h3>
              <p class="status-desc">
                {{ getWaitingMessage() }}
              </p>
              <div class="requirement-check">
                <div class="check-item" :class="{ completed: formData.category }">
                  <i class="el-icon-check" />
                  <span>选择学科类别</span>
                </div>
                <div class="check-item" :class="{ completed: formData.subject }">
                  <i class="el-icon-check" />
                  <span>选择具体学科</span>
                </div>
                <div class="check-item" :class="{ completed: fileList.length > 0 }">
                  <i class="el-icon-check" />
                  <span>上传试卷文件</span>
                </div>
              </div>
            </div>

            <!-- 分析中状态 -->
            <div v-else-if="currentStatus === 'analyzing'" class="status-analyzing">
              <div class="progress-circle">
                <el-progress
                  type="circle"
                  :percentage="analysisProgress"
                  :width="120"
                  :stroke-width="8"
                  color="#667eea"
                />
              </div>
              <h3>{{ analysisMessage }}</h3>

              <div class="ai-process">
                <div
                  v-for="(step, index) in processSteps"
                  :key="index"
                  class="process-step"
                  :class="{
                    active: currentStep > index,
                    current: currentStep === index + 1
                  }"
                >
                  <div class="step-icon">
                    <i :class="step.icon" />
                  </div>
                  <div class="step-text">
                    <span class="step-name">{{ step.name }}</span>
                    <span class="step-desc">{{ step.desc }}</span>
                  </div>
                  <div class="step-status">
                    <i v-if="currentStep > index" class="el-icon-check status-done" />
                    <i v-else-if="currentStep === index + 1" class="el-icon-loading status-processing" />
                  </div>
                </div>
              </div>
            </div>

            <!-- 完成状态 -->
            <div v-else-if="currentStatus === 'completed'" class="status-completed">
              <div class="status-icon success">
                <i class="el-icon-circle-check" />
              </div>
              <h3>分析完成！</h3>
              <p class="status-desc">已成功识别和分析您的试卷内容</p>

              <div class="result-summary">
                <div class="summary-item">
                  <span class="label">识别准确率</span>
                  <span class="value success">{{ diagnosticAccuracy }}%</span>
                </div>
                <div class="summary-item">
                  <span class="label">错题数量</span>
                  <span class="value">{{ errorCount }}题</span>
                </div>
                <div class="summary-item">
                  <span class="label">分析时长</span>
                  <span class="value">{{ analysisTime }}s</span>
                </div>
              </div>
            </div>

            <!-- 错误状态 -->
            <div v-else-if="currentStatus === 'error'" class="status-error">
              <div class="status-icon error">
                <i class="el-icon-circle-close" />
              </div>
              <h3>分析失败</h3>
              <p class="error-message">{{ errorMessage }}</p>
              <div class="error-suggestions">
                <h4>建议解决方案：</h4>
                <ul>
                  <li>检查网络连接是否正常</li>
                  <li>确认上传文件格式正确</li>
                  <li>尝试重新上传更清晰的图片</li>
                </ul>
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="action-buttons">
              <el-button
                v-if="currentStatus === 'waiting'"
                type="primary"
                size="medium"
                :disabled="!canStartDiagnostic"
                :loading="uploading"
                class="primary-btn"
                @click="startDiagnostic"
              >
                <i class="el-icon-cpu" />
                开始智能诊断
              </el-button>

              <el-button
                v-else-if="currentStatus === 'completed'"
                type="success"
                size="medium"
                class="success-btn"
                @click="viewReport"
              >
                <i class="el-icon-view" />
                查看错题报告
              </el-button>

              <div v-else-if="currentStatus === 'analyzing'" class="analyzing-buttons">
                <el-button
                  type="info"
                  size="medium"
                  plain
                  @click="cancelDiagnostic"
                >
                  <i class="el-icon-close" />
                  取消分析
                </el-button>
              </div>

              <el-button
                v-else-if="currentStatus === 'error'"
                type="primary"
                size="medium"
                class="primary-btn"
                @click="retryDiagnostic"
              >
                <i class="el-icon-refresh" />
                重新尝试
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
// 这里需要引入相关的API方法，暂时用注释表示
// import { diagnosticApi } from '@/api/diagnostic'

export default {
  name: 'UploadView',
  data() {
    return {
      formData: {
        category: '',
        subject: '',
        paperType: 'corrected'
      },

      // 学科分类数据
      subjectCategories: [
        { label: '数学类', value: 'math', count: 8 },
        { label: '物理类', value: 'physics', count: 6 },
        { label: '计算机类', value: 'computer', count: 12 },
        { label: '医学类', value: 'medical', count: 15 },
        { label: '化学类', value: 'chemistry', count: 7 },
        { label: '工程类', value: 'engineering', count: 10 }
      ],

      // 具体学科数据
      subjectData: {
        math: [
          { label: '高等数学', value: 'advanced_math' },
          { label: '线性代数', value: 'linear_algebra' },
          { label: '概率论与数理统计', value: 'probability_statistics' },
          { label: '数学分析', value: 'mathematical_analysis' },
          { label: '离散数学', value: 'discrete_math' },
          { label: '复变函数', value: 'complex_function' },
          { label: '微分方程', value: 'differential_equation' },
          { label: '数值分析', value: 'numerical_analysis' }
        ],
        physics: [
          { label: '大学物理', value: 'college_physics' },
          { label: '理论力学', value: 'theoretical_mechanics' },
          { label: '电磁学', value: 'electromagnetism' },
          { label: '量子力学', value: 'quantum_mechanics' },
          { label: '热力学与统计物理', value: 'thermodynamics' },
          { label: '光学', value: 'optics' }
        ],
        computer: [
          { label: '数据结构', value: 'data_structure' },
          { label: '算法设计与分析', value: 'algorithm' },
          { label: '计算机网络', value: 'computer_network' },
          { label: '操作系统', value: 'operating_system' },
          { label: '数据库原理', value: 'database' },
          { label: '编译原理', value: 'compiler' },
          { label: '软件工程', value: 'software_engineering' },
          { label: '人工智能', value: 'artificial_intelligence' },
          { label: '机器学习', value: 'machine_learning' },
          { label: '计算机组成原理', value: 'computer_organization' },
          { label: '计算机图形学', value: 'computer_graphics' },
          { label: '信息安全', value: 'information_security' }
        ],
        medical: [
          { label: '人体解剖学', value: 'anatomy' },
          { label: '生理学', value: 'physiology' },
          { label: '病理学', value: 'pathology' },
          { label: '药理学', value: 'pharmacology' },
          { label: '内科学', value: 'internal_medicine' },
          { label: '外科学', value: 'surgery' },
          { label: '妇产科学', value: 'obstetrics_gynecology' },
          { label: '儿科学', value: 'pediatrics' },
          { label: '影像医学', value: 'medical_imaging' },
          { label: '临床检验', value: 'clinical_laboratory' },
          { label: '预防医学', value: 'preventive_medicine' },
          { label: '中医学', value: 'traditional_chinese_medicine' },
          { label: '口腔医学', value: 'dentistry' },
          { label: '护理学', value: 'nursing' },
          { label: '医学统计学', value: 'medical_statistics' }
        ],
        chemistry: [
          { label: '无机化学', value: 'inorganic_chemistry' },
          { label: '有机化学', value: 'organic_chemistry' },
          { label: '物理化学', value: 'physical_chemistry' },
          { label: '分析化学', value: 'analytical_chemistry' },
          { label: '生物化学', value: 'biochemistry' },
          { label: '材料化学', value: 'materials_chemistry' },
          { label: '环境化学', value: 'environmental_chemistry' }
        ],
        engineering: [
          { label: '电路分析', value: 'circuit_analysis' },
          { label: '信号与系统', value: 'signals_systems' },
          { label: '控制原理', value: 'control_theory' },
          { label: '机械设计', value: 'mechanical_design' },
          { label: '材料力学', value: 'material_mechanics' },
          { label: '流体力学', value: 'fluid_mechanics' },
          { label: '工程热力学', value: 'engineering_thermodynamics' },
          { label: '电子技术', value: 'electronic_technology' },
          { label: '通信原理', value: 'communication_principles' },
          { label: '结构力学', value: 'structural_mechanics' }
        ]
      },

      // 上传相关
      uploading: false,
      fileList: [],
      uploadUrl: process.env.VUE_APP_BASE_API + '/diagnostic/upload',
      uploadHeaders: {
        'Authorization': 'Bearer ' + (this.$store?.getters?.token || '')
      },
      uploadData: {},

      // 分析状态
      currentStatus: 'waiting', // waiting, analyzing, completed, error
      analysisProgress: 0,
      analysisMessage: '正在初始化分析引擎...',
      currentStep: 0,
      diagnosticAccuracy: 0,
      errorCount: 0,
      analysisTime: 0,
      errorMessage: '',
      diagnosticSession: null,
      analysisTimer: null,

      // 处理步骤
      processSteps: [
        {
          name: '图像识别',
          desc: '智能识别试卷内容',
          icon: 'el-icon-view'
        },
        {
          name: '深度推理',
          desc: '大模型深度分析',
          icon: 'el-icon-cpu'
        },
        {
          name: '多智能体协同',
          desc: '协同分析错误模式',
          icon: 'el-icon-coordinate'
        },
        {
          name: '生成报告',
          desc: '生成可视化报告',
          icon: 'el-icon-document'
        }
      ]
    }
  },

  computed: {
    currentSubjects() {
      return this.subjectData[this.formData.category] || []
    },

    canStartDiagnostic() {
      return this.formData.category &&
             this.formData.subject &&
             this.fileList.length > 0 &&
             !this.uploading
    }
  },

  beforeDestroy() {
    this.clearTimer()
  },

  methods: {
    handleCategoryChange() {
      this.formData.subject = ''
    },

    getWaitingMessage() {
      if (!this.formData.category) {
        return '请先选择学科类别'
      } else if (!this.formData.subject) {
        return '请选择具体学科'
      } else if (this.fileList.length === 0) {
        return '请上传试卷文件'
      } else {
        return '一切准备就绪，可以开始分析'
      }
    },

    beforeUpload(file) {
      const isValidType = [
        'image/jpeg',
        'image/png',
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
      ].includes(file.type)

      const isLt10M = file.size / 1024 / 1024 < 10

      if (!isValidType) {
        this.$message.error('只能上传JPG、PNG、PDF、Word格式的文件!')
        return false
      }
      if (!isLt10M) {
        this.$message.error('上传文件大小不能超过10MB!')
        return false
      }

      this.uploading = true
      this.uploadData = {
        category: this.formData.category,
        subject: this.formData.subject,
        paperType: this.formData.paperType
      }

      return true
    },

    handleUploadSuccess(response, file) {
      this.uploading = false
      this.fileList = [file] // 只保留最新上传的文件
      this.$message.success('文件上传成功！')

      if (response?.data?.sessionId) {
        this.diagnosticSession = response.data.sessionId
      }
    },

    handleUploadError(error) {
      this.uploading = false
      this.$message.error('文件上传失败，请重试！')
      console.error('Upload error:', error)
    },

    async startDiagnostic() {
      if (!this.canStartDiagnostic) return

      try {
        this.currentStatus = 'analyzing'
        this.analysisProgress = 0
        this.currentStep = 1
        this.analysisMessage = '正在启动AI分析引擎...'

        // 这里调用后端API开始分析
        // const response = await diagnosticApi.startAnalysis({
        //   sessionId: this.diagnosticSession,
        //   category: this.formData.category,
        //   subject: this.formData.subject,
        //   paperType: this.formData.paperType
        // })

        // 模拟分析过程
        this.simulateAnalysis()
      } catch (error) {
        this.currentStatus = 'error'
        this.errorMessage = error.message || '启动分析失败'
        this.$message.error('启动分析失败，请重试')
      }
    },

    // 模拟分析过程（实际项目中替换为真实API调用）
    simulateAnalysis() {
      const messages = [
        '正在识别试卷内容...',
        '启动深度推理模型...',
        '多智能体协同分析中...',
        '生成分析报告...'
      ]

      let step = 0
      const timer = setInterval(() => {
        if (step < this.processSteps.length) {
          this.currentStep = step + 1
          this.analysisMessage = messages[step]
          this.analysisProgress = ((step + 1) / this.processSteps.length) * 100
          step++
        } else {
          clearInterval(timer)
          setTimeout(() => {
            this.currentStatus = 'completed'
            this.diagnosticAccuracy = 95
            this.errorCount = 3
            this.analysisTime = 12
            this.$message.success('分析完成！')
          }, 1000)
        }
      }, 2000)

      this.analysisTimer = timer
    },

    clearTimer() {
      if (this.analysisTimer) {
        clearInterval(this.analysisTimer)
        this.analysisTimer = null
      }
    },

    cancelDiagnostic() {
      this.clearTimer()
      this.currentStatus = 'waiting'
      this.analysisProgress = 0
      this.currentStep = 0
      this.$message.info('已取消分析')
    },

    retryDiagnostic() {
      this.currentStatus = 'waiting'
      this.errorMessage = ''
      this.analysisProgress = 0
      this.currentStep = 0
    },

    viewReport() {
      // 跳转到报告页面或发射事件给父组件
      this.$emit('show-report', {
        sessionId: this.diagnosticSession,
        category: this.formData.category,
        subject: this.formData.subject,
        paperType: this.formData.paperType,
        accuracy: this.diagnosticAccuracy,
        errorCount: this.errorCount,
        analysisTime: this.analysisTime
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.upload-container {
  min-height: 100vh;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.page-header {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .title-section {
      .main-title {
        font-size: 28px;
        font-weight: 600;
        color: #2c3e50;
        margin: 0 0 8px 0;
      }

      .subtitle {
        font-size: 16px;
        color: #7f8c8d;
        margin: 0;
      }
    }

    .ai-badge {
      display: flex;
      align-items: center;
      padding: 12px 20px;
      background: linear-gradient(135deg, #667eea, #764ba2);
      color: white;
      border-radius: 25px;
      font-weight: 500;

      i {
        margin-right: 8px;
        font-size: 18px;
      }
    }
  }
}

.main-content {
  .upload-card, .status-card {
    border-radius: 16px;
    overflow: hidden;
    border: none;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
  color: #2c3e50;

  .header-left {
    display: flex;
    align-items: center;

    i {
      margin-right: 8px;
      font-size: 18px;
      color: #667eea;
    }
  }
}

.upload-content {
  .config-section {
    margin-bottom: 30px;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 12px;
  }

  .upload-area {
    .upload-dragger {
      .el-upload-dragger {
        width: 100%;
        height: 200px;
        border: 2px dashed #d3dce6;
        border-radius: 12px;
        background: #fafbfc;
        position: relative;
        overflow: hidden;
        transition: all 0.3s;

        &:hover {
          border-color: #667eea;
          background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
        }
      }

      .upload-content-area, .uploading-content {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;

        .upload-icon {
          font-size: 48px;
          color: #c0c4cc;
          margin-bottom: 16px;
        }

        .upload-text {
          text-align: center;

          .main-text {
            font-size: 16px;
            color: #606266;
            margin: 0 0 8px 0;
          }

          .sub-text {
            font-size: 14px;
            color: #909399;
            margin: 0;

            em {
              color: #667eea;
              font-style: normal;
              font-weight: 500;
            }
          }
        }
      }
    }

    .upload-tips {
      margin-top: 20px;
      display: flex;
      flex-wrap: wrap;
      gap: 15px;

      .tip-item {
        display: flex;
        align-items: center;
        font-size: 13px;
        color: #909399;

        i {
          margin-right: 6px;
          color: #c0c4cc;
        }
      }
    }
  }
}

.status-content {
  min-height: 500px;
  display: flex;
  flex-direction: column;

  .status-waiting, .status-analyzing, .status-completed, .status-error {
    flex-grow: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 20px 0;

    .status-icon {
      width: 80px;
      height: 80px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 20px;

      i {
        font-size: 40px;
      }

      &.success {
        background: rgba(103, 194, 58, 0.1);
        color: #67c23a;
      }

      &.error {
        background: rgba(245, 108, 108, 0.1);
        color: #f56c6c;
      }
    }

    h3 {
      font-size: 20px;
      color: #303133;
      margin: 0 0 12px 0;
    }

    .status-desc {
      color: #909399;
      font-size: 14px;
      line-height: 1.6;
      margin-bottom: 20px;
    }
  }

  .requirement-check {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: 20px;

    .check-item {
      display: flex;
      align-items: center;
      padding: 8px 16px;
      border-radius: 6px;
      background: #f5f7fa;
      color: #909399;
      transition: all 0.3s;

      &.completed {
        background: rgba(103, 194, 58, 0.1);
        color: #67c23a;
      }

      i {
        margin-right: 8px;
      }
    }
  }

  .progress-circle {
    margin-bottom: 24px;
  }

  .ai-process {
    width: 100%;
    margin-top: 24px;

    .process-step {
      display: flex;
      align-items: center;
      padding: 12px 0;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
      }

      .step-icon {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: #f5f7fa;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 12px;
        transition: all 0.3s;

        i {
          font-size: 16px;
          color: #c0c4cc;
        }
      }

      .step-text {
        flex-grow: 1;
        text-align: left;

        .step-name {
          display: block;
          font-weight: 500;
          color: #606266;
          margin-bottom: 4px;
        }

        .step-desc {
          display: block;
          font-size: 12px;
          color: #909399;
        }
      }

      .step-status {
        .status-done {
          color: #67c23a;
        }

        .status-processing {
          color: #667eea;
        }
      }

      &.active {
        .step-icon {
          background: rgba(103, 194, 58, 0.1);

          i {
            color: #67c23a;
          }
        }

        .step-text .step-name {
          color: #67c23a;
        }
      }

      &.current {
        .step-icon {
          background: rgba(102, 126, 234, 0.1);

          i {
            color: #667eea;
          }
        }

        .step-text .step-name {
          color: #667eea;
        }
      }
    }
  }

  .result-summary {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: 20px;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 8px;

    .summary-item {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .label {
        color: #606266;
        font-size: 14px;
      }

      .value {
        font-weight: 600;
        font-size: 16px;
        color: #303133;

        &.success {
          color: #67c23a;
        }
      }
    }
  }

  .error-message {
    color: #f56c6c;
    font-size: 14px;
    margin-bottom: 16px;
  }

  .error-suggestions {
    text-align: left;
    background: #fef0f0;
    padding: 16px;
    border-radius: 8px;
    border-left: 4px solid #f56c6c;

    h4 {
      color: #f56c6c;
      margin: 0 0 8px 0;
      font-size: 14px;
    }

    ul {
      margin: 0;
      padding-left: 20px;
      color: #606266;
      font-size: 13px;

      li {
        margin-bottom: 4px;
      }
    }
  }

  .action-buttons {
    margin-top: auto;
    padding-top: 20px;

    .primary-btn, .success-btn {
      width: 100%;
      height: 44px;
      font-size: 16px;
      font-weight: 500;
      border-radius: 22px;
      border: none;

      i {
        margin-right: 8px;
      }
    }

    .primary-btn {
      background: linear-gradient(135deg, #667eea, #764ba2);

      &:hover {
        background: linear-gradient(135deg, #5a6fd8, #6a4190);
      }
    }

    .success-btn {
      background: linear-gradient(135deg, #67c23a, #85ce61);

      &:hover {
        background: linear-gradient(135deg, #5daf34, #7bc862);
      }
    }

    .analyzing-buttons {
      width: 100%;
    }
  }
}

// 响应式设计
@media (max-width: 1200px) {
  .upload-container {
    padding: 15px;
  }

  .page-header {
    padding: 20px;

    .header-content {
      flex-direction: column;
      gap: 15px;
      text-align: center;
    }
  }
}

@media (max-width: 768px) {
  .main-content {
    .el-col {
      margin-bottom: 20px;
    }
  }

  .upload-content .config-section {
    .el-col {
      margin-bottom: 15px;
    }
  }

  .upload-area .upload-tips {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
