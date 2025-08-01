<template>
  <div class="app-container error-review-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ recentErrorCount }}</div>
            <div class="card-label">近7日错题数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ weakKnowledgePoints.length }}</div>
            <div class="card-label">主要薄弱知识点</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="data-card">
          <div class="card-content">
            <div class="card-value">{{ masteryRate }}%</div>
            <div class="card-label">平均正确率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="always" class="table-card">
      <div slot="header" class="clearfix">
        <span>详细错题列表</span>
        <el-input v-model="search" size="mini" placeholder="按知识点搜索" class="search-input" clearable />
      </div>

      <el-table v-loading="loading" :data="paginatedData" style="width: 100%">
        <el-table-column type="index" label="序号" width="80" />
        <el-table-column prop="question" label="题目摘要">
          <template slot-scope="scope">
            <div class="question-summary">{{ scope.row.question }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="knowledgePoint" label="关联知识点" width="200">
          <template slot-scope="scope">
            <el-tag type="warning">{{ scope.row.knowledgePoint }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="date" label="出错日期" width="180" />
        <el-table-column label="操作" width="150">
          <template slot-scope="scope">
            <el-button size="mini" @click="handleView(scope.row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top: 20px; text-align: right;"
        :current-page.sync="currentPage"
        :page-size="pageSize"
        layout="total, prev, pager, next"
        :total="filteredData.length"
      />
    </el-card>

    <el-dialog :title="'错题详情'" :visible.sync="dialogVisible" width="50%">
      <div v-if="selectedQuestion">
        <h3>题目：</h3>
        <p>{{ selectedQuestion.question }}</p>
        <el-divider />
        <h3>您的答案：</h3>
        <p style="color: #F56C6C;">{{ selectedQuestion.yourAnswer }}</p>
        <el-divider />
        <h3>正确答案与解析 (AI生成)：</h3>
        <div class="ai-analysis" v-html="selectedQuestion.analysis" />
      </div>
      <span slot="footer" class="dialog-footer">
        <el-button type="primary" @click="dialogVisible = false">我明白了</el-button>
      </span>
    </el-dialog>

  </div>
</template>

<script>
export default {
  name: 'ErrorReview',
  data() {
    return {
      loading: false,
      search: '',
      currentPage: 1,
      pageSize: 10,
      dialogVisible: false,
      selectedQuestion: null,
      // --- 以下为模拟数据，将来应从后端API获取 ---
      recentErrorCount: 23,
      weakKnowledgePoints: ['函数', '指针', '递归'],
      masteryRate: 78,
      errorList: [
        { id: 1, question: '在Python中，以下哪个变量名是无效的？', yourAnswer: '_my_variable', correctAnswer: '2nd_variable', knowledgePoint: '变量', date: '2025-07-31', analysis: '<p><b>解析：</b>变量名不能以数字开头。<code>_my_variable</code> 是一个有效的变量名，通常用来表示内部使用。</p><p><b>学习建议：</b>请复习编程语言中关于“标识符”的命名规则。</p>' },
        { id: 2, question: '关于HTTP状态码，404代表什么？', yourAnswer: '服务器内部错误', correctAnswer: '未找到页面', knowledgePoint: '计算机网络', date: '2025-07-30', analysis: '<p><b>解析：</b>404 Not Found 是一个标准的HTTP错误码，表示客户端能够与服务器通信，但服务器找不到请求的资源。</p>' },
        // ... 添加更多模拟错题数据
        { id: 3, question: 'Vue的生命周期钩子中，created和mounted的区别是？', yourAnswer: '没有区别', correctAnswer: 'created时DOM未挂载，mounted时DOM已挂载', knowledgePoint: 'Vue.js', date: '2025-07-29', analysis: '<p><b>解析：</b><code>created</code> 钩子在实例创建完成后被立即调用，此时数据观测、属性和方法的运算已完成，但$el属性目前尚不可用。<code>mounted</code> 钩子在el被新创建的vm.$el替换，并挂载到实例上去之后调用，此时可以操作DOM。</p>' }
      ]
    }
  },
  computed: {
    // 根据搜索词过滤数据
    filteredData() {
      if (!this.search) {
        return this.errorList
      }
      return this.errorList.filter(item => {
        return item.knowledgePoint.toLowerCase().includes(this.search.toLowerCase())
      })
    },
    // 前端分页
    paginatedData() {
      const start = (this.currentPage - 1) * this.pageSize
      const end = start + this.pageSize
      return this.filteredData.slice(start, end)
    }
  },
  methods: {
    handleView(row) {
      this.selectedQuestion = row
      this.dialogVisible = true
    }
  }
}
</script>

<style lang="scss" scoped>
.error-review-page {
  padding: 20px;
}

.data-card {
  text-align: center;
  .card-value {
    font-size: 36px;
    font-weight: bold;
    color: #409EFF;
  }
  .card-label {
    margin-top: 10px;
    color: #909399;
    font-size: 14px;
  }
}

.table-card {
  margin-top: 30px;
}

.search-input {
  width: 200px;
  float: right;
}

.question-summary {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ai-analysis {
  background-color: #f5f7fa;
  padding: 15px;
  border-radius: 6px;
  line-height: 1.8;
}
</style>
