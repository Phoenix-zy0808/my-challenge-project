<!-- src/components/LearningPath/KnowledgeGraph/index.vue -->
<template>
  <div class="knowledge-graph">
    <!-- 控制面板 -->
    <div class="graph-controls">
      <div class="controls-left">
        <h4>🧠 知识图谱</h4>
        <div class="graph-stats">
          <span class="stat-item">
            <i class="el-icon-collection" />
            {{ data.nodes ? data.nodes.length : 0 }} 个节点
          </span>
          <span class="stat-item">
            <i class="el-icon-connection" />
            {{ data.links ? data.links.length : 0 }} 个连接
          </span>
        </div>
      </div>
      <div class="controls-right">
        <el-button-group size="small">
          <el-button @click="resetView">
            <i class="el-icon-refresh-left" />
            重置视图
          </el-button>
          <el-button @click="centerGraph">
            <i class="el-icon-aim" />
            居中显示
          </el-button>
          <el-button @click="exportGraph">
            <i class="el-icon-camera" />
            导出图片
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 图谱容器 -->
    <div ref="graphContainer" class="graph-container">
      <svg ref="svg" class="graph-svg" />
    </div>

    <!-- 图例 -->
    <div class="graph-legend">
      <h5>图例</h5>
      <div class="legend-items">
        <div class="legend-item">
          <div class="legend-color root-color" />
          <span>章节根节点</span>
        </div>
        <div class="legend-item">
          <div class="legend-color chapter-color" />
          <span>主要知识点</span>
        </div>
        <div class="legend-item">
          <div class="legend-color topic-color" />
          <span>具体概念</span>
        </div>
      </div>
    </div>

    <!-- 节点详情面板 -->
    <div v-if="selectedNode" class="node-detail-panel">
      <div class="panel-header">
        <h4>{{ selectedNode.fullName || selectedNode.name }}</h4>
        <el-button size="mini" type="text" @click="selectedNode = null">
          <i class="el-icon-close" />
        </el-button>
      </div>
      <div class="panel-content">
        <p v-if="selectedNode.description">{{ selectedNode.description }}</p>
        <div class="node-info">
          <div class="info-item">
            <strong>类型:</strong> {{ getNodeTypeText(selectedNode.type) }}
          </div>
          <div class="info-item">
            <strong>层级:</strong> {{ selectedNode.level }}
          </div>
        </div>
        <div v-if="selectedNode.links && Object.keys(selectedNode.links).length" class="node-links">
          <strong>相关链接:</strong>
          <div class="links-list">
            <el-button
              v-for="(url, type) in selectedNode.links"
              :key="type"
              size="mini"
              type="text"
              @click="openLink(url)"
            >
              <i :class="getLinkIcon(type)" />
              {{ type }}
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as d3 from 'd3'

export default {
  name: 'KnowledgeGraph',
  props: {
    data: {
      type: Object,
      default: () => ({ nodes: [], links: [] })
    },
    width: {
      type: Number,
      default: 800
    },
    height: {
      type: Number,
      default: 600
    }
  },
  data() {
    return {
      selectedNode: null,
      simulation: null,
      svg: null,
      zoom: null
    }
  },
  watch: {
    data: {
      handler() {
        this.renderGraph()
      },
      deep: true
    }
  },
  mounted() {
    this.initGraph()
    this.renderGraph()
  },
  beforeDestroy() {
    if (this.simulation) {
      this.simulation.stop()
    }
  },
  methods: {
    initGraph() {
      const container = this.$refs.graphContainer
      const svg = d3.select(this.$refs.svg)

      // 设置SVG尺寸
      svg.attr('width', this.width).attr('height', this.height)

      // 创建主要的容器组
      this.svg = svg.append('g').attr('class', 'main-group')

      // 添加缩放功能
      this.zoom = d3.zoom()
        .scaleExtent([0.1, 4])
        .on('zoom', (event) => {
          this.svg.attr('transform', event.transform)
        })

      svg.call(this.zoom)

      // 添加箭头标记
      svg.append('defs').append('marker')
        .attr('id', 'arrowhead')
        .attr('viewBox', '-0 -5 10 10')
        .attr('refX', 13)
        .attr('refY', 0)
        .attr('orient', 'auto')
        .attr('markerWidth', 13)
        .attr('markerHeight', 13)
        .attr('xoverflow', 'visible')
        .append('svg:path')
        .attr('d', 'M 0,-5 L 10 ,0 L 0,5')
        .attr('fill', '#999')
        .style('stroke', 'none')
    },

    renderGraph() {
      if (!this.data.nodes || this.data.nodes.length === 0) return

      // 清空之前的内容
      this.svg.selectAll('*').remove()

      // 创建力导向模拟
      this.simulation = d3.forceSimulation(this.data.nodes)
        .force('link', d3.forceLink(this.data.links).id(d => d.id).distance(100))
        .force('charge', d3.forceManyBody().strength(-400))
        .force('center', d3.forceCenter(this.width / 2, this.height / 2))
        .force('collision', d3.forceCollide().radius(d => d.size + 10))

      // 绘制连接线
      const link = this.svg.append('g')
        .attr('class', 'links')
        .selectAll('line')
        .data(this.data.links)
        .enter().append('line')
        .attr('class', 'link')
        .attr('stroke', '#999')
        .attr('stroke-opacity', 0.6)
        .attr('stroke-width', 2)
        .attr('marker-end', 'url(#arrowhead)')

      // 绘制节点组
      const nodeGroup = this.svg.append('g')
        .attr('class', 'nodes')
        .selectAll('g')
        .data(this.data.nodes)
        .enter().append('g')
        .attr('class', 'node')
        .style('cursor', 'pointer')
        .on('click', (event, d) => {
          this.onNodeClick(d)
        })
        .on('mouseover', this.onNodeMouseOver)
        .on('mouseout', this.onNodeMouseOut)
        .call(this.createDragBehavior())

      // 添加节点圆形
      nodeGroup.append('circle')
        .attr('r', d => d.size)
        .attr('fill', d => this.getNodeColor(d))
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)
        .attr('class', 'node-circle')

      // 添加节点标签
      nodeGroup.append('text')
        .text(d => d.name)
        .attr('x', 0)
        .attr('y', 5)
        .attr('text-anchor', 'middle')
        .attr('font-size', d => Math.max(10, d.size / 3))
        .attr('font-weight', d => d.type === 'root' ? 'bold' : 'normal')
        .attr('fill', '#333')
        .attr('class', 'node-label')

      // 更新节点和连线位置
      this.simulation.on('tick', () => {
        link
          .attr('x1', d => d.source.x)
          .attr('y1', d => d.source.y)
          .attr('x2', d => d.target.x)
          .attr('y2', d => d.target.y)

        nodeGroup
          .attr('transform', d => `translate(${d.x},${d.y})`)
      })
    },

    createDragBehavior() {
      return d3.drag()
        .on('start', (event, d) => {
          if (!event.active) this.simulation.alphaTarget(0.3).restart()
          d.fx = d.x
          d.fy = d.y
        })
        .on('drag', (event, d) => {
          d.fx = event.x
          d.fy = event.y
        })
        .on('end', (event, d) => {
          if (!event.active) this.simulation.alphaTarget(0)
          d.fx = null
          d.fy = null
        })
    },

    getNodeColor(d) {
      const colors = {
        'root': '#667eea',
        'chapter': '#4ecdc4',
        'topic': '#45b7d1',
        'default': '#96ceb4'
      }
      return colors[d.type] || colors.default
    },

    getNodeTypeText(type) {
      const typeTexts = {
        'root': '章节根节点',
        'chapter': '主要知识点',
        'topic': '具体概念'
      }
      return typeTexts[type] || '未知类型'
    },

    getLinkIcon(linkType) {
      const icons = {
        '图文链接': 'el-icon-document',
        '视频链接': 'el-icon-video-play',
        '练习链接': 'el-icon-edit',
        '参考链接': 'el-icon-link'
      }
      return icons[linkType] || 'el-icon-link'
    },

    onNodeClick(node) {
      this.selectedNode = node
      this.$emit('node-click', node)

      // 高亮选中的节点
      this.highlightNode(node)
    },

    onNodeMouseOver(event, d) {
      d3.select(event.currentTarget)
        .select('.node-circle')
        .transition()
        .duration(200)
        .attr('stroke', '#ff6b6b')
        .attr('stroke-width', 3)
    },

    onNodeMouseOut(event, d) {
      if (this.selectedNode !== d) {
        d3.select(event.currentTarget)
          .select('.node-circle')
          .transition()
          .duration(200)
          .attr('stroke', '#fff')
          .attr('stroke-width', 2)
      }
    },

    highlightNode(selectedNode) {
      // 重置所有节点样式
      this.svg.selectAll('.node-circle')
        .attr('stroke', '#fff')
        .attr('stroke-width', 2)

      // 高亮选中节点
      this.svg.selectAll('.node')
        .filter(d => d.id === selectedNode.id)
        .select('.node-circle')
        .attr('stroke', '#ff6b6b')
        .attr('stroke-width', 3)
    },

    resetView() {
      const svg = d3.select(this.$refs.svg)
      svg.transition().duration(750).call(
        this.zoom.transform,
        d3.zoomIdentity
      )
    },

    centerGraph() {
      const bounds = this.svg.node().getBBox()
      const fullWidth = this.width
      const fullHeight = this.height
      const width = bounds.width
      const height = bounds.height
      const midX = bounds.x + width / 2
      const midY = bounds.y + height / 2

      if (width === 0 || height === 0) return

      const scale = Math.min(fullWidth / width, fullHeight / height) * 0.8
      const translate = [fullWidth / 2 - scale * midX, fullHeight / 2 - scale * midY]

      const svg = d3.select(this.$refs.svg)
      svg.transition().duration(750).call(
        this.zoom.transform,
        d3.zoomIdentity.translate(translate[0], translate[1]).scale(scale)
      )
    },

    exportGraph() {
      this.$message({
        message: '图谱导出功能开发中...',
        type: 'info'
      })
    },

    openLink(url) {
      window.open(url, '_blank')
    }
  }
}
</script>

<style lang="scss" scoped>
.knowledge-graph {
  position: relative;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

  .graph-controls {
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

      .graph-stats {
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

  .graph-container {
    position: relative;
    overflow: hidden;

    .graph-svg {
      display: block;
      background: #fafafa;
    }
  }

  .graph-legend {
    position: absolute;
    top: 80px;
    right: 20px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    padding: 15px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    min-width: 150px;

    h5 {
      margin: 0 0 10px 0;
      font-size: 14px;
      color: #333;
    }

    .legend-items {
      .legend-item {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
        font-size: 12px;
        color: #666;

        .legend-color {
          width: 12px;
          height: 12px;
          border-radius: 50%;

          &.root-color {
            background: #667eea;
          }

          &.chapter-color {
            background: #4ecdc4;
          }

          &.topic-color {
            background: #45b7d1;
          }
        }
      }
    }
  }

  .node-detail-panel {
    position: absolute;
    bottom: 20px;
    left: 20px;
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    max-width: 300px;
    min-width: 250px;

    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 15px;

      h4 {
        margin: 0;
        color: #333;
        font-size: 16px;
        line-height: 1.4;
      }
    }

    .panel-content {
      p {
        margin: 0 0 15px 0;
        font-size: 14px;
        color: #666;
        line-height: 1.5;
      }

      .node-info {
        margin-bottom: 15px;

        .info-item {
          margin-bottom: 5px;
          font-size: 13px;
          color: #666;

          strong {
            color: #333;
          }
        }
      }

      .node-links {
        strong {
          display: block;
          margin-bottom: 8px;
          font-size: 13px;
          color: #333;
        }

        .links-list {
          display: flex;
          flex-wrap: wrap;
          gap: 5px;
        }
      }
    }
  }
}

// 全局样式（用于D3创建的元素）
::v-deep .link {
  transition: stroke-opacity 0.3s ease;

  &:hover {
    stroke-opacity: 1;
    stroke-width: 3px;
  }
}

::v-deep .node {
  .node-circle {
    transition: all 0.3s ease;
  }

  .node-label {
    pointer-events: none;
    user-select: none;
  }

  &:hover .node-circle {
    filter: brightness(1.1);
  }
}
</style>
