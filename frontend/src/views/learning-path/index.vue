<template>
  <div class="app-container learning-path-page">
    <h2 class="page-title">我的学习路径：成为数据分析师</h2>
    <div ref="chart" style="width: 100%; height: 600px;" />
  </div>
</template>

<script>
import * as echarts from 'echarts'
// 引入ECharts的主题，可选，可以让图表更好看
require('echarts/theme/macarons')

export default {
  name: 'LearningPath',
  mounted() {
    this.initChart()
  },
  methods: {
    initChart() {
      // 基于准备好的dom，初始化echarts实例，使用macarons主题
      const chart = echarts.init(this.$refs.chart, 'macarons')

      // --- 图表的数据和配置从这里开始 ---

      // 在 src/views/learning-path/index.vue 的 <script> 中

      // 1. 定义节点数据
      const nodes = [
        // 第一阶段：基础知识
        { id: '1', name: '高等数学', x: 100, y: 300, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/blue-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#5470c6' }},
        { id: '2', name: '线性代数', x: 200, y: 400, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/red-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#ee6666' }},
        { id: '3', name: '概率论', x: 300, y: 300, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/yellow-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#fac858' }},

        // 第二阶段：分析方法
        { id: '4', name: '统计学基础', x: 500, y: 350, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/green-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#91cc75' }},
        { id: '5', name: '回归分析', x: 600, y: 250, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/red-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#ee6666' }},
        { id: '6', name: '多元分析', x: 700, y: 350, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/yellow-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#fac858' }},

        // 第三阶段：软件工具
        { id: '7', name: 'SQL', x: 900, y: 300, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/blue-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#5470c6' }},
        { id: '8', name: 'SPSS', x: 1000, y: 400, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/green-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#91cc75' }},
        { id: '9', name: 'MATLAB', x: 1100, y: 300, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/red-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#ee6666' }},

        // 第四阶段...
        { id: '10', name: 'Python', x: 1300, y: 350, symbol: 'image://https://gitee.com/gemini-pro/vue-materials/raw/master/cyan-mountain.png', symbolSize: [80, 80], itemStyle: { color: '#73c0de' }}
      ]

      // 2. 定义连线数据
      const links = [
        { source: '1', target: '2' },
        { source: '2', target: '3' },
        { source: '3', target: '4' },
        { source: '4', target: '5' },
        { source: '5', target: '6' },
        { source: '6', target: '7' },
        { source: '7', target: '8' },
        { source: '8', target: '9' },
        { source: '9', target: '10' }
      ]

      // 3. ECharts的配置项
      const option = {
        title: {
          text: '个性化学习路径',
          textStyle: {
            fontSize: 22,
            fontWeight: 'normal'
          }
        },
        tooltip: { // 鼠标悬停提示
          formatter: '{b}' // {b} 表示节点的name
        },
        animationDurationUpdate: 1500,
        animationEasingUpdate: 'quinticInOut',
        series: [
          {
            type: 'graph',
            layout: 'none', // 我们自己定义节点位置，所以不需要布局
            data: nodes,
            links: links,
            roam: true, // 开启鼠标缩放和平移
            label: {
              show: true,
              position: 'bottom',
              color: '#333',
              fontSize: 14,
              formatter: '{b}'
            },
            lineStyle: {
              color: '#aaa',
              width: 2,
              curveness: 0.1
            },
            emphasis: { // 鼠标悬停时的高亮样式
              focus: 'adjacency',
              lineStyle: {
                width: 4
              }
            }
          }
        ]
      }

      // 使用刚指定的配置项和数据显示图表。
      chart.setOption(option)
    }
  }
}
</script>

<style lang="scss" scoped>
.learning-path-page {
  padding: 20px;
}
.page-title {
  font-size: 24px;
  font-weight: 500;
  margin-bottom: 20px;
}
</style>
