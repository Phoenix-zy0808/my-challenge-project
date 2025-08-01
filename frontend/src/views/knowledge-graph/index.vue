<template>
  <div class="app-container knowledge-graph-page">
    <h2 class="page-title">知识图谱：数据分析师核心技能</h2>
    <div ref="chart" style="width: 100%; height: 70vh;" />
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'KnowledgeGraph',
  data() {
    return {
      // 模拟从Neo4j获取的知识图谱数据
      graphData: {
        nodes: [
          { id: '1', name: '数据分析师', category: 0, symbolSize: 80 },
          { id: '2', name: '数学基础', category: 1, symbolSize: 60 },
          { id: '3', name: '统计学', category: 1, symbolSize: 60 },
          { id: '4', name: '编程能力', category: 2, symbolSize: 60 },
          { id: '5', name: '数据可视化', category: 3, symbolSize: 60 },
          { id: '6', name: '高等数学', category: 1 },
          { id: '7', name: '线性代数', category: 1 },
          { id: '8', name: '概率论', category: 1 },
          { id: '9', name: 'SQL', category: 2 },
          { id: '10', name: 'Python', category: 2 },
          { id: '11', name: 'ECharts', category: 3 },
          { id: '12', name: 'Tableau', category: 3 }
        ],
        links: [
          { source: '1', target: '2' },
          { source: '1', target: '3' },
          { source: '1', target: '4' },
          { source: '1', target: '5' },
          { source: '2', target: '6' },
          { source: '2', target: '7' },
          { source: '2', target: '8' },
          { source: '4', target: '9' },
          { source: '4', target: '10' },
          { source: '5', target: '11' },
          { source: '5', target: '12' }
        ],
        categories: [
          { name: '核心职业' },
          { name: '理论基础' },
          { name: '编程与工具' },
          { name: '表达与可视化' }
        ]
      }
    }
  },
  mounted() {
    // 使用 this.$nextTick 确保DOM元素已经渲染完成
    this.$nextTick(() => {
      this.initChart()
    })
  },
  methods: {
    initChart() {
      const chart = echarts.init(this.$refs.chart)
      const option = {
        title: {
          text: '可交互知识图谱',
          subtext: 'Default layout',
          top: 'bottom',
          left: 'right'
        },
        tooltip: {},
        legend: {
          data: this.graphData.categories.map(c => c.name)
        },
        series: [
          {
            name: '知识图谱',
            type: 'graph',
            layout: 'force', // 使用力引导布局，会自动散开节点
            data: this.graphData.nodes,
            links: this.graphData.links,
            categories: this.graphData.categories,
            roam: true, // 开启鼠标缩放和平移
            label: {
              show: true,
              position: 'right',
              formatter: '{b}'
            },
            lineStyle: {
              color: 'source',
              curveness: 0.3
            },
            emphasis: {
              focus: 'adjacency',
              lineStyle: {
                width: 10
              }
            },
            force: { // 力引导布局的参数
              repulsion: 100,
              edgeLength: 50
            }
          }
        ]
      }
      chart.setOption(option)
    }
  }
}
</script>

<style lang="scss" scoped>
.knowledge-graph-page {
  padding: 20px;
}
.page-title {
  font-size: 24px;
  font-weight: 500;
  margin-bottom: 20px;
}
</style>
