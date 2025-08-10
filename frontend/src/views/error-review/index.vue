<template>
  <div class="app-container error-review-page">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="5">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ totalErrorCount }}</div>
            <div class="card-label">总错题数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="5">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ recentErrorCount }}</div>
            <div class="card-label">近7日错题数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="5">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ weakKnowledgePoints.length }}</div>
            <div class="card-label">薄弱知识点</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ masteryRate }}%</div>
            <div class="card-label">平均正确率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="5">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ reviewedCount }}</div>
            <div class="card-label">已复习</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 分类Tab和操作区 -->
    <el-card shadow="always" class="category-card">
      <div class="category-header">
        <el-tabs v-model="activeCategory" @tab-click="handleCategoryChange">
          <el-tab-pane label="全部" name="all"></el-tab-pane>
          <el-tab-pane
            v-for="category in categoryList"
            :key="category"
            :label="category"
            :name="category">
          </el-tab-pane>
        </el-tabs>

        <div class="header-actions">
          <el-input
            v-model="searchKeyword"
            size="small"
            placeholder="按知识点搜索"
            class="search-input"
            clearable
            @input="handleSearch">
            <i slot="prefix" class="el-input__icon el-icon-search"></i>
          </el-input>
          <el-select v-model="difficultyFilter" size="small" placeholder="难度筛选" clearable @change="handleFilter">
            <el-option label="简单" value="简单"></el-option>
            <el-option label="中等" value="中等"></el-option>
            <el-option label="困难" value="困难"></el-option>
          </el-select>
        </div>
      </div>
    </el-card>

    <!-- 错题列表 -->
    <el-card shadow="always" class="table-card">
      <div slot="header" class="table-header">
        <span>错题详情 ({{ filteredErrorList.length }}道)</span>
        <div class="header-right">
          <el-button size="small" type="primary" @click="exportErrorQuestions">
            <i class="el-icon-download"></i> 导出错题
          </el-button>
        </div>
      </div>

      <el-table
        v-loading="loading"
        :data="paginatedData"
        style="width: 100%"
        @row-click="viewErrorDetail">
        <el-table-column type="index" label="序号" width="60" />

        <el-table-column label="题目内容" min-width="250">
          <template slot-scope="scope">
            <div class="question-content">
              <div class="question-text">{{ scope.row.question }}</div>
              <div class="question-meta">
                <el-tag size="mini" :type="getDifficultyTagType(scope.row.difficultyLevel)">
                  {{ scope.row.difficultyLevel }}
                </el-tag>
                <el-tag size="mini" type="info" class="knowledge-tag">
                  {{ scope.row.knowledgePoint }}
                </el-tag>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="我的答案" width="120">
          <template slot-scope="scope">
            <div class="student-answer">
              <span class="answer-text error-answer">{{ scope.row.studentAnswer }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="正确答案" width="150">
          <template slot-scope="scope">
            <div class="correct-answer">
              <span class="answer-preview">{{ getAnswerPreview(scope.row.correctAnswerWithAnalysis) }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="知识点" width="120">
          <template slot-scope="scope">
            <el-tag type="info" size="small">{{ scope.row.knowledgePoint }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="难度等级" width="100">
          <template slot-scope="scope">
            <el-tag :type="getDifficultyTagType(scope.row.difficultyLevel)" size="small">
              {{ scope.row.difficultyLevel }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="复习状态" width="100">
          <template slot-scope="scope">
            <el-tag :type="scope.row.reviewed ? 'success' : 'warning'" size="small">
              {{ scope.row.reviewed ? '已复习' : '待复习' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="primary" @click.stop="handleViewDetail(scope.row)">
              查看详情
            </el-button>
            <el-button
              size="mini"
              :type="scope.row.reviewed ? 'info' : 'success'"
              @click.stop="toggleReviewStatus(scope.row)">
              {{ scope.row.reviewed ? '取消复习' : '标记复习' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top: 20px; text-align: right;"
        :current-page.sync="currentPage"
        :page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="filteredErrorList.length"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange" />
    </el-card>

    <!-- 错题详情对话框 -->
    <el-dialog
      title="错题详情"
      :visible.sync="detailDialogVisible"
      width="70%"
      class="detail-dialog">
      <div v-if="selectedQuestion" class="question-detail">
        <div class="detail-section">
          <h3><i class="el-icon-edit-outline"></i> 题目内容</h3>
          <div class="question-content-detail">{{ selectedQuestion.question }}</div>
        </div>

        <el-divider />

        <div class="detail-section">
          <h3><i class="el-icon-warning"></i> 我的答案</h3>
          <div class="student-answer-detail error-text">
            {{ selectedQuestion.studentAnswer }}
          </div>
        </div>

        <el-divider />

        <div class="detail-section">
          <h3><i class="el-icon-check"></i> 正确答案与解析</h3>
          <div class="ai-analysis" v-html="formatAnalysis(selectedQuestion.correctAnswerWithAnalysis)" />
        </div>

        <el-divider />

        <div class="detail-meta">
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="meta-item">
                <span class="meta-label">知识点：</span>
                <el-tag type="info">{{ selectedQuestion.knowledgePoint }}</el-tag>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="meta-item">
                <span class="meta-label">难度等级：</span>
                <el-tag :type="getDifficultyTagType(selectedQuestion.difficultyLevel)">
                  {{ selectedQuestion.difficultyLevel }}
                </el-tag>
              </div>
            </el-col>
          </el-row>
        </div>
      </div>

      <span slot="footer" class="dialog-footer">
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button
          type="primary"
          @click="toggleReviewStatus(selectedQuestion)">
          {{ selectedQuestion && selectedQuestion.reviewed ? '标记为未复习' : '标记为已复习' }}
        </el-button>
        <el-button type="success" @click="addToFavorites(selectedQuestion)">
          <i class="el-icon-star-off"></i> 收藏
        </el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import request from '@/utils/request'

export default {
  name: 'ErrorReview',
  data() {
    return {
      loading: false,
      searchKeyword: '',
      difficultyFilter: '',
      currentPage: 1,
      pageSize: 10,
      activeCategory: 'all',
      detailDialogVisible: false,
      selectedQuestion: null,
      currentErrorIndex: 0,
      isFullscreen: false,

      // 动态分类列表
      categoryList: [],

      // 统计数据
      totalErrorCount: 0,
      recentErrorCount: 0,
      weakKnowledgePoints: [],
      masteryRate: 0,
      reviewedCount: 0,

      // 错题数据
      errorList: [],
      filteredErrorList: []
    }
  },

  computed: {
    // 由于后端已经按分类返回数据，这里直接返回errorList
    categoryFilteredData() {
      return this.errorList
    },

    // 前端分页数据
    paginatedData() {
      const start = (this.currentPage - 1) * this.pageSize
      const end = start + this.pageSize
      return this.filteredErrorList.slice(start, end)
    }
  },

  mounted() {
    this.initializeData()
  },

  methods: {
    // 初始化数据
  async initializeData() {
    console.log('🚀 开始初始化数据...')

    // 检查登录状态
    const token = this.$store.getters.token
    if (!token) {
      console.log('⚠️ 未登录，跳转到登录页面')
      this.$message.warning('请先登录')
      this.$router.push('/login')
      return
    }

    console.log('✅ 已登录，开始获取数据')

    try {
      await this.fetchCategoryList()
      await this.fetchErrorQuestions('')
    } catch (error) {
      console.error('❌ 初始化数据失败:', error)
    }
  },


    // 获取分类列表 - 真实后端版本
  async fetchCategoryList() {
    try {
      console.log('📋 开始获取分类列表...')

      const response = await request({
        url: '/question/categoryList',
        method: 'get'
      })

      console.log('📋 分类列表响应:', response)

      if (response.code === 1) {
        this.categoryList = response.data || []
        console.log('✅ 获取分类列表成功:', this.categoryList)

        if (this.categoryList.length > 0) {
          this.$message.success(`成功获取${this.categoryList.length}个分类`)
        } else {
          this.$message.info('暂无分类数据')
        }
      } else {
        console.error('❌ 获取分类列表业务失败:', response.msg)
        this.$message.error(response.msg || '获取分类列表失败')
        this.categoryList = []
      }
    } catch (error) {
      console.error('❌ 获取分类列表失败:', error)

      // 如果是401错误，不做额外处理，request.js已经处理了
      if (error.response && error.response.status === 401) {
        console.log('🔐 认证失败，等待重新登录...')
        return
      }

      this.$message.error('获取分类列表失败')
      this.categoryList = []
    }
  },

     // 获取错题数据 - 修正参数传递
    // 获取错题数据 - 真实后端版本
  async fetchErrorQuestions(category = '') {
    this.loading = true

    try {
      console.log('📝 开始获取错题数据，分类:', category)

      // 构建请求参数
      const params = {}
      if (category && category !== 'all' && category.trim() !== '') {
        params.category = String(category).trim()
      }

      console.log('📝 请求参数:', params)

      const response = await request({
        url: '/question/all',
        method: 'get',
        params: params
      })

      console.log('📝 错题数据响应:', response)

      if (response.code === 1) {
        this.errorList = response.data ? response.data.map((item, index) => ({
          ...item,
          id: item.id || `error_${index}_${Date.now()}`, // 确保每个项目都有id
          reviewed: item.reviewed !== undefined ? item.reviewed : Math.random() > 0.5 // 使用后端数据或模拟状态
        })) : []

        console.log('✅ 获取错题数据成功，条数:', this.errorList.length)

        if (this.errorList.length > 0) {
          this.$message.success(`成功获取${this.errorList.length}条错题数据`)
        } else {
          this.$message.info('暂无错题数据')
        }

        this.calculateStatistics()
        this.applyFilters()
      } else {
        console.error('❌ 获取错题数据业务失败:', response.msg)
        this.$message.error(response.msg || '获取错题数据失败')
        this.errorList = []
        this.calculateStatistics()
        this.applyFilters()
      }
    } catch (error) {
      console.error('❌ 获取错题数据失败:', error)

      // 如果是401错误，不做额外处理，request.js已经处理了
      if (error.response && error.response.status === 401) {
        console.log('🔐 认证失败，等待重新登录...')
        return
      }

      this.$message.error('获取错题数据失败')
      this.errorList = []
      this.calculateStatistics()
      this.applyFilters()
    } finally {
      this.loading = false
    }
  },
    // 计算统计数据
  calculateStatistics() {
    this.totalErrorCount = this.errorList.length
    this.recentErrorCount = Math.floor(this.totalErrorCount * 0.3) // 模拟近7日数据
    this.masteryRate = this.totalErrorCount > 0 ? Math.floor(Math.random() * 20 + 70) : 0
    this.reviewedCount = this.errorList.filter(item => item.reviewed).length

    // 提取薄弱知识点
    const knowledgePointCount = {}
    this.errorList.forEach(item => {
      if (item.knowledgePoint) {
        knowledgePointCount[item.knowledgePoint] = (knowledgePointCount[item.knowledgePoint] || 0) + 1
      }
    })

    this.weakKnowledgePoints = Object.keys(knowledgePointCount)
      .sort((a, b) => knowledgePointCount[b] - knowledgePointCount[a])
      .slice(0, 5)
  },

  // 应用筛选条件
  applyFilters() {
    let filtered = this.errorList

    // 按关键词搜索
    if (this.searchKeyword) {
      filtered = filtered.filter(item =>
        (item.knowledgePoint && item.knowledgePoint.includes(this.searchKeyword)) ||
        (item.question && item.question.includes(this.searchKeyword))
      )
    }

    // 按难度筛选
    if (this.difficultyFilter) {
      filtered = filtered.filter(item => item.difficultyLevel === this.difficultyFilter)
    }

    this.filteredErrorList = filtered
    this.currentPage = 1
  },

  // 分类切换
  async handleCategoryChange() {
    try {
      console.log('🔄 切换分类:', this.activeCategory)
      const categoryParam = this.activeCategory === 'all' ? '' : this.activeCategory
      await this.fetchErrorQuestions(categoryParam)
    } catch (error) {
      console.error('❌ 切换分类失败:', error)
    }
  },

    // 搜索处理
    handleSearch() {
      this.applyFilters()
    },

    // 筛选处理
    handleFilter() {
      this.applyFilters()
    },

    // 分页大小改变
    handleSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
    },

    // 当前页改变
    handleCurrentChange(val) {
      this.currentPage = val
    },

    // 查看错题详情
    viewErrorDetail(row) {
      this.selectedQuestion = row
      this.currentErrorIndex = this.filteredErrorList.findIndex(item => item.id === row.id)
      this.detailDialogVisible = true
    },

    // 在错题间导航
    navigateError(direction) {
      const newIndex = this.currentErrorIndex + direction
      if (newIndex >= 0 && newIndex < this.filteredErrorList.length) {
        this.currentErrorIndex = newIndex
        this.selectedQuestion = this.filteredErrorList[newIndex]
      }
    },

    // 导出错题
    exportErrorQuestions() {
      this.$message.info('导出功能开发中...')
    },

    // 生成错题本
    generateLogbook() {
      if (this.filteredErrorList.length === 0) {
        this.$message.warning('没有错题数据，无法生成错题本')
        return
      }
      this.$message.success('错题本生成功能开发中...')
    },

    // 打印错题本
    printLogbook() {
      const printWindow = window.open('', '_blank')
      const logbookHtml = this.generateLogbookHTML()

      printWindow.document.write(logbookHtml)
      printWindow.document.close()
      printWindow.focus()

      setTimeout(() => {
        printWindow.print()
        printWindow.close()
      }, 500)
    },

    // 生成错题本HTML
    generateLogbookHTML() {
      const currentTime = this.getCurrentTime()
      const subject = this.activeCategory === 'all' ? '全部学科' : this.activeCategory

      let html = `
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
          <meta charset="UTF-8">
          <meta name="viewport" content="width=device-width, initial-scale=1.0">
          <title>学生个人错题本 - 学科: ${subject}</title>
          <style>
            /* 这里包含你HTML模板中的所有CSS样式 */
            :root {
              --primary-color: #007bff; --success-color: #28a745; --danger-color: #dc3545; --warning-color: #ffc107;
              --dark-color: #343a40; --light-gray: #f8f9fa; --border-color: #dee2e6;
              --text-color: #212529; --text-muted: #6c757d;
            }
            body {
              font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
              line-height: 1.8; color: var(--text-color); background-color: var(--light-gray);
              margin: 0; padding: 25px;
            }
            .logbook-container {
              max-width: 950px; margin: 20px auto; background: #fff;
              padding: 30px 50px; border-radius: 16px;
              box-shadow: 0 10px 40px rgba(0,0,0,0.06); border: 1px solid var(--border-color);
            }
            .header {
              text-align: center; border-bottom: 1px solid var(--border-color);
              padding-bottom: 20px; margin-bottom: 30px;
            }
            .header h1 { color: var(--dark-color); margin: 0; font-size: 2.2em; font-weight: 600; }
            .header p { color: var(--text-muted); font-size: 1em; margin-top: 10px; }
            .summary-box {
              background-color: #f1f7ff; padding: 20px 25px; border-radius: 10px;
              margin-bottom: 40px; border-left: 5px solid var(--primary-color);
            }
            .error-entry {
              border: 1px solid var(--border-color); border-radius: 12px;
              margin-bottom: 40px; overflow: hidden;
            }
            .error-header {
              background-color: var(--dark-color); color: #fff; padding: 15px 25px;
              font-weight: 600; font-size: 1.15em;
            }
            .error-body { padding: 30px; background-color: #fff; }
            .detail-block { margin-bottom: 25px; }
            .detail-label {
              font-weight: 600; color: var(--dark-color); margin-bottom: 10px;
              font-size: 1.1em;
            }
            .detail-content {
              background-color: var(--light-gray); border: 1px solid var(--border-color);
              border-radius: 8px; padding: 15px 20px;
              word-wrap: break-word;
            }
            .student-answer .detail-content { background-color: #fff6f6; border-color: #f5c6cb; color: #721c24; }
            .correct-answer .detail-content { background-color: #eafaf1; border-color: #b8e9c6; color: var(--text-color); }
          </style>
        </head>
        <body>
          <div class="logbook-container">
            <div class="header">
              <h1>学生个人错题本</h1>
              <p>学科: ${subject} | 最后更新时间: ${currentTime}</p>
            </div>

            <div class="summary-box">
              <p><strong>错题总数:</strong> ${this.filteredErrorList.length} 道</p>
              <p><strong>主要薄弱知识点:</strong></p>
              <ol>
                ${this.weakKnowledgePoints.map(point => `<li>${point}</li>`).join('')}
              </ol>
            </div>
      `

      // 添加每道错题
      this.filteredErrorList.forEach((error, index) => {
        html += `
          <div class="error-entry">
            <div class="error-header">
              <span>错题 ${index + 1}</span>
            </div>
            <div class="error-body">
              <div class="detail-block question-text">
                <div class="detail-label">题目原文</div>
                <div class="detail-content">${this.formatContent(error.question)}</div>
              </div>

              <div class="detail-block student-answer">
                <div class="detail-label">我的答案</div>
                <div class="detail-content">${error.studentAnswer}</div>
              </div>

              <div class="detail-block correct-answer">
                <div class="detail-label">正确答案与详细解析</div>
                <div class="detail-content">${this.formatContent(error.correctAnswerWithAnalysis)}</div>
              </div>

              <div class="detail-block knowledge-points">
                <div class="detail-label">核心知识点</div>
                <div class="detail-content">
                  <ul><li>${error.knowledgePoint}</li></ul>
                </div>
              </div>
            </div>
          </div>
        `
      })

      html += `
            <div style="text-align: center; margin-top: 20px; padding-top: 30px; border-top: 1px dashed var(--border-color); color: var(--text-muted);">
              <p>--- 报告结束 ---</p>
            </div>
          </div>
        </body>
        </html>
      `

      return html
    },

    // [新增] 获取答案预览，用于表格显示
    getAnswerPreview(analysis) {
        if (!analysis) return '暂无答案';
        const match = analysis.match(/(答案：|【答案】)([\s\S]*?)(【解析】|解析：|$)/);
        if (match && match[2]) {
            const answerText = match[2].trim();
            return answerText.length > 30 ? answerText.substring(0, 30) + '...' : answerText;
        }
        return analysis.length > 30 ? analysis.substring(0, 30) + '...' : analysis;
    },

    // [新增] 格式化AI解析，用于弹窗显示
    formatAnalysis(analysis) {
        if (!analysis) return '';
        return analysis.replace(/【解析】/g, '<br><strong>【解析】</strong>')
                       .replace(/【答案】/g, '<strong>【答案】</strong>')
                       .replace(/\n/g, '<br>');
    },

    // 获取当前时间
    getCurrentTime() {
      const now = new Date()
      return now.toLocaleString('zh-CN')
    },

    // 格式化内容（处理换行等）
    formatContent(content) {
      if (!content) return ''
      return content.replace(/\n/g, '<br>')
    },

    // 获取难度标签类型
    getDifficultyTagType(difficulty) {
      const typeMap = {
        '简单': 'success',
        '中等': 'warning',
        '困难': 'danger'
      }
      return typeMap[difficulty] || 'info'
    },

    // [新增] 查看详情（按钮点击）
    handleViewDetail(row) {
      this.viewErrorDetail(row);
    },

    // [新增] 切换复习状态
    toggleReviewStatus(question) {
      if (question) {
        question.reviewed = !question.reviewed;
        this.reviewedCount = this.errorList.filter(item => item.reviewed).length;
        this.$message.success(question.reviewed ? '已标记为复习' : '已取消复习');
      }
    },

    // [新增] 添加到收藏
    addToFavorites(question) {
      this.$message.info(`收藏功能开发中：${question.knowledgePoint}`);
    }
  }
}
</script>

<style lang="scss" scoped>
.error-review-page {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

.stats-row {
  margin-bottom: 20px;
}

.data-card {
  text-align: center;
  border-radius: 12px;
  transition: all 0.3s;
  background: #ffffff;
  border: 1px solid #e2e8f0;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
  }

  .card-content {
    padding: 20px 10px;
  }

  .card-value {
    font-size: 32px;
    font-weight: bold;
    color: #4a5568;
    margin-bottom: 8px;
  }

  .card-label {
    color: #718096;
    font-size: 14px;
    font-weight: 500;
  }
}

.category-card {
  margin-bottom: 20px;
  border-radius: 12px;
  background: #ffffff;
  .category-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .header-actions {
    display: flex;
    gap: 10px;

    .search-input {
      width: 200px;
    }
  }
}

.table-card {
  border-radius: 12px;
  background: #ffffff;

  .table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;
    color: #2d3748;
  }
}

.question-content {
  .question-text {
    font-size: 14px;
    color: #2d3748;
    margin-bottom: 8px;
  }
  .question-meta {
    display: flex;
    gap: 8px;
  }
}

.student-answer .answer-text,
.correct-answer .answer-text {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
}

.error-answer {
  color: #c53030;
  background-color: #fed7d7;
}

.correct-answer .answer-preview {
    color: #2f855a;
}

.logbook-dialog {
  .dialog-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
  }

  .dialog-actions {
    display: flex;
    align-items: center;
  }
}

.logbook-container {
  max-width: 950px;
  margin: 0 auto;
  background: #fff;
  padding: 30px;
  border-radius: 16px;
  font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
  line-height: 1.8;
  color: #212529;

  .header {
    text-align: center;
    border-bottom: 1px solid #dee2e6;
    padding-bottom: 20px;
    margin-bottom: 30px;

    h1 {
      color: #343a40;
      margin: 0;
      font-size: 2.2em;
      font-weight: 600;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    p {
      color: #6c757d;
      font-size: 1em;
      margin-top: 10px;
    }
  }

  .summary-box {
    background: linear-gradient(135deg, #f1f7ff 0%, #e8f4ff 100%);
    padding: 20px 25px;
    border-radius: 10px;
    margin-bottom: 40px;
    border-left: 5px solid #007bff;

    p {
      margin: 8px 0;

      strong {
        color: #007bff;
      }
    }
  }

  .error-entry {
    border: 1px solid #dee2e6;
    border-radius: 12px;
    margin-bottom: 40px;
    overflow: hidden;
    transition: all 0.3s ease;

    &:hover {
      box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
    }

    .error-header {
      background: linear-gradient(135deg, #343a40 0%, #495057 100%);
      color: #fff;
      padding: 15px 25px;
      font-weight: 600;
      font-size: 1.15em;
      display: flex;
      justify-content: space-between;
      align-items: center;

      .meta-info {
        display: flex;
        align-items: center;
        gap: 15px;
      }

      .difficulty-tag {
        padding: 4px 12px;
        border-radius: 15px;
        font-size: 0.8em;
        font-weight: 500;

        &.简单 {
          background-color: #28a745;
          color: white;
        }

        &.中等 {
          background-color: #ffc107;
          color: #212529;
        }

        &.困难 {
          background-color: #dc3545;
          color: white;
        }
      }
    }

    .error-body {
      padding: 30px;
      background-color: #fff;

      .detail-block {
        margin-bottom: 25px;

        &:last-child {
          margin-bottom: 0;
        }

        .detail-label {
          font-weight: 600;
          color: #343a40;
          margin-bottom: 10px;
          font-size: 1.1em;
          display: flex;
          align-items: center;

          &::before {
            content: '';
            display: inline-block;
            width: 20px;
            height: 20px;
            margin-right: 12px;
            background-size: contain;
            background-repeat: no-repeat;
            background-position: center;
            flex-shrink: 0;
          }
        }

        .detail-content {
          background-color: #f8f9fa;
          border: 1px solid #dee2e6;
          border-radius: 8px;
          padding: 15px 20px;
          margin-left: 32px;
          word-wrap: break-word;
          box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.04);

          ul {
            padding-left: 20px;
            margin: 5px 0;
          }
        }

        // 特定块的样式
        &.question-text .detail-label::before {
          background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23007bff'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 17h-2v-2h2v2zm2.07-7.75l-.9.92C13.45 12.9 13 13.5 13 15h-2v-.5c0-1.1.45-2.1 1.17-2.83l1.24-1.26c.37-.36.59-.86.59-1.41 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 .88-.36 1.68-.93 2.25z'/%3E%3C/svg%3E");
        }

        &.student-answer {
          .detail-label::before {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23dc3545'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.95 13.54L12 10.59 7.05 15.54 5.64 14.12 10.59 9.17 5.64 4.22l1.41-1.41L12 7.76l4.95-4.95 1.41 1.41L13.41 9.17l4.95 4.95-1.41 1.42z'/%3E%3C/svg%3E");
          }

          .detail-content {
            background: linear-gradient(135deg, #fff6f6 0%, #ffeaea 100%);
            border-color: #f5c6cb;
            color: #721c24;
          }
        }

        &.correct-answer {
          .detail-label::before {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%2328a745'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z'/%3E%3C/svg%3E");
          }

          .detail-content {
            background: linear-gradient(135deg, #eafaf1 0%, #d4edda 100%);
            border-color: #b8e9c6;
            color: #212529;
          }
        }

        &.knowledge-points {
          .detail-label::before {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23f39c12'%3E%3Cpath d='M17.63 5.84C17.27 5.33 16.67 5 16 5L5 5.01C3.9 5.01 3 5.91 3 7v10c0 1.1.9 1.99 2 1.99L16 19c.67 0 1.27-.33 1.63-.84L22 12l-4.37-6.16zM16 17H5V7h11l3.55 5L16 17z'/%3E%3C/svg%3E");
          }

          .detail-content {
            background: linear-gradient(135deg, #f2f4f6 0%, #e9ecef 100%);
            color: #212529;
          }
        }
      }
    }
  }

  .navigation-buttons {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 30px;
    padding: 20px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    border-radius: 10px;

    .nav-info {
      font-weight: 600;
      color: #495057;
      background: white;
      padding: 8px 16px;
      border-radius: 20px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
  }
}

// Element UI样式重写
::v-deep .el-card {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

  .el-card__body {
    padding: 20px;
  }
}

::v-deep .el-table {
  border-radius: 8px;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.98);

  .el-table__header {
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);

    th {
      background: transparent;
      color: #495057;
      font-weight: 600;
    }
  }

  .el-table__row {
    transition: all 0.3s;

    &:hover {
      background: linear-gradient(135deg, #f8f9ff 0%, #f1f5f9 100%);
    }
  }
}

::v-deep .el-tabs {
  .el-tabs__item {
    font-weight: 500;
    color: #6b7280;

    &.is-active {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      font-weight: 600;
    }

    &:hover {
      color: #667eea;
    }
  }

  .el-tabs__active-bar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
}

::v-deep .el-pagination {
  .el-pagination__total {
    color: #6b7280;
  }

  .el-pager li.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 4px;
  }
}

::v-deep .el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
  }
}

::v-deep .el-button--success {
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #38a169 0%, #2f855a 100%);
  }
}

::v-deep .el-tag {
  border-radius: 6px;
  font-weight: 500;
}

::v-deep .el-dialog {
  border-radius: 12px;

  .el-dialog__header {
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    padding: 20px 20px 15px;
    border-radius: 12px 12px 0 0;

    .el-dialog__title {
      font-weight: 600;
      color: #374151;
    }
  }

  .el-dialog__body {
    padding: 0;
    max-height: 80vh;
    overflow-y: auto;
  }

  &.logbook-dialog {
    .el-dialog__body {
      padding: 20px;
    }
  }
}

// 响应式适配
@media (max-width: 768px) {
  .error-review-page {
    padding: 10px;
  }

  .stats-row {
    .el-col {
      margin-bottom: 10px;
    }
  }

  .category-header {
    flex-direction: column;
    align-items: stretch;

    .header-actions {
      margin-top: 15px;
      justify-content: space-between;
    }
  }

  .logbook-container {
    padding: 20px 15px;

    .error-entry .error-body {
      padding: 20px 15px;

      .detail-block .detail-content {
        margin-left: 0;
      }
    }
  }

  .navigation-buttons {
    flex-direction: column;
    gap: 15px;

    .nav-info {
      order: -1;
    }
  }
}

// 打印样式
@media print {
  .error-review-page {
    background: white !important;
    padding: 0 !important;
  }

  .stats-row,
  .category-card,
  .table-card {
    display: none !important;
  }

  .logbook-container {
    box-shadow: none !important;
    border: none !important;
    max-width: none !important;
    margin: 0 !important;
  }

  .navigation-buttons {
    display: none !important;
  }
}
</style>
