<template>
  <div class="learning-path-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <i class="el-icon-guide" />
          高等数学智能学习路径
        </h1>
        <p class="page-subtitle">基于知识图谱的个性化数学学习系统</p>
        <!-- 新增数据统计 -->
        <div v-if="learningStats" class="header-stats">
          <div class="stat-item">
            <span class="stat-number">{{ learningStats.totalNodes }}</span>
            <span class="stat-label">知识点总数</span>
          </div>
          <div class="stat-item">
            <span class="stat-number">{{ learningStats.completedNodes }}</span>
            <span class="stat-label">已掌握</span>
          </div>
          <div class="stat-item">
            <span class="stat-number">{{ Math.round(learningStats.knowledgeProgress) }}%</span>
            <span class="stat-label">掌握度</span>
          </div>
        </div>
      </div>
      <div class="ai-status">
        <div class="ai-indicator" :class="{ 'analyzing': isAnalyzing }">
          <i class="el-icon-cpu" />
        </div>
        <span class="ai-text">{{ isAnalyzing ? 'AI分析中...' : 'AI就绪' }}</span>
      </div>
    </div>

    <!-- 视图切换控制 -->
    <div class="view-controls">
      <div class="controls-header">
        <h3>📊 学习视图</h3>
        <el-button size="small" :loading="isLoading" @click="loadMathPath">
          <i class="el-icon-refresh" />
          重新加载数据
        </el-button>
      </div>
      <el-radio-group v-model="viewMode" @change="onViewModeChange">
        <el-radio-button label="timeline">📅 时间线视图</el-radio-button>
        <el-radio-button label="graph">🕸️ 知识图谱</el-radio-button>
        <el-radio-button label="tree">🌳 树形结构</el-radio-button>
        <el-radio-button label="progress">📈 进度概览</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 知识图谱视图 -->
    <div v-if="viewMode === 'graph'" class="graph-view-section">
      <div class="graph-header">
        <h3>🧠 高等数学知识图谱</h3>
        <div class="graph-controls">
          <el-select v-model="selectedStageForGraph" placeholder="选择章节" size="small" @change="updateGraphData">
            <el-option label="全部章节" value="all" />
            <el-option
              v-for="(stage, index) in learningStages"
              :key="stage.id"
              :label="stage.title"
              :value="index"
            />
          </el-select>
          <el-tooltip content="导出图片" placement="top">
            <el-button size="small" icon="el-icon-camera" @click="exportGraph" />
          </el-tooltip>
        </div>
      </div>

      <!-- 知识图谱容器 -->
      <div class="knowledge-graph-wrapper">
        <div id="knowledge-graph" ref="knowledgeGraph" />
      </div>

      <!-- 图谱统计信息 -->
      <div class="graph-stats">
        <div class="stat-card">
          <div class="stat-value">{{ currentGraphStats.nodes }}</div>
          <div class="stat-label">知识节点</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ currentGraphStats.connections }}</div>
          <div class="stat-label">关联关系</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ currentGraphStats.depth }}</div>
          <div class="stat-label">最大深度</div>
        </div>
      </div>
    </div>

    <!-- 树形结构视图 -->
    <div v-if="viewMode === 'tree'" class="tree-view-section">
      <div class="tree-header">
        <h3>🌳 知识点层次结构</h3>
        <div class="tree-controls">
          <el-button size="small" @click="expandAllNodes">
            <i class="el-icon-plus" />
            展开全部
          </el-button>
          <el-button size="small" @click="collapseAllNodes">
            <i class="el-icon-minus" />
            收起全部
          </el-button>
        </div>
      </div>

      <!-- 树形组件 -->
      <div class="tree-container">
        <el-tree
          ref="knowledgeTree"
          :data="treeData"
          :props="treeProps"
          :expand-on-click-node="false"
          :default-expand-all="false"
          node-key="id"
          @node-click="onTreeNodeClick"
        >
          <span slot-scope="{ node, data }" class="tree-node">
            <span class="tree-node-icon">
              <i :class="getTreeNodeIcon(data)" />
            </span>
            <span class="tree-node-label">{{ node.label }}</span>
            <span v-if="data.completed" class="tree-node-badge">
              <i class="el-icon-check" />
            </span>
            <span v-if="data.progress > 0" class="tree-node-progress">
              {{ data.progress }}%
            </span>
          </span>
        </el-tree>
      </div>
    </div>

    <!-- 进度概览视图 -->
    <div v-if="viewMode === 'progress'" class="progress-view-section">
      <div class="progress-header">
        <h3>📈 学习进度全览</h3>
      </div>

      <!-- 总体进度图表 -->
      <div class="progress-charts">
        <div class="chart-container">
          <h4>章节完成度</h4>
          <div id="stage-progress-chart" ref="stageProgressChart" />
        </div>
        <div class="chart-container">
          <h4>知识点掌握分布</h4>
          <div id="knowledge-distribution-chart" ref="knowledgeDistributionChart" />
        </div>
      </div>

      <!-- 详细统计表格 -->
      <div class="detailed-stats">
        <h4>详细统计</h4>
        <el-table :data="stageStatistics" style="width: 100%">
          <el-table-column prop="title" label="章节名称" width="300" />
          <el-table-column prop="totalLessons" label="总课程数" width="100" />
          <el-table-column prop="completedLessons" label="已完成" width="100" />
          <el-table-column prop="progressPercent" label="完成度" width="120">
            <template slot-scope="scope">
              <el-progress :percentage="scope.row.progressPercent" :stroke-width="6" />
            </template>
          </el-table-column>
          <el-table-column prop="estimatedTime" label="预计学时" width="120" />
          <el-table-column prop="difficulty" label="难度" width="100">
            <template slot-scope="scope">
              <el-rate :value="scope.row.difficulty" disabled show-score text-color="#ff9900" />
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 原有的时间线视图（保持不变） -->
    <div v-if="viewMode === 'timeline'" class="timeline-view-section">
      <!-- 这里保持你原有的学习路径展示代码 -->
      <div class="stages-container">
        <div
          v-for="(stage, stageIndex) in learningStages"
          :key="stage.id"
          class="stage-section"
          :class="{ 'completed': stage.completed, 'current': stage.current, 'locked': stage.locked }"
        >
          <!-- 原有的阶段展示代码保持不变 -->
          <div class="stage-header">
            <div class="stage-title-area">
              <div class="stage-number">{{ stageIndex + 1 }}</div>
              <div class="stage-info">
                <h3 class="stage-title">{{ stage.title }}</h3>
                <p class="stage-description">{{ stage.description }}</p>
                <!-- 新增知识点统计 -->
                <div v-if="stage.totalNodes" class="knowledge-stats">
                  <span class="knowledge-stat">
                    <i class="el-icon-collection" />
                    {{ stage.totalNodes }} 个知识点
                  </span>
                  <span class="knowledge-stat">
                    <i class="el-icon-check" />
                    已掌握 {{ stage.completedNodes || 0 }} 个
                  </span>
                </div>
              </div>
            </div>
            <div class="stage-actions">
              <el-button size="small" @click="viewStageGraph(stage)">
                <i class="el-icon-share" />
                查看图谱
              </el-button>
              <el-button size="small" @click="viewStageDetails(stage)">
                <i class="el-icon-view" />
                详细信息
              </el-button>
            </div>
          </div>

          <!-- 课程轨道 -->
          <div class="lessons-track">
            <div
              v-for="(lesson, lessonIndex) in stage.lessons"
              :key="lesson.id"
              class="lesson-node enhanced"
              :class="{
                'completed': lesson.completed,
                'current': lesson.current,
                'locked': lesson.locked
              }"
              @click="openEnhancedLessonDetail(lesson, stage)"
            >
              <div class="lesson-circle">
                <div class="lesson-inner">
                  <i v-if="lesson.completed" class="el-icon-check" />
                  <i v-else-if="lesson.current" class="el-icon-video-play" />
                  <i v-else class="el-icon-lock" />
                </div>
              </div>
              <div class="lesson-info">
                <div class="lesson-title">{{ lesson.title }}</div>
                <div class="lesson-meta">
                  <span class="lesson-duration">{{ lesson.duration }}</span>
                  <span class="lesson-type">{{ lesson.type }}</span>
                </div>
                <!-- 新增子主题数量 -->
                <div v-if="lesson.subTopics && lesson.subTopics.length" class="lesson-subtopics">
                  <i class="el-icon-menu" />
                  {{ lesson.subTopics.length }} 个子主题
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 增强版课程详情弹窗 -->
    <el-dialog
      :title="enhancedLessonDetail.title"
      :visible.sync="showEnhancedLessonDialog"
      width="900px"
      class="enhanced-lesson-dialog"
    >
      <div class="enhanced-lesson-content">
        <el-tabs v-model="lessonDetailTab" type="card">
          <!-- 基本信息标签页 -->
          <el-tab-pane label="📋 基本信息" name="basic">
            <div class="lesson-basic-info">
              <p class="lesson-description">{{ enhancedLessonDetail.description }}</p>
              <div class="lesson-details-grid">
                <div class="detail-item">
                  <strong>学习时长:</strong> {{ enhancedLessonDetail.duration }}
                </div>
                <div class="detail-item">
                  <strong>课程类型:</strong> {{ enhancedLessonDetail.type }}
                </div>
                <div class="detail-item">
                  <strong>难度等级:</strong>
                  <el-rate :value="enhancedLessonDetail.difficulty || 3" disabled show-score />
                </div>
                <div class="detail-item">
                  <strong>学习进度:</strong>
                  <el-progress :percentage="enhancedLessonDetail.progress || 0" :stroke-width="8" />
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 子主题标签页 -->
          <el-tab-pane label="🔍 知识点详解" name="subtopics">
            <div class="lesson-subtopics-content">
              <div v-if="enhancedLessonDetail.subTopics && enhancedLessonDetail.subTopics.length">
                <div
                  v-for="(subtopic, index) in enhancedLessonDetail.subTopics"
                  :key="index"
                  class="subtopic-item"
                  :class="{ 'completed': subtopic.completed }"
                >
                  <div class="subtopic-header">
                    <h4>{{ subtopic.name }}</h4>
                    <el-tag
                      :type="subtopic.completed ? 'success' : 'info'"
                      size="mini"
                    >
                      {{ subtopic.completed ? '已掌握' : '待学习' }}
                    </el-tag>
                  </div>
                  <p>{{ subtopic.description }}</p>
                  <div class="subtopic-actions">
                    <el-button
                      size="mini"
                      type="primary"
                      :disabled="subtopic.completed"
                      @click="startSubtopicLearning(subtopic)"
                    >
                      {{ subtopic.completed ? '已完成' : '开始学习' }}
                    </el-button>
                  </div>
                </div>
              </div>
              <div v-else class="no-subtopics">
                <i class="el-icon-info" />
                <p>暂无详细知识点信息</p>
              </div>
            </div>
          </el-tab-pane>

          <!-- 学习资源标签页 -->
          <el-tab-pane label="📚 学习资源" name="resources">
            <div class="lesson-resources-content">
              <div class="resources-grid">
                <div
                  v-for="(resource, index) in enhancedLessonDetail.resources"
                  :key="index"
                  class="resource-item"
                >
                  <div class="resource-icon">
                    <i class="el-icon-document" />
                  </div>
                  <div class="resource-info">
                    <h5>{{ resource }}</h5>
                    <p>{{ getResourceDescription(resource) }}</p>
                  </div>
                  <div class="resource-actions">
                    <el-button size="mini" type="primary">查看</el-button>
                  </div>
                </div>
              </div>

              <!-- 外部链接 -->
              <div v-if="enhancedLessonDetail.links && Object.keys(enhancedLessonDetail.links).length" class="external-links">
                <h4>🔗 外部链接</h4>
                <div class="links-list">
                  <div
                    v-for="(url, linkType) in enhancedLessonDetail.links"
                    :key="linkType"
                    class="link-item"
                  >
                    <el-button
                      type="text"
                      class="external-link-btn"
                      @click="openExternalLink(url)"
                    >
                      <i :class="getLinkIcon(linkType)" />
                      {{ linkType }}
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <div slot="footer" class="enhanced-lesson-dialog-footer">
        <el-button @click="showEnhancedLessonDialog = false">关闭</el-button>
        <el-button
          v-if="!enhancedLessonDetail.completed && !enhancedLessonDetail.locked"
          type="primary"
          @click="startEnhancedLesson"
        >
          开始学习
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import * as d3 from 'd3'

// 引入数据转换器
import { MathPathConverter } from './MathPathConverter'

export default {
  name: 'EnhancedLearningPath',
  data() {
    return {
      // 视图模式
      viewMode: 'timeline', // timeline, graph, tree, progress

      // 数据状态
      isLoading: false,
      isAnalyzing: false,
      learningStages: [],
      learningStats: null,

      // 知识图谱相关
      selectedStageForGraph: 'all',
      currentGraphData: { nodes: [], links: [] },
      currentGraphStats: { nodes: 0, connections: 0, depth: 0 },

      // 树形视图相关
      treeData: [],
      treeProps: {
        children: 'children',
        label: 'name'
      },

      // 增强版课程详情
      showEnhancedLessonDialog: false,
      enhancedLessonDetail: {},
      lessonDetailTab: 'basic',

      // 进度统计
      stageStatistics: []
    }
  },

  mounted() {
    this.loadMathPath()
  },

  methods: {
    // 加载高数路径数据
    async loadMathPath() {
      this.isLoading = true
      this.isAnalyzing = true

      try {
        // 模拟加载JSON数据（实际使用时替换为真实的API调用）
        const mathData = await this.loadMathJsonData()

        // 转换数据
        const converter = new MathPathConverter()
        this.learningStages = converter.convertJsonToStages(mathData)
        this.learningStats = converter.generateLearningStats(this.learningStages)

        // 生成其他视图数据
        this.generateTreeData()
        this.generateStageStatistics()
        this.updateGraphData()

        this.$message.success('🎉 高数学习路径加载成功！')
      } catch (error) {
        console.error('加载高数路径失败:', error)
        this.$message.error('加载学习路径失败，请重试')
      } finally {
        this.isLoading = false
        this.isAnalyzing = false
      }
    },

    // 模拟加载JSON数据（替换为实际的数据）
    async loadMathJsonData() {
      // 这里使用你提供的JSON数据
      // 实际使用时，你需要将完整的JSON数据放在这里或通过API获取
      return {
        children: [
          {
            name: '考研数学',
            children: [
              // 你的JSON数据内容
            ]
          }
        ]
      }
    },

    // 视图模式切换
    onViewModeChange(newMode) {
      this.viewMode = newMode
      if (newMode === 'graph') {
        this.$nextTick(() => {
          this.renderKnowledgeGraph()
        })
      } else if (newMode === 'progress') {
        this.$nextTick(() => {
          this.renderProgressCharts()
        })
      }
    },

    // 更新图谱数据
    updateGraphData() {
      if (this.selectedStageForGraph === 'all') {
        // 显示所有阶段的合并图谱
        this.currentGraphData = this.mergeAllGraphData()
      } else {
        // 显示特定阶段的图谱
        const stageIndex = parseInt(this.selectedStageForGraph)
        const stage = this.learningStages[stageIndex]
        if (stage && stage.knowledgeGraph) {
          this.currentGraphData = stage.knowledgeGraph
        }
      }

      this.updateGraphStats()
      this.renderKnowledgeGraph()
    },

    // 合并所有图谱数据
    mergeAllGraphData() {
      const allNodes = []
      const allLinks = []

      this.learningStages.forEach((stage, index) => {
        if (stage.knowledgeGraph) {
          // 添加节点（避免重复）
          stage.knowledgeGraph.nodes.forEach(node => {
            const nodeId = `stage${index}_${node.id}`
            if (!allNodes.find(n => n.id === nodeId)) {
              allNodes.push({
                ...node,
                id: nodeId,
                stageIndex: index
              })
            }
          })

          // 添加连接
          stage.knowledgeGraph.links.forEach(link => {
            allLinks.push({
              source: `stage${index}_${link.source}`,
              target: `stage${index}_${link.target}`,
              type: link.type
            })
          })
        }
      })

      return { nodes: allNodes, links: allLinks }
    },

    // 渲染知识图谱
    renderKnowledgeGraph() {
      if (!this.currentGraphData.nodes.length) return

      const container = this.$refs.knowledgeGraph
      if (!container) return

      // 清空容器
      d3.select(container).selectAll('*').remove()

      const width = 800
      const height = 600

      const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)
        .style('border', '1px solid #ddd')
        .style('border-radius', '8px')
        .style('background', '#fafafa')

      // 创建力导向布局
      const simulation = d3.forceSimulation(this.currentGraphData.nodes)
        .force('link', d3.forceLink(this.currentGraphData.links).id(d => d.id).distance(100))
        .force('charge', d3.forceManyBody().strength(-300))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(d => d.size + 10))

      // 绘制连接线
      const link = svg.append('g')
        .selectAll('line')
        .data(this.currentGraphData.links)
        .enter().append('line')
        .attr('stroke', '#999')
        .attr('stroke-opacity', 0.6)
        .attr('stroke-width', 2)

      // 绘制节点
      const node = svg.append('g')
        .selectAll('g')
        .data(this.currentGraphData.nodes)
        .enter().append('g')
        .attr('class', 'node')
        .style('cursor', 'pointer')
        .on('click', (event, d) => {
          this.onGraphNodeClick(d)
        })
        .call(d3.drag()
          .on('start', dragstarted)
          .on('drag', dragged)
          .on('end', dragended))

      // 节点圆形
      node.append('circle')
        .attr('r', d => d.size)
        .attr('fill', d => this.getNodeColor(d))
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)

      // 节点标签
      node.append('text')
        .text(d => d.name.length > 10 ? d.name.substring(0, 10) + '...' : d.name)
        .attr('x', 0)
        .attr('y', 5)
        .attr('text-anchor', 'middle')
        .attr('font-size', '12px')
        .attr('fill', '#333')

      // 更新位置
      simulation.on('tick', () => {
        link
          .attr('x1', d => d.source.x)
          .attr('y1', d => d.source.y)
          .attr('x2', d => d.target.x)
          .attr('y2', d => d.target.y)

        node
          .attr('transform', d => `translate(${d.x},${d.y})`)
      })

      // 拖拽函数
      function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart()
        d.fx = d.x
        d.fy = d.y
      }

      function dragged(event, d) {
        d.fx = event.x
        d.fy = event.y
      }

      function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0)
        d.fx = null
        d.fy = null
      }
    },

    // 获取节点颜色
    getNodeColor(d) {
      switch (d.type) {
        case 'root': return '#667eea'
        case 'chapter': return '#4ecdc4'
        case 'topic': return '#45b7d1'
        default: return '#96ceb4'
      }
    },

    // 图谱节点点击事件
    onGraphNodeClick(node) {
      this.$message({
        message: `点击了节点: ${node.name}`,
        type: 'info'
      })

      // 可以在这里添加更多交互逻辑
      console.log('Selected node:', node)
    },

    // 更新图谱统计
    updateGraphStats() {
      this.currentGraphStats = {
        nodes: this.currentGraphData.nodes.length,
        connections: this.currentGraphData.links.length,
        depth: this.calculateGraphDepth()
      }
    },

    // 计算图谱深度
    calculateGraphDepth() {
      const levels = this.currentGraphData.nodes.map(n => n.level || 0)
      return Math.max(...levels, 0)
    },

    // 生成树形数据
    generateTreeData() {
      // 将learningStages转换为树形结构
      this.treeData = this.learningStages.map(stage => ({
        id: stage.id,
        name: stage.title,
        type: 'stage',
        completed: stage.completed,
        progress: stage.completed ? 100 : (stage.current ? 50 : 0),
        children: stage.lessons.map(lesson => ({
          id: lesson.id,
          name: lesson.title,
          type: 'lesson',
          completed: lesson.completed,
          progress: lesson.progress || 0,
          children: (lesson.subTopics || []).map(subtopic => ({
            id: `${lesson.id}_${subtopic.name}`,
            name: subtopic.name,
            type: 'subtopic',
            completed: subtopic.completed,
            progress: subtopic.completed ? 100 : 0,
            children: []
          }))
        }))
      }))
    },

    // 获取树节点图标
    getTreeNodeIcon(data) {
      switch (data.type) {
        case 'stage': return 'el-icon-folder'
        case 'lesson': return 'el-icon-document'
        case 'subtopic': return 'el-icon-paperclip'
        default: return 'el-icon-circle-check'
      }
    },

    // 树节点点击事件
    onTreeNodeClick(data) {
      console.log('Tree node clicked:', data)
      this.$message({
        message: `选择了: ${data.name}`,
        type: 'info'
      })
    },

    // 展开所有节点
    expandAllNodes() {
      this.$refs.knowledgeTree.filter()
    },

    // 收起所有节点
    collapseAllNodes() {
      const tree = this.$refs.knowledgeTree
      const allNodes = tree.store.nodesMap
      for (const node in allNodes) {
        allNodes[node].expanded = false
      }
    },

    // 生成阶段统计
    generateStageStatistics() {
      this.stageStatistics = this.learningStages.map(stage => {
        const totalLessons = stage.lessons.length
        const completedLessons = stage.lessons.filter(l => l.completed).length
        const progressPercent = totalLessons > 0 ? Math.round((completedLessons / totalLessons) * 100) : 0

        return {
          title: stage.title,
          totalLessons,
          completedLessons,
          progressPercent,
          estimatedTime: this.calculateEstimatedTime(stage),
          difficulty: this.calculateStageDifficulty(stage)
        }
      })
    },

    // 计算预计学时
    calculateEstimatedTime(stage) {
      const totalMinutes = stage.lessons.reduce((sum, lesson) => {
        const duration = lesson.duration || '2小时'
        const match = duration.match(/(\d+)/)
        return sum + (match ? parseInt(match[1]) * 60 : 120)
      }, 0)

      const hours = Math.round(totalMinutes / 60)
      return `${hours} 小时`
    },

    // 计算阶段难度
    calculateStageDifficulty(stage) {
      const difficulties = stage.lessons.map(l => l.difficulty || 3)
      const average = difficulties.reduce((sum, d) => sum + d, 0) / difficulties.length
      return Math.round(average)
    },

    // 渲染进度图表
    renderProgressCharts() {
      this.renderStageProgressChart()
      this.renderKnowledgeDistributionChart()
    },

    // 渲染阶段进度图表
    renderStageProgressChart() {
      const container = this.$refs.stageProgressChart
      if (!container) return

      // 使用 ECharts 或其他图表库渲染进度图表
      // 这里简化处理，实际使用时可以集成 ECharts
      container.innerHTML = '<div style="height: 200px; display: flex; align-items: center; justify-content: center; color: #999;">进度图表占位</div>'
    },

    // 渲染知识分布图表
    renderKnowledgeDistributionChart() {
      const container = this.$refs.knowledgeDistributionChart
      if (!container) return

      container.innerHTML = '<div style="height: 200px; display: flex; align-items: center; justify-content: center; color: #999;">分布图表占位</div>'
    },

    // 查看阶段图谱
    viewStageGraph(stage) {
      this.selectedStageForGraph = this.learningStages.indexOf(stage).toString()
      this.viewMode = 'graph'
      this.$nextTick(() => {
        this.updateGraphData()
      })
    },

    // 查看阶段详情
    viewStageDetails(stage) {
      this.$message({
        message: `查看 ${stage.title} 的详细信息`,
        type: 'info'
      })
      // 可以打开一个详情弹窗
    },

    // 打开增强版课程详情
    openEnhancedLessonDetail(lesson, stage) {
      this.enhancedLessonDetail = {
        ...lesson,
        stageName: stage.title
      }
      this.lessonDetailTab = 'basic'
      this.showEnhancedLessonDialog = true
    },

    // 获取资源描述
    getResourceDescription(resource) {
      const descriptions = {
        '理论讲解': '详细的理论知识讲解',
        '练习题集': '配套练习题目和解答',
        '应用案例': '实际应用案例分析',
        '在线答疑': '在线讨论和答疑社区'
      }

      for (const key in descriptions) {
        if (resource.includes(key)) {
          return descriptions[key]
        }
      }
      return '相关学习资源'
    },

    // 获取链接图标
    getLinkIcon(linkType) {
      const icons = {
        '图文链接': 'el-icon-document',
        '视频链接': 'el-icon-video-play',
        '练习链接': 'el-icon-edit',
        '参考链接': 'el-icon-link'
      }
      return icons[linkType] || 'el-icon-link'
    },

    // 打开外部链接
    openExternalLink(url) {
      window.open(url, '_blank')
    },

    // 开始子主题学习
    startSubtopicLearning(subtopic) {
      this.$message({
        message: `开始学习: ${subtopic.name}`,
        type: 'success'
      })

      // 标记为已完成（示例）
      subtopic.completed = true
    },

    // 开始增强版课程学习
    startEnhancedLesson() {
      this.$message.success('开始学习课程！')
      this.showEnhancedLessonDialog = false

      // 可以跳转到具体的学习页面或开始学习流程
    },

    // 导出图谱
    exportGraph() {
      this.$message({
        message: '图谱导出功能开发中...',
        type: 'info'
      })
    }
  }
}
</script>

<style lang="scss" scoped>
// 保持原有的基础样式，增加新的组件样式

.learning-path-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;

  // 页面头部增强
  .page-header {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 30px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .header-content {
      flex: 1;

      .header-stats {
        display: flex;
        gap: 30px;
        margin-top: 20px;

        .stat-item {
          text-align: center;

          .stat-number {
            display: block;
            font-size: 24px;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 4px;
          }

          .stat-label {
            font-size: 14px;
            color: #666;
          }
        }
      }
    }
  }

  // 视图控制
  .view-controls {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 30px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

    .controls-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 15px;

      h3 {
        margin: 0;
        color: #333;
        font-size: 18px;
      }
    }
  }

  // 知识图谱视图
  .graph-view-section {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .graph-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;

      h3 {
        margin: 0;
        color: #333;
        font-size: 20px;
      }

      .graph-controls {
        display: flex;
        gap: 10px;
        align-items: center;
      }
    }

    .knowledge-graph-wrapper {
      margin-bottom: 20px;
      display: flex;
      justify-content: center;

      #knowledge-graph {
        width: 100%;
        max-width: 800px;
        height: 600px;
      }
    }

    .graph-stats {
      display: flex;
      justify-content: center;
      gap: 30px;

      .stat-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        min-width: 120px;

        .stat-value {
          font-size: 28px;
          font-weight: bold;
          color: #667eea;
          margin-bottom: 5px;
        }

        .stat-label {
          font-size: 14px;
          color: #666;
        }
      }
    }
  }

  // 树形视图
  .tree-view-section {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .tree-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;

      h3 {
        margin: 0;
        color: #333;
        font-size: 20px;
      }

      .tree-controls {
        display: flex;
        gap: 10px;
      }
    }

    .tree-container {
      background: #fafafa;
      border-radius: 12px;
      padding: 20px;
      max-height: 800px;
      overflow-y: auto;

      .tree-node {
        display: flex;
        align-items: center;
        gap: 8px;

        .tree-node-icon {
          color: #667eea;
        }

        .tree-node-label {
          flex: 1;
        }

        .tree-node-badge {
          color: #67C23A;
        }

        .tree-node-progress {
          font-size: 12px;
          color: #409EFF;
          background: #e6f7ff;
          padding: 2px 6px;
          border-radius: 4px;
        }
      }
    }
  }

  // 进度视图
  .progress-view-section {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .progress-header {
      margin-bottom: 30px;

      h3 {
        margin: 0;
        color: #333;
        font-size: 20px;
      }
    }

    .progress-charts {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 30px;
      margin-bottom: 40px;

      .chart-container {
        background: #fafafa;
        border-radius: 12px;
        padding: 20px;

        h4 {
          margin: 0 0 15px 0;
          color: #333;
          font-size: 16px;
        }
      }
    }

    .detailed-stats {
      h4 {
        margin: 0 0 20px 0;
        color: #333;
        font-size: 18px;
      }
    }
  }

  // 增强的课程节点
  .lesson-node.enhanced {
    position: relative;

    &:hover {
      transform: translateY(-8px);
      box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    }

    .lesson-subtopics {
      font-size: 11px;
      color: #888;
      margin-top: 4px;
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }

  // 阶段信息增强
  .knowledge-stats {
    display: flex;
    gap: 15px;
    margin-top: 10px;

    .knowledge-stat {
      font-size: 12px;
      color: #666;
      display: flex;
      align-items: center;
      gap: 4px;

      i {
        color: #667eea;
      }
    }
  }
}

// 增强版弹窗样式
::v-deep .enhanced-lesson-dialog {
  .el-dialog {
    border-radius: 16px;
    overflow: hidden;
  }

  .el-dialog__header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px 30px;
  }

  .enhanced-lesson-content {
    padding: 0;

    .el-tabs__header {
      margin: 0;
      background: #f8f9fa;
    }

    .el-tab-pane {
      padding: 20px;
    }

    // 基本信息样式
    .lesson-basic-info {
      .lesson-description {
        font-size: 16px;
        color: #666;
        line-height: 1.6;
        margin-bottom: 20px;
      }

      .lesson-details-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 15px;

        .detail-item {
          padding: 15px;
          background: #f8f9fa;
          border-radius: 8px;

          strong {
            color: #333;
            margin-right: 8px;
          }
        }
      }
    }

    // 子主题样式
    .subtopic-item {
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      padding: 15px;
      margin-bottom: 15px;
      transition: all 0.3s ease;

      &:hover {
        border-color: #667eea;
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
      }

      &.completed {
        background: #f0f9ff;
        border-color: #67C23A;
      }

      .subtopic-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;

        h4 {
          margin: 0;
          color: #333;
        }
      }

      p {
        color: #666;
        margin: 0 0 10px 0;
        line-height: 1.5;
      }

      .subtopic-actions {
        text-align: right;
      }
    }

    .no-subtopics {
      text-align: center;
      color: #999;
      padding: 40px;

      i {
        font-size: 24px;
        margin-bottom: 10px;
        display: block;
      }
    }

    // 资源样式
    .resources-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 15px;
      margin-bottom: 30px;

      .resource-item {
        border: 1px solid #e4e7ed;
        border-radius: 8px;
        padding: 15px;
        display: flex;
        align-items: center;
        gap: 12px;

        .resource-icon {
          width: 40px;
          height: 40px;
          background: #667eea;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }

        .resource-info {
          flex: 1;

          h5 {
            margin: 0 0 5px 0;
            color: #333;
          }

          p {
            margin: 0;
            font-size: 12px;
            color: #666;
          }
        }
      }
    }

    .external-links {
      border-top: 1px solid #e4e7ed;
      padding-top: 20px;

      h4 {
        margin: 0 0 15px 0;
        color: #333;
      }

      .links-list {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;

        .external-link-btn {
          border: 1px solid #667eea;
          border-radius: 6px;
          padding: 8px 12px;

          &:hover {
            background: #667eea;
            color: white;
          }
        }
      }
    }
  }
}

// 响应式适配
@media (max-width: 768px) {
  .learning-path-container {
    padding: 10px;

    .progress-charts {
      grid-template-columns: 1fr;
    }

    .lesson-details-grid {
      grid-template-columns: 1fr;
    }

    .resources-grid {
      grid-template-columns: 1fr;
    }
  }
}
</style>
