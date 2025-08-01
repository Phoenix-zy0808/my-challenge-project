<template>
  <div class="app-container course-study-page">

    <div class="stage-section">
      <h2 class="stage-title">推荐先学习的课程 (第一阶段)</h2>
      <div class="courses-container">
        <div class="course-card math">
          <div class="card-header">
            <span class="course-title">高等数学</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 函数与极限</li>
            <li><span class="lesson-index">②</span> 导数与微分</li>
            <li><span class="lesson-index">③</span> 微分中值定理</li>
            <li><span class="lesson-index">④</span> 不定积分</li>
            <li><span class="lesson-index">⑤</span> 定积分及其应用</li>
            <li><span class="lesson-index">⑥</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>

        <div class="course-card linear-algebra">
          <div class="card-header">
            <span class="course-title">线性代数</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 行列式</li>
            <li><span class="lesson-index">②</span> 矩阵及其运算</li>
            <li><span class="lesson-index">③</span> 矩阵的初等变换</li>
            <li><span class="lesson-index">④</span> 向量组的线性相关性</li>
            <li><span class="lesson-index">⑤</span> 线性方程组的解的结构</li>
            <li><span class="lesson-index">⑥</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>
      </div>
    </div>

    <div class="stage-section">
      <h2 class="stage-title">第二阶段</h2>
      <div class="courses-container">
        <div class="course-card probability">
          <div class="card-header">
            <span class="course-title">概率论与数理统计</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 随机事件与概率</li>
            <li><span class="lesson-index">②</span> 随机变量及其分布</li>
            <li><span class="lesson-index">③</span> 多维随机变量及其分布</li>
            <li><span class="lesson-index">④</span> 随机变量的数字特征</li>
            <li><span class="lesson-index">⑤</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>

        <div class="course-card discrete-math">
          <div class="card-header">
            <span class="course-title">离散数学</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 集合论基础</li>
            <li><span class="lesson-index">②</span> 逻辑与证明</li>
            <li><span class="lesson-index">③</span> 图论</li>
            <li><span class="lesson-index">④</span> 组合数学</li>
            <li><span class="lesson-index">⑤</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>
      </div>
    </div>

    <div class="stage-section">
      <h2 class="stage-title">第三阶段</h2>
      <div class="courses-container">
        <div class="course-card data-structure">
          <div class="card-header">
            <span class="course-title">数据结构</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 线性表</li>
            <li><span class="lesson-index">②</span> 栈与队列</li>
            <li><span class="lesson-index">③</span> 树与二叉树</li>
            <li><span class="lesson-index">④</span> 图</li>
            <li><span class="lesson-index">⑤</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>

        <div class="course-card algorithm">
          <div class="card-header">
            <span class="course-title">算法基础</span>
            <el-button type="primary" size="mini" plain>开始学习</el-button>
          </div>
          <ul class="lesson-list">
            <li><span class="lesson-index">①</span> 排序算法</li>
            <li><span class="lesson-index">②</span> 查找算法</li>
            <li><span class="lesson-index">③</span> 递归与分治</li>
            <li><span class="lesson-index">④</span> 动态规划入门</li>
            <li><span class="lesson-index">⑤</span> ......</li>
          </ul>
          <div class="card-footer">
            <el-link type="primary">直接测试</el-link>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
// <script>部分保持不变
export default {
  name: 'CourseStudy',
  data() {
    return {}
  }
}
</script>

<style lang="scss" scoped>
// <style>部分有修改
.course-study-page {
  background-color: #f5f7fa;
}

.stage-section {
  margin-bottom: 40px;
}

.stage-title {
  font-size: 24px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 20px;
}

.courses-container {
  display: grid;
  // --- 2. 调整卡片大小 ---
  // 将最小宽度从380px增加到420px
  grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
  gap: 25px;
}

.course-card {
  padding: 20px 25px; // 增加左右内边距
  border-radius: 12px;
  border: 1px solid #e4e7ed;
  background-color: #ffffff;
  transition: all 0.3s ease;

  &:hover {
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    transform: translateY(-5px);
  }

  // --- 3. 为新增课程添加背景色 ---
  &.math { background-color: #eaf5ff; }
  &.linear-algebra { background-color: #f0eaff; }
  &.probability { background-color: #fff4e5; }
  &.discrete-math { background-color: #e5f9f4; }
  &.data-structure { background-color: #ffe6e6; }
  &.algorithm { background-color: #f5f5f5; }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.course-title {
  font-size: 20px;
  font-weight: bold;
}

.lesson-list {
  list-style: none;
  padding: 0;
  margin: 0;
  font-size: 15px;
  color: #606266;

  li {
    margin-bottom: 12px;
    display: flex;
    align-items: center;
  }
}

// --- 1. 美化序号 ---
.lesson-index {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  // 将原来的灰色背景改为半透明的主题色
  background-color: rgba(64, 158, 255, 0.1);
  // 将原来的灰色文字改为主题色
  color: #409EFF;
  margin-right: 12px;
  font-size: 12px;
  font-weight: bold;
}

.card-footer {
  margin-top: 20px;
  text-align: right;
}
</style>
