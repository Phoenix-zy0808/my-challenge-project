<template>
  <div class="app-container course-study-page">
    <!-- 页面头部信息 -->
    <div class="page-header">
      <div class="header-content">
        <div class="path-info">
          <i class="el-icon-position path-icon" />
          <div class="path-text">
            <h1>{{ currentPath.title }}</h1>
            <p>{{ currentPath.description }}</p>
          </div>
        </div>
        <div class="progress-info">
          <div class="progress-circle">
            <el-progress
              type="circle"
              :percentage="overallProgress"
              :width="80"
              :stroke-width="6"
              color="#409EFF"
            />
          </div>
          <div class="progress-text">
            <span class="progress-label">总体进度</span>
            <span class="completed-courses">{{ completedCourses }}/{{ totalCourses }} 门课程</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 课程阶段 -->
    <div
      v-for="(stage, stageIndex) in courseStages"
      :key="stageIndex"
      class="stage-section"
      :class="{ 'stage-locked': !stage.unlocked }"
    >
      <div class="stage-header">
        <div class="stage-title-wrapper">
          <i v-if="stage.unlocked" class="el-icon-check stage-icon unlocked" />
          <i v-else class="el-icon-lock stage-icon locked" />
          <h2 class="stage-title">{{ stage.title }}</h2>
          <el-tag v-if="!stage.unlocked" type="info" size="small">需完成前置课程</el-tag>
        </div>
        <div class="stage-progress">
          <span class="stage-progress-text">{{ stage.completedCount }}/{{ stage.totalCount }} 已完成</span>
          <el-progress
            :percentage="stage.progress"
            :stroke-width="4"
            :show-text="false"
            color="#67C23A"
          />
        </div>
      </div>

      <div class="courses-container">
        <div
          v-for="(course, courseIndex) in stage.courses"
          :key="courseIndex"
          class="course-card"
          :class="[course.subject, { 'course-completed': course.completed, 'course-locked': !course.unlocked }]"
        >
          <!-- 课程状态标识 -->
          <div class="course-status">
            <i v-if="course.completed" class="el-icon-circle-check status-icon completed" />
            <i v-else-if="course.inProgress" class="el-icon-video-play status-icon in-progress" />
            <i v-else-if="!course.unlocked" class="el-icon-lock status-icon locked" />
            <i v-else class="el-icon-caret-right status-icon available" />
          </div>

          <div class="card-header">
            <div class="course-title-section">
              <span class="course-title">{{ course.title }}</span>
              <div class="course-meta">
                <el-tag size="small" type="primary">{{ course.difficulty }}</el-tag>
                <span class="course-duration">{{ course.duration }}</span>
              </div>
            </div>
            <div class="action-buttons">
              <el-button
                v-if="course.unlocked"
                type="primary"
                size="small"
                @click="startCourse(course)"
              >
                {{ course.completed ? '复习课程' : course.inProgress ? '继续学习' : '开始学习' }}
              </el-button>
              <el-button
                v-else
                type="info"
                size="small"
                disabled
              >
                未解锁
              </el-button>
            </div>
          </div>

          <!-- 课程进度 -->
          <div v-if="course.unlocked" class="course-progress">
            <div class="progress-bar">
              <el-progress
                :percentage="course.progress"
                :stroke-width="6"
                :show-text="false"
                :color="course.completed ? '#67C23A' : '#409EFF'"
              />
            </div>
            <span class="progress-text">{{ course.progress }}% 完成</span>
          </div>

          <!-- 章节列表 -->
          <ul class="lesson-list">
            <li
              v-for="(lesson, lessonIndex) in course.lessons"
              :key="lessonIndex"
              :class="{ 'lesson-completed': lesson.completed, 'lesson-current': lesson.current }"
            >
              <span class="lesson-index">{{ lessonIndex + 1 }}</span>
              <span class="lesson-title">{{ lesson.title }}</span>
              <i v-if="lesson.completed" class="el-icon-check lesson-status" />
              <i v-else-if="lesson.current" class="el-icon-video-play lesson-status current" />
            </li>
          </ul>

          <div class="card-footer">
            <div class="footer-left">
              <span class="lesson-count">共 {{ course.lessons.length }} 个章节</span>
            </div>
            <div class="footer-right">
              <el-link
                v-if="course.unlocked"
                type="primary"
                :disabled="!course.testAvailable"
                @click="startTest(course)"
              >
                {{ course.testAvailable ? '直接测试' : '完成学习后测试' }}
              </el-link>
              <el-link v-else type="info" disabled>测试未开放</el-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CourseStudy',
  data() {
    return {
      // 当前学习路径信息
      currentPath: {
        title: 'AI工程师学习路径',
        description: '深入学习机器学习、深度学习，构建智能应用系统'
      },

      // 课程阶段数据
      courseStages: [
        {
          title: '第一阶段 - 数学基础',
          unlocked: true,
          completedCount: 1,
          totalCount: 2,
          progress: 50,
          courses: [
            {
              title: '高等数学',
              subject: 'math',
              difficulty: '基础',
              duration: '6-8周',
              completed: true,
              inProgress: false,
              unlocked: true,
              progress: 100,
              testAvailable: true,
              lessons: [
                { title: '函数与极限', completed: true, current: false },
                { title: '导数与微分', completed: true, current: false },
                { title: '微分中值定理', completed: true, current: false },
                { title: '不定积分', completed: true, current: false },
                { title: '定积分及其应用', completed: true, current: false },
                { title: '多元函数微分学', completed: true, current: false }
              ]
            },
            {
              title: '线性代数',
              subject: 'linear-algebra',
              difficulty: '基础',
              duration: '4-6周',
              completed: false,
              inProgress: true,
              unlocked: true,
              progress: 60,
              testAvailable: false,
              lessons: [
                { title: '行列式', completed: true, current: false },
                { title: '矩阵及其运算', completed: true, current: false },
                { title: '矩阵的初等变换', completed: true, current: true },
                { title: '向量组的线性相关性', completed: false, current: false },
                { title: '线性方程组的解的结构', completed: false, current: false },
                { title: '特征值与特征向量', completed: false, current: false }
              ]
            }
          ]
        },
        {
          title: '第二阶段 - 统计与离散数学',
          unlocked: true,
          completedCount: 0,
          totalCount: 2,
          progress: 0,
          courses: [
            {
              title: '概率论与数理统计',
              subject: 'probability',
              difficulty: '中级',
              duration: '6-8周',
              completed: false,
              inProgress: false,
              unlocked: true,
              progress: 0,
              testAvailable: false,
              lessons: [
                { title: '随机事件与概率', completed: false, current: false },
                { title: '随机变量及其分布', completed: false, current: false },
                { title: '多维随机变量及其分布', completed: false, current: false },
                { title: '随机变量的数字特征', completed: false, current: false },
                { title: '大数定律与中心极限定理', completed: false, current: false }
              ]
            },
            {
              title: '离散数学',
              subject: 'discrete-math',
              difficulty: '中级',
              duration: '5-7周',
              completed: false,
              inProgress: false,
              unlocked: false,
              progress: 0,
              testAvailable: false,
              lessons: [
                { title: '集合论基础', completed: false, current: false },
                { title: '逻辑与证明', completed: false, current: false },
                { title: '图论', completed: false, current: false },
                { title: '组合数学', completed: false, current: false },
                { title: '关系与函数', completed: false, current: false }
              ]
            }
          ]
        },
        {
          title: '第三阶段 - 计算机基础',
          unlocked: false,
          completedCount: 0,
          totalCount: 2,
          progress: 0,
          courses: [
            {
              title: '数据结构',
              subject: 'data-structure',
              difficulty: '中级',
              duration: '8-10周',
              completed: false,
              inProgress: false,
              unlocked: false,
              progress: 0,
              testAvailable: false,
              lessons: [
                { title: '线性表', completed: false, current: false },
                { title: '栈与队列', completed: false, current: false },
                { title: '树与二叉树', completed: false, current: false },
                { title: '图', completed: false, current: false },
                { title: '查找', completed: false, current: false },
                { title: '排序', completed: false, current: false }
              ]
            },
            {
              title: '算法基础',
              subject: 'algorithm',
              difficulty: '中级',
              duration: '8-10周',
              completed: false,
              inProgress: false,
              unlocked: false,
              progress: 0,
              testAvailable: false,
              lessons: [
                { title: '排序算法', completed: false, current: false },
                { title: '查找算法', completed: false, current: false },
                { title: '递归与分治', completed: false, current: false },
                { title: '动态规划入门', completed: false, current: false },
                { title: '贪心算法', completed: false, current: false }
              ]
            }
          ]
        }
      ]
    }
  },
  computed: {
    // 计算总体进度
    overallProgress() {
      const totalCourses = this.courseStages.reduce((sum, stage) => sum + stage.courses.length, 0)
      const completedCourses = this.courseStages.reduce((sum, stage) =>
        sum + stage.courses.filter(course => course.completed).length, 0)
      return Math.round((completedCourses / totalCourses) * 100)
    },
    // 已完成课程数
    completedCourses() {
      return this.courseStages.reduce((sum, stage) =>
        sum + stage.courses.filter(course => course.completed).length, 0)
    },
    // 总课程数
    totalCourses() {
      return this.courseStages.reduce((sum, stage) => sum + stage.courses.length, 0)
    }
  },
  mounted() {
    // 根据用户选择的学习路径加载对应课程
    this.loadCoursesByPath()
  },
  methods: {
    // 开始课程学习
    startCourse(course) {
      this.$router.push({
        name: 'CourseDetail',
        params: { courseId: course.subject }
      })
    },

    // 开始测试
    startTest(course) {
      this.$router.push({
        name: 'CourseTest',
        params: { courseId: course.subject }
      })
    },

    // 根据学习路径加载课程
    loadCoursesByPath() {
      // 这里可以根据路由参数或vuex中的路径选择来动态加载课程
      const pathType = this.$route.query.path || 'ai-engineer'

      switch (pathType) {
        case 'ai-engineer':
          this.currentPath = {
            title: 'AI工程师学习路径',
            description: '深入学习机器学习、深度学习，构建智能应用系统'
          }
          break
        case 'data-analyst':
          this.currentPath = {
            title: '数据分析师学习路径',
            description: '掌握数据处理、统计分析和数据可视化技能'
          }
          break
        case 'full-stack':
          this.currentPath = {
            title: '全栈开发工程师学习路径',
            description: '掌握前后端开发技术，能够独立完成完整的Web应用开发'
          }
          break
        // 可以添加更多路径
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.course-study-page {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  padding: 20px;
}

/* 页面头部 */
.page-header {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.path-info {
  display: flex;
  align-items: center;
}

.path-icon {
  font-size: 48px;
  color: #409EFF;
  margin-right: 20px;
}

.path-text h1 {
  margin: 0;
  font-size: 28px;
  color: #303133;
  font-weight: 600;
}

.path-text p {
  margin: 8px 0 0 0;
  color: #606266;
  font-size: 16px;
}

.progress-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.progress-text {
  display: flex;
  flex-direction: column;
}

.progress-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 4px;
}

.completed-courses {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

/* 阶段样式 */
.stage-section {
  margin-bottom: 50px;
}

.stage-section.stage-locked {
  opacity: 0.6;
}

.stage-header {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 12px;
  padding: 20px 30px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stage-title-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stage-icon {
  font-size: 24px;
}

.stage-icon.unlocked {
  color: #67C23A;
}

.stage-icon.locked {
  color: #C0C4CC;
}

.stage-title {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.stage-progress {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  min-width: 200px;
}

.stage-progress-text {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

/* 课程卡片 */
.courses-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(480px, 1fr));
  gap: 25px;
}

.course-card {
  position: relative;
  padding: 25px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.course-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
}

.course-card.course-completed {
  border-color: #67C23A;
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.1) 0%, rgba(255, 255, 255, 0.95) 100%);
}

.course-card.course-locked {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 课程主题色 */
.course-card.math {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #409EFF;
  box-shadow: 0 0 0 1px rgba(64, 158, 255, 0.2);
}

.course-card.math .course-title {
  color: #409EFF !important;
}

.course-card.math .lesson-index {
  background: rgba(64, 158, 255, 0.15);
  color: #409EFF !important;
}

.course-card.linear-algebra {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #9333EA;
  box-shadow: 0 0 0 1px rgba(147, 51, 234, 0.2);
}

.course-card.linear-algebra .course-title {
  color: #9333EA !important;
}

.course-card.linear-algebra .lesson-index {
  background: rgba(147, 51, 234, 0.15);
  color: #9333EA !important;
}

.course-card.probability {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #F97316;
  box-shadow: 0 0 0 1px rgba(249, 115, 22, 0.2);
}

.course-card.probability .course-title {
  color: #F97316 !important;
}

.course-card.probability .lesson-index {
  background: rgba(249, 115, 22, 0.15);
  color: #F97316 !important;
}

.course-card.discrete-math {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #22C55E;
  box-shadow: 0 0 0 1px rgba(34, 197, 94, 0.2);
}

.course-card.discrete-math .course-title {
  color: #22C55E !important;
}

.course-card.discrete-math .lesson-index {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E !important;
}

.course-card.data-structure {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #EF4444;
  box-shadow: 0 0 0 1px rgba(239, 68, 68, 0.2);
}

.course-card.data-structure .course-title {
  color: #EF4444 !important;
}

.course-card.data-structure .lesson-index {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444 !important;
}

.course-card.algorithm {
  background: rgba(255, 255, 255, 0.95);
  border-left: 5px solid #0EA5E9;
  box-shadow: 0 0 0 1px rgba(14, 165, 233, 0.2);
}

.course-card.algorithm .course-title {
  color: #0EA5E9 !important;
}

.course-card.algorithm .lesson-index {
  background: rgba(14, 165, 233, 0.15);
  color: #0EA5E9 !important;
}

.course-status {
  position: absolute;
  top: 25px;
  right: 25px;
  z-index: 10;
}

.status-icon {
  font-size: 28px;
}

.status-icon.completed {
  color: #67C23A;
}

.status-icon.in-progress {
  color: #409EFF;
}

.status-icon.locked {
  color: #C0C4CC;
}

.status-icon.available {
  color: #606266;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  padding-right: 50px;
}

.course-title-section {
  flex: 1;
}

.course-title {
  font-size: 26px;
  font-weight: 600;
  color: #303133;
  display: block;
  margin-bottom: 8px;
}

.course-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.course-duration {
  font-size: 14px;
  color: #909399;
}

.action-buttons {
  display: flex;
  align-items: flex-start;
  min-width: 120px;
  justify-content: flex-end;
}

/* 按钮样式覆盖 */
.course-card .el-button {
  font-size: 16px !important;
  padding: 10px 20px !important;
  height: 40px !important;
  min-width: 110px !important;
  white-space: nowrap !important;
}

.course-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.progress-bar {
  flex: 1;
}

.progress-text {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

/* 章节列表 */
.lesson-list {
  list-style: none;
  padding: 0;
  margin: 0 0 25px 0;
}

.lesson-list li {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease;
}

.lesson-list li:last-child {
  border-bottom: none;
}

.lesson-list li.lesson-completed .lesson-title {
  text-decoration: line-through;
  color: #909399;
}

.lesson-list li.lesson-current {
  background: rgba(64, 158, 255, 0.05);
  border-radius: 8px;
  padding: 12px;
  margin: 4px 0;
}

.lesson-list li.lesson-current .lesson-title {
  color: #409EFF;
  font-weight: 500;
}

.lesson-index {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(64, 158, 255, 0.1);
  color: #409EFF;
  margin-right: 15px;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.lesson-title {
  flex: 1;
  font-size: 15px;
  color: #303133;
}

.lesson-status {
  font-size: 16px;
  margin-left: 10px;
}

.lesson-status.current {
  color: #409EFF;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
}

.lesson-count {
  font-size: 14px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .courses-container {
    grid-template-columns: 1fr;
  }

  .header-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .stage-header {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
}
</style>
