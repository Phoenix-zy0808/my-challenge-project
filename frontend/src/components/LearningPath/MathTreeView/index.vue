<!-- src/components/LearningPath/MathTreeView/index.vue -->
<template>
  <div class="math-tree-view">
    <!-- 控制面板 -->
    <div class="tree-controls">
      <div class="controls-left">
        <h4>🌳 知识结构树</h4>
        <div class="tree-stats">
          <span class="stat-item">
            <i class="el-icon-folder" />
            {{ stageCount }} 个章节
          </span>
          <span class="stat-item">
            <i class="el-icon-document" />
            {{ lessonCount }} 个课程
          </span>
          <span class="stat-item">
            <i class="el-icon-paperclip" />
            {{ subtopicCount }} 个知识点
          </span>
        </div>
      </div>
      <div class="controls-right">
        <el-button-group size="small">
          <el-button @click="expandAll">
            <i class="el-icon-plus" />
            展开全部
          </el-button>
          <el-button @click="collapseAll">
            <i class="el-icon-minus" />
            收起全部
          </el-button>
          <el-button @click="expandCompleted">
            <i class="el-icon-check" />
            展开已完成
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 搜索框 -->
    <div class="tree-search">
      <el-input
        v-model="searchText"
        placeholder="搜索知识点..."
        prefix-icon="el-icon-search"
        clearable
        @input="onSearch"
      />
    </div>

    <!-- 进度概览 -->
    <div class="progress-overview">
      <div class="progress-item">
        <span class="progress-label">整体进度</span>
        <el-progress
          :percentage="overallProgress"
          :stroke-width="8"
          :color="progressColors"
        />
      </div>
    </div>

    <!-- 树形结构 -->
    <div class="tree-container">
      <el-tree
        ref="knowledgeTree"
        :data="filteredTreeData"
        :props="treeProps"
        :expand-on-click-node="false"
        :default-expand-all="false"
        :filter-node-method="filterNode"
        node-key="id"
        @node-click="onNodeClick"
        @node-expand="onNodeExpand"
        @node-collapse="onNodeCollapse"
      >
        <span slot-scope="{ node, data }" class="tree-node">
          <!-- 节点图标 -->
          <span class="node-icon" :class="getNodeIconClass(data)">
            <i :class="getNodeIcon(data)" />
          </span>

          <!-- 节点标签 -->
          <span class="node-label" :class="{ 'completed': data.completed }">
            {{ node.label }}
          </span>

          <!-- 进度指示器 -->
          <span v-if="data.progress > 0" class="node-progress">
            {{ data.progress }}%
          </span>

          <!-- 状态徽章 -->
          <span class="node-badges">
            <el-tag
              v-if="data.completed"
              type="success"
              size="mini"
              class="status-badge"
            >
              已完成
            </el-tag>
            <el-tag
              v-else-if="data.current || data.progress > 0"
              type="primary"
              size="mini"
              class="status-badge"
            >
              进行中
            </el-tag>
            <el-tag
              v-else-if="data.locked"
              type="info"
              size="mini"
              class="status-badge"
            >
              未解锁
            </el-tag>
          </span>

          <!-- 操作按钮 -->
          <span class="node-actions">
            <el-button
              v-if="data.type === 'lesson'"
              type="text"
              size="mini"
              @click.stop="viewLessonDetail(data)"
            >
              <i class="el-icon-view" />
            </el-button>
            <el-button
              v-if="data.type === 'subtopic' && data.links"
              type="text"
              size="mini"
              @click.stop="openExternalLink(data.links)"
            >
              <i class="el-icon-link" />
            </el-button>
            <el-button
              v-if="!data.completed && !data.locked"
              type="text"
              size="mini"
              @click.stop="startLearning(data)"
            >
              <i class="el-icon-video-play" />
            </el-button>
          </span>
        </span>
      </el-tree>
    </div>

    <!-- 空状态 -->
    <div v-if="filteredTreeData.length === 0" class="empty-state">
      <i class="el-icon-search" />
      <p>没有找到匹配的知识点</p>
      <el-button size="small" @click="clearSearch">清除搜索</el-button>
    </div>

    <!-- 节点详情弹窗 -->
    <el-dialog
      :title="selectedNodeDetail.name"
      :visible.sync="showNodeDetail"
      width="500px"
      class="node-detail-dialog"
    >
      <div class="node-detail-content">
        <div v-if="selectedNodeDetail.description" class="detail-section">
          <h5>📝 描述</h5>
          <p>{{ selectedNodeDetail.description }}</p>
        </div>

        <div class="detail-section">
          <h5>ℹ️ 基本信息</h5>
          <div class="info-grid">
            <div class="info-item">
              <strong>类型:</strong> {{ getNodeTypeText(selectedNodeDetail.type) }}
            </div>
            <div class="info-item">
              <strong>状态:</strong>
              <el-tag
                :type="selectedNodeDetail.completed ? 'success' : 'primary'"
                size="mini"
              >
                {{ selectedNodeDetail.completed ? '已完成' : '未完成' }}
              </el-tag>
            </div>
            <div v-if="selectedNodeDetail.progress > 0" class="info-item">
              <strong>进度:</strong> {{ selectedNodeDetail.progress }}%
            </div>
            <div v-if="selectedNodeDetail.duration" class="info-item">
              <strong>预计时长:</strong> {{ selectedNodeDetail.duration }}
            </div>
          </div>
        </div>

        <div v-if="selectedNodeDetail.children && selectedNodeDetail.children.length" class="detail-section">
          <h5>📋 子内容 ({{ selectedNodeDetail.children.length }})</h5>
          <div class="children-list">
            <div
              v-for="child in selectedNodeDetail.children.slice(0, 5)"
              :key="child.id"
              class="child-item"
            >
              <i :class="getNodeIcon(child)" />
              <span>{{ child.name }}</span>
              <el-tag v-if="child.completed" type="success" size="mini">✓</el-tag>
            </div>
            <div v-if="selectedNodeDetail.children.length > 5" class="more-children">
              还有 {{ selectedNodeDetail.children.length - 5 }} 个子项...
            </div>
          </div>
        </div>
      </div>

      <div slot="footer" class="dialog-footer">
        <el-button @click="showNodeDetail = false">关闭</el-button>
        <el-button
          v-if="!selectedNodeDetail.completed && !selectedNodeDetail.locked"
          type="primary"
          @click="startLearning(selectedNodeDetail)"
        >
          开始学习
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
export default {
  name: 'MathTreeView',
  props: {
    data: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      searchText: '',
      filteredTreeData: [],
      expandedKeys: [],
      treeProps: {
        children: 'children',
        label: 'name'
      },
      showNodeDetail: false,
      selectedNodeDetail: {},
      progressColors: [
        { color: '#f56565', percentage: 20 },
        { color: '#ed8936', percentage: 40 },
        { color: '#ecc94b', percentage: 60 },
        { color: '#48bb78', percentage: 80 },
        { color: '#38b2ac', percentage: 100 }
      ]
    }
  },
  computed: {
    // 统计信息
    stageCount() {
      return this.data.filter(item => item.type === 'stage').length
    },

    lessonCount() {
      let count = 0
      this.data.forEach(stage => {
        if (stage.children) {
          count += stage.children.filter(item => item.type === 'lesson').length
        }
      })
      return count
    },

    subtopicCount() {
      let count = 0
      this.data.forEach(stage => {
        if (stage.children) {
          stage.children.forEach(lesson => {
            if (lesson.children) {
              count += lesson.children.filter(item => item.type === 'subtopic').length
            }
          })
        }
      })
      return count
    },

    // 整体进度
    overallProgress() {
      const allNodes = this.getAllNodes(this.data)
      const completedNodes = allNodes.filter(node => node.completed)
      return allNodes.length > 0 ? Math.round((completedNodes.length / allNodes.length) * 100) : 0
    }
  },
  watch: {
    data: {
      handler() {
        this.filteredTreeData = [...this.data]
      },
      immediate: true,
      deep: true
    }
  },
  methods: {
    // 获取节点图标
    getNodeIcon(data) {
      const icons = {
        'stage': 'el-icon-folder-opened',
        'lesson': 'el-icon-document',
        'subtopic': 'el-icon-paperclip'
      }
      return icons[data.type] || 'el-icon-circle-check'
    },

    // 获取节点图标样式类
    getNodeIconClass(data) {
      return {
        'stage-icon': data.type === 'stage',
        'lesson-icon': data.type === 'lesson',
        'subtopic-icon': data.type === 'subtopic',
        'completed': data.completed,
        'current': data.current || data.progress > 0,
        'locked': data.locked
      }
    },

    // 获取节点类型文本
    getNodeTypeText(type) {
      const typeTexts = {
        'stage': '学习阶段',
        'lesson': '课程',
        'subtopic': '知识点'
      }
      return typeTexts[type] || '未知类型'
    },

    // 节点点击事件
    onNodeClick(data, node, element) {
      this.$emit('node-click', data, node)

      // 如果是课程或知识点，显示详情
      if (data.type === 'lesson' || data.type === 'subtopic') {
        this.selectedNodeDetail = data
        this.showNodeDetail = true
      }
    },

    // 节点展开事件
    onNodeExpand(data, node, element) {
      if (!this.expandedKeys.includes(data.id)) {
        this.expandedKeys.push(data.id)
      }
    },

    // 节点收起事件
    onNodeCollapse(data, node, element) {
      const index = this.expandedKeys.indexOf(data.id)
      if (index > -1) {
        this.expandedKeys.splice(index, 1)
      }
    },

    // 展开全部
    expandAll() {
      const allKeys = this.getAllNodeKeys(this.data)
      this.$refs.knowledgeTree.setExpandedKeys(allKeys)
      this.expandedKeys = [...allKeys]
    },

    // 收起全部
    collapseAll() {
      this.$refs.knowledgeTree.setExpandedKeys([])
      this.expandedKeys = []
    },

    // 展开已完成的节点
    expandCompleted() {
      const completedKeys = this.getCompletedNodeKeys(this.data)
      this.$refs.knowledgeTree.setExpandedKeys(completedKeys)
      this.expandedKeys = [...completedKeys]
    },

    // 搜索功能
    onSearch() {
      this.$refs.knowledgeTree.filter(this.searchText)
    },

    // 过滤节点
    filterNode(value, data) {
      if (!value) return true
      const searchValue = value.toLowerCase()
      return data.name.toLowerCase().includes(searchValue) ||
             (data.description && data.description.toLowerCase().includes(searchValue))
    },

    // 清除搜索
    clearSearch() {
      this.searchText = ''
      this.$refs.knowledgeTree.filter('')
    },

    // 查看课程详情
    viewLessonDetail(data) {
      this.$emit('view-lesson-detail', data)
    },

    // 打开外部链接
    openExternalLink(links) {
      if (typeof links === 'string') {
        window.open(links, '_blank')
      } else if (typeof links === 'object') {
        // 打开第一个链接
        const firstLink = Object.values(links)[0]
        if (firstLink) {
          window.open(firstLink, '_blank')
        }
      }
    },

    // 开始学习
    startLearning(data) {
      this.$emit('start-learning', data)
      this.$message.success(`开始学习：${data.name}`)

      // 可以在这里添加学习进度的逻辑
      // 例如标记为进行中状态
      this.$set(data, 'current', true)
      if (!data.progress) {
        this.$set(data, 'progress', 10)
      }
    },

    // 获取所有节点
    getAllNodes(nodes) {
      let allNodes = []
      nodes.forEach(node => {
        allNodes.push(node)
        if (node.children && node.children.length > 0) {
          allNodes = allNodes.concat(this.getAllNodes(node.children))
        }
      })
      return allNodes
    },

    // 获取所有节点的key
    getAllNodeKeys(nodes) {
      let keys = []
      nodes.forEach(node => {
        keys.push(node.id)
        if (node.children && node.children.length > 0) {
          keys = keys.concat(this.getAllNodeKeys(node.children))
        }
      })
      return keys
    },

    // 获取已完成节点的key
    getCompletedNodeKeys(nodes) {
      let keys = []
      nodes.forEach(node => {
        if (node.completed || node.progress > 0) {
          keys.push(node.id)
        }
        if (node.children && node.children.length > 0) {
          keys = keys.concat(this.getCompletedNodeKeys(node.children))
        }
      })
      return keys
    }
  }
}
</script>

<style lang="scss" scoped>
.math-tree-view {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

  .tree-controls {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px;
    background: #f8f9fa;
    border-bottom: 1px solid #e9ecef;

    .controls-left {
      h4 {
        margin: 0 0 8px 0;
        color: #333;
        font-size: 18px;
      }

      .tree-stats {
        display: flex;
        gap: 20px;

        .stat-item {
          display: flex;
          align-items: center;
          gap: 5px;
          font-size: 14px;
          color: #666;

          i {
            color: #667eea;
          }
        }
      }
    }
  }

  .tree-search {
    padding: 15px 20px;
    background: #fff;
    border-bottom: 1px solid #f0f0f0;
  }

  .progress-overview {
    padding: 15px 20px;
    background: #f8f9fa;
    border-bottom: 1px solid #e9ecef;

    .progress-item {
      .progress-label {
        display: block;
        margin-bottom: 8px;
        font-size: 14px;
        color: #666;
        font-weight: 500;
      }
    }
  }

  .tree-container {
    padding: 20px;
    max-height: 600px;
    overflow-y: auto;

    ::v-deep .el-tree {
      .el-tree-node__content {
        height: auto;
        padding: 8px 0;

        &:hover {
          background-color: #f5f7fa;
        }
      }

      .el-tree-node__expand-icon {
        color: #667eea;
      }

      .tree-node {
        display: flex;
        align-items: center;
        gap: 8px;
        flex: 1;
        padding: 4px 0;

        .node-icon {
          width: 24px;
          height: 24px;
          display: flex;
          align-items: center;
          justify-content: center;
          border-radius: 4px;
          font-size: 14px;

          &.stage-icon {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;

            &.completed {
              background: linear-gradient(45deg, #67C23A, #85CE61);
            }
          }

          &.lesson-icon {
            background: #e6f7ff;
            color: #1890ff;

            &.completed {
              background: #f6ffed;
              color: #52c41a;
            }

            &.current {
              background: #fff7e6;
              color: #fa8c16;
            }

            &.locked {
              background: #f5f5f5;
              color: #d9d9d9;
            }
          }

          &.subtopic-icon {
            background: #f0f5ff;
            color: #597ef7;

            &.completed {
              background: #f6ffed;
              color: #52c41a;
            }

            &.locked {
              background: #f5f5f5;
              color: #d9d9d9;
            }
          }
        }

        .node-label {
          flex: 1;
          font-size: 14px;
          color: #333;
          line-height: 1.4;

          &.completed {
            color: #52c41a;
            text-decoration: line-through;
          }
        }

        .node-progress {
          font-size: 12px;
          color: #1890ff;
          background: #e6f7ff;
          padding: 2px 6px;
          border-radius: 10px;
          font-weight: 500;
        }

        .node-badges {
          display: flex;
          gap: 4px;

          .status-badge {
            font-size: 11px;
            height: 20px;
            line-height: 18px;
          }
        }

        .node-actions {
          display: flex;
          gap: 2px;
          opacity: 0;
          transition: opacity 0.3s ease;

          .el-button {
            padding: 4px;
            font-size: 12px;
          }
        }

        &:hover .node-actions {
          opacity: 1;
        }
      }
    }
  }

  .empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #999;

    i {
      font-size: 48px;
      margin-bottom: 16px;
      display: block;
    }

    p {
      margin: 0 0 16px 0;
      font-size: 16px;
    }
  }
}

// 节点详情弹窗样式
::v-deep .node-detail-dialog {
  .el-dialog__header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px 30px;

    .el-dialog__title {
      color: white;
      font-weight: 600;
    }

    .el-dialog__close {
      color: white;

      &:hover {
        color: #FFD700;
      }
    }
  }

  .node-detail-content {
    .detail-section {
      margin-bottom: 20px;

      h5 {
        margin: 0 0 10px 0;
        color: #333;
        font-size: 14px;
        font-weight: 600;
      }

      p {
        margin: 0;
        color: #666;
        line-height: 1.6;
      }

      .info-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;

        .info-item {
          font-size: 13px;
          color: #666;

          strong {
            color: #333;
          }
        }
      }

      .children-list {
        .child-item {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 6px 0;
          font-size: 13px;
          color: #666;

          i {
            color: #667eea;
          }
        }

        .more-children {
          font-size: 12px;
          color: #999;
          font-style: italic;
          margin-top: 5px;
        }
      }
    }
  }
}
</style>
