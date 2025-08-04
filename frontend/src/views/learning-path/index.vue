<template>
  <div class="learning-path-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <i class="el-icon-guide"></i>
          AI个性化学习路径规划
        </h1>
        <p class="page-subtitle">多智能体协同为您量身定制专属学习计划</p>
      </div>
      <div class="ai-status">
        <div class="ai-indicator" :class="{ 'analyzing': isAnalyzing }">
          <i class="el-icon-cpu"></i>
        </div>
        <span class="ai-text">{{ isAnalyzing ? 'AI分析中...' : 'AI就绪' }}</span>
      </div>
    </div>

    <!-- 目标选择界面 -->
    <div v-if="!hasSelectedGoal" class="goal-selection-section">
      <div class="selection-header">
        <h2 class="section-title">🎯 设定您的学习目标</h2>
        <p class="section-desc">选择您想要成为的专业角色，AI将为您定制最优学习路径</p>
      </div>

      <!-- 职业目标选择 -->
      <div class="career-goals-grid">
        <div
          v-for="career in careerOptions"
          :key="career.id"
          class="career-card"
          :class="{ 'selected': selectedCareer === career.id }"
          @click="selectCareer(career)"
        >
          <div class="career-icon">
            <i :class="career.icon"></i>
          </div>
          <div class="career-info">
            <h3 class="career-title">{{ career.name }}</h3>
            <p class="career-desc">{{ career.description }}</p>
            <div class="career-tags">
              <span v-for="tag in career.tags" :key="tag" class="tag">{{ tag }}</span>
            </div>
            <div class="career-stats">
              <div class="stat-item">
                <span class="stat-label">学习周期:</span>
                <span class="stat-value">{{ career.duration }}</span>
              </div>
              <div class="stat-item">
                <span class="stat-label">难度:</span>
                <div class="difficulty-stars">
                  <i
                    v-for="n in 5"
                    :key="n"
                    class="el-icon-star-on"
                    :class="{ 'active': n <= career.difficulty }"
                  ></i>
                </div>
              </div>
            </div>
          </div>
          <div v-if="selectedCareer === career.id" class="selected-indicator">
            <i class="el-icon-check"></i>
          </div>
        </div>
      </div>

      <!-- 自定义目标输入 -->
      <div class="custom-goal-section">
        <el-divider>或者</el-divider>
        <div class="custom-input-area">
          <h3 class="custom-title">🚀 自定义学习目标</h3>
          <el-input
            v-model="customGoal"
            type="textarea"
            :rows="3"
            placeholder="描述您的具体学习目标，例如：我想学会使用Python进行数据可视化，能够制作交互式图表..."
            class="custom-input"
          />
        </div>
      </div>

      <!-- 学习偏好设置 -->
      <div class="preferences-section">
        <h3 class="preferences-title">⚙️ 学习偏好设置</h3>
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="preference-item">
              <label class="preference-label">学习时间偏好</label>
              <el-select v-model="preferences.timePreference" placeholder="选择时间">
                <el-option label="早晨 (6:00-9:00)" value="morning"></el-option>
                <el-option label="上午 (9:00-12:00)" value="forenoon"></el-option>
                <el-option label="下午 (14:00-17:00)" value="afternoon"></el-option>
                <el-option label="晚上 (19:00-22:00)" value="evening"></el-option>
                <el-option label="深夜 (22:00-24:00)" value="night"></el-option>
              </el-select>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="preference-item">
              <label class="preference-label">学习方式偏好</label>
              <el-select v-model="preferences.learningStyle" placeholder="选择方式">
                <el-option label="理论学习为主" value="theory"></el-option>
                <el-option label="实践操作为主" value="practice"></el-option>
                <el-option label="理论实践并重" value="balanced"></el-option>
                <el-option label="项目驱动学习" value="project"></el-option>
              </el-select>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="preference-item">
              <label class="preference-label">每日学习时长</label>
              <el-select v-model="preferences.dailyTime" placeholder="选择时长">
                <el-option label="1-2小时 (轻松)" value="1-2"></el-option>
                <el-option label="2-3小时 (适中)" value="2-3"></el-option>
                <el-option label="3-4小时 (密集)" value="3-4"></el-option>
                <el-option label="4小时以上 (极限)" value="4+"></el-option>
              </el-select>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- 生成路径按钮 -->
      <div class="generate-section">
        <el-button
          type="primary"
          size="large"
          :loading="isGenerating"
          :disabled="!canGenerate"
          @click="generateLearningPath"
          class="generate-btn"
        >
          <i class="el-icon-magic-stick"></i>
          {{ isGenerating ? '多智能体分析中...' : '生成个性化学习路径' }}
        </el-button>
        <p class="generate-tip">
          <i class="el-icon-info"></i>
          AI将综合您的目标和偏好，调用多个智能体协同分析，生成最适合您的学习路径
        </p>
      </div>
    </div>

<!-- 学习路径展示界面 -->
    <div v-if="hasSelectedGoal" class="learning-path-section">
      <!-- 路径头部信息 -->
      <div class="path-header">
        <div class="path-info">
          <div class="goal-display">
            <div class="goal-icon">
              <i :class="selectedCareerInfo.icon"></i>
            </div>
            <div class="goal-details">
              <h2 class="goal-title">{{ selectedCareerInfo.name || '自定义目标' }}</h2>
              <p class="goal-description">{{ selectedCareerInfo.description || customGoal }}</p>
              <div class="path-meta">
                <span class="meta-item">
                  <i class="el-icon-time"></i>
                  预计{{ selectedCareerInfo.duration || '6-12个月' }}
                </span>
                <span class="meta-item">
                  <i class="el-icon-star-on"></i>
                  {{ getDifficultyText(selectedCareerInfo.difficulty || 3) }}
                </span>
                <span class="meta-item">
                  <i class="el-icon-cpu"></i>
                  AI智能规划
                </span>
              </div>
            </div>
          </div>
          <div class="path-actions">
            <el-button size="small" @click="editGoal">
              <i class="el-icon-edit"></i>
              修改目标
            </el-button>
            <el-button type="primary" size="small" @click="regeneratePath">
              <i class="el-icon-refresh"></i>
              重新规划
            </el-button>
          </div>
        </div>

        <!-- 整体进度指示器 -->
        <div class="overall-progress">
          <div class="progress-info">
            <span class="progress-label">学习进度</span>
            <span class="progress-value">{{ completedStages }}/{{ totalStages }} 阶段</span>
            <span class="progress-percentage">({{ Math.round(progress) }}%)</span>
          </div>
          <el-progress
            :percentage="progress"
            :stroke-width="12"
            :color="progressColors"
            class="progress-bar"
          />
          <div class="progress-stats">
            <div class="stat">
              <span class="stat-number">{{ studyDays }}</span>
              <span class="stat-label">学习天数</span>
            </div>
            <div class="stat">
              <span class="stat-number">{{ completedLessons }}</span>
              <span class="stat-label">完成课程</span>
            </div>
            <div class="stat">
              <span class="stat-number">{{ skillPoints }}</span>
              <span class="stat-label">技能点数</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习阶段展示 -->
      <div class="stages-container">
        <div
          v-for="(stage, stageIndex) in learningStages"
          :key="stage.id"
          class="stage-section"
          :class="{ 'completed': stage.completed, 'current': stage.current, 'locked': stage.locked }"
        >
          <div class="stage-header">
            <div class="stage-title-area">
              <div class="stage-number">{{ stageIndex + 1 }}</div>
              <div class="stage-info">
                <h3 class="stage-title">{{ stage.title }}</h3>
                <p class="stage-description">{{ stage.description }}</p>
              </div>
            </div>
            <div class="stage-status">
              <div class="status-indicator" :class="getStatusClass(stage)">
                <i :class="getStatusIcon(stage)"></i>
              </div>
              <span class="status-text">{{ getStatusText(stage) }}</span>
            </div>
          </div>

          <!-- 阶段内容 -->
          <div class="stage-content">
            <div class="lessons-track">
              <div
                v-for="(lesson, lessonIndex) in stage.lessons"
                :key="lesson.id"
                class="lesson-node"
                :class="{
                  'completed': lesson.completed,
                  'current': lesson.current,
                  'locked': lesson.locked
                }"
                @click="openLessonDetail(lesson, stage)"
              >
                <div class="lesson-circle">
                  <div class="lesson-inner">
                    <i v-if="lesson.completed" class="el-icon-check"></i>
                    <i v-else-if="lesson.current" class="el-icon-video-play"></i>
                    <i v-else class="el-icon-lock"></i>
                  </div>
                  <div class="lesson-progress" v-if="lesson.current && lesson.progress">
                    <svg class="progress-ring" width="60" height="60">
                      <circle
                        cx="30"
                        cy="30"
                        r="25"
                        fill="none"
                        stroke="#e6e6e6"
                        stroke-width="4"
                      />
                      <circle
                        cx="30"
                        cy="30"
                        r="25"
                        fill="none"
                        stroke="#409EFF"
                        stroke-width="4"
                        :stroke-dasharray="circumference"
                        :stroke-dashoffset="circumference - (lesson.progress / 100) * circumference"
                        transform="rotate(-90 30 30)"
                      />
                    </svg>
                  </div>
                </div>
                <div class="lesson-info">
                  <div class="lesson-title">{{ lesson.title }}</div>
                  <div class="lesson-meta">
                    <span class="lesson-duration">{{ lesson.duration }}</span>
                    <span class="lesson-type">{{ lesson.type }}</span>
                  </div>
                </div>
                <div v-if="lessonIndex < stage.lessons.length - 1" class="lesson-connector"></div>
              </div>
            </div>

            <!-- 阶段技能和成就 -->
            <div class="stage-achievements">
              <div class="skills-section">
                <h4 class="skills-title">🎯 核心技能</h4>
                <div class="skills-list">
                  <el-tag
                    v-for="skill in stage.skills"
                    :key="skill"
                    :type="stage.completed ? 'success' : stage.current ? 'primary' : 'info'"
                    size="small"
                  >
                    {{ skill }}
                  </el-tag>
                </div>
              </div>
              <div class="rewards-section">
                <h4 class="rewards-title">🏆 完成奖励</h4>
                <div class="rewards-list">
                  <div class="reward-item">
                    <i class="el-icon-coin"></i>
                    <span>{{ stage.expReward }} EXP</span>
                  </div>
                  <div class="reward-item">
                    <i class="el-icon-medal"></i>
                    <span>{{ stage.certificate }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- AI推荐建议 -->
      <div class="ai-suggestions">
        <div class="suggestions-header">
          <h3 class="suggestions-title">
            <i class="el-icon-magic-stick"></i>
            AI智能建议
          </h3>
          <el-button size="mini" type="text" @click="refreshSuggestions">
            <i class="el-icon-refresh"></i>
            刷新建议
          </el-button>
        </div>
        <div class="suggestions-list">
          <div
            v-for="suggestion in aiSuggestions"
            :key="suggestion.id"
            class="suggestion-card"
            :class="suggestion.type"
          >
            <div class="suggestion-icon">
              <i :class="suggestion.icon"></i>
            </div>
            <div class="suggestion-content">
              <h4 class="suggestion-title">{{ suggestion.title }}</h4>
              <p class="suggestion-text">{{ suggestion.content }}</p>
            </div>
            <div class="suggestion-action">
              <el-button size="mini" :type="suggestion.buttonType" @click="applySuggestion(suggestion)">
                {{ suggestion.actionText }}
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 课程详情弹窗 -->
    <el-dialog
      :title="lessonDetail.title"
      :visible.sync="showLessonDialog"
      width="600px"
      class="lesson-dialog"
    >
      <div class="lesson-detail-content">
        <div class="lesson-header">
          <div class="lesson-status-badge" :class="getLessonStatusClass(lessonDetail)">
            {{ getLessonStatusText(lessonDetail) }}
          </div>
          <div class="lesson-progress-info" v-if="lessonDetail.current">
            <span>进度: {{ lessonDetail.progress || 0 }}%</span>
          </div>
        </div>
        <div class="lesson-description">
          <p>{{ lessonDetail.description }}</p>
        </div>
        <div class="lesson-details">
          <div class="detail-item">
            <strong>学习时长:</strong> {{ lessonDetail.duration }}
          </div>
          <div class="detail-item">
            <strong>课程类型:</strong> {{ lessonDetail.type }}
          </div>
          <div class="detail-item">
            <strong>难度等级:</strong>
            <el-rate
              :value="lessonDetail.difficulty || 3"
              disabled
              show-score
              text-color="#ff9900"
            />
          </div>
        </div>
        <div class="lesson-resources" v-if="lessonDetail.resources">
          <h4>📚 学习资源</h4>
          <ul>
            <li v-for="resource in lessonDetail.resources" :key="resource">{{ resource }}</li>
          </ul>
        </div>
      </div>
      <div slot="footer" class="lesson-dialog-footer">
        <el-button @click="showLessonDialog = false">关闭</el-button>
        <el-button
          v-if="!lessonDetail.completed && !lessonDetail.locked"
          type="primary"
          @click="startLesson"
        >
          开始学习
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
export default {
  name: 'PersonalizedLearningPath',
  data() {
    return {
      // 页面状态
      hasSelectedGoal: false,
      selectedCareer: null,
      customGoal: '',
      isAnalyzing: false,
      isGenerating: false,

      // 学习偏好
      preferences: {
        timePreference: '',
        learningStyle: '',
        dailyTime: ''
      },

      // 职业选项
      careerOptions: [
        {
          id: 'data_analyst',
          name: '数据分析师',
          description: '掌握数据处理、统计分析和可视化技能，成为企业决策的数据支撑者',
          icon: 'el-icon-s-data',
          tags: ['Python', 'SQL', 'Excel', '统计学', '数据可视化'],
          duration: '6-8个月',
          difficulty: 3
        },
        {
          id: 'ai_engineer',
          name: 'AI工程师',
          description: '深入学习机器学习、深度学习，构建智能应用系统',
          icon: 'el-icon-cpu',
          tags: ['机器学习', 'TensorFlow', 'PyTorch', '算法', '神经网络'],
          duration: '8-12个月',
          difficulty: 4
        },
        {
          id: 'full_stack',
          name: '全栈开发工程师',
          description: '掌握前后端开发技术，能够独立完成完整的Web应用开发',
          icon: 'el-icon-monitor',
          tags: ['JavaScript', 'React', 'Node.js', '数据库', 'DevOps'],
          duration: '10-12个月',
          difficulty: 4
        },
        {
          id: 'product_manager',
          name: '产品经理',
          description: '学习产品规划、用户研究、项目管理，成为优秀的产品负责人',
          icon: 'el-icon-s-marketing',
          tags: ['产品设计', '用户体验', '项目管理', '数据分析', '商业思维'],
          duration: '4-6个月',
          difficulty: 2
        },
        {
          id: 'cybersecurity',
          name: '网络安全专家',
          description: '掌握网络安全防护、渗透测试、安全审计等核心技能',
          icon: 'el-icon-lock',
          tags: ['网络安全', '渗透测试', '加密技术', '安全审计', '风险评估'],
          duration: '6-9个月',
          difficulty: 4
        },
        {
          id: 'cloud_architect',
          name: '云架构师',
          description: '精通云计算平台，设计和管理大规模云基础设施',
          icon: 'el-icon-cloudy',
          tags: ['AWS', 'Azure', 'Docker', 'Kubernetes', '微服务'],
          duration: '8-10个月',
          difficulty: 5
        }
      ],

      // 进度相关
      completedStages: 0,
      totalStages: 5,
      progress: 0,
      studyDays: 45,
      completedLessons: 12,
      skillPoints: 580,

      // 进度条颜色
      progressColors: [
        { color: '#f56565', percentage: 20 },
        { color: '#ed8936', percentage: 40 },
        { color: '#ecc94b', percentage: 60 },
        { color: '#48bb78', percentage: 80 },
        { color: '#38b2ac', percentage: 100 }
      ],

      // 学习阶段数据
      learningStages: [],

      // AI建议
      aiSuggestions: [
        {
          id: 1,
          type: 'optimization',
          icon: 'el-icon-lightning',
          title: '学习效率优化',
          content: '根据您的学习习惯，建议在上午9-11点进行理论学习，下午进行实践练习',
          actionText: '应用建议',
          buttonType: 'primary'
        },
        {
          id: 2,
          type: 'resource',
          icon: 'el-icon-collection',
          title: '推荐学习资源',
          content: '为您推荐了3个高质量的Python数据分析项目，可以加强实践能力',
          actionText: '查看资源',
          buttonType: 'success'
        },
        {
          id: 3,
          type: 'adjustment',
          icon: 'el-icon-warning',
          title: '路径调整建议',
          content: '检测到您在统计学基础方面需要加强，建议先完成统计学补充课程',
          actionText: '调整路径',
          buttonType: 'warning'
        }
      ],

      // 弹窗相关
      showLessonDialog: false,
      lessonDetail: {},

      // 圆形进度条相关
      circumference: 2 * Math.PI * 25
    }
  },

  computed: {
    selectedCareerInfo() {
      return this.careerOptions.find(c => c.id === this.selectedCareer) || {}
    },

    canGenerate() {
      return this.selectedCareer || this.customGoal.trim().length > 10
    }
  },

  mounted() {
    // 模拟已有数据的情况，可以删除
    // this.hasSelectedGoal = true
    // this.generateMockLearningStages()
  },

  methods: {
    // 职业选择
    selectCareer(career) {
      this.selectedCareer = career.id
    },

    // 生成学习路径
    async generateLearningPath() {
      this.isGenerating = true
      this.isAnalyzing = true

      try {
        // 模拟AI分析过程
        await this.simulateAIAnalysis()

        // 生成学习阶段
        this.generateLearningStages()

        // 显示路径界面
        this.hasSelectedGoal = true

        this.$message.success('🎉 个性化学习路径生成成功！')
      } catch (error) {
        this.$message.error('生成路径失败，请重试')
      } finally {
        this.isGenerating = false
        this.isAnalyzing = false
      }
    },

    // 模拟AI分析过程
    async simulateAIAnalysis() {
      const steps = [
        '分析学习目标...',
        '评估基础能力...',
        '匹配最优路径...',
        '调用知识图谱...',
        '多智能体协同分析...',
        '生成个性化方案...'
      ]

      for (const step of steps) {
        await new Promise(resolve => setTimeout(resolve, 800))
        // 这里可以显示分析步骤，暂时省略
      }
    },

    // 生成学习阶段
    generateLearningStages() {
      const selectedCareer = this.selectedCareerInfo

      // 根据选择的职业生成不同的学习路径
      if (selectedCareer.id === 'data_analyst') {
        this.learningStages = this.generateDataAnalystPath()
      } else if (selectedCareer.id === 'ai_engineer') {
        this.learningStages = this.generateAIEngineerPath()
      } else {
        this.learningStages = this.generateDefaultPath()
      }

      this.updateProgress()
    },

    // 生成数据分析师路径
    generateDataAnalystPath() {
      return [
        {
          id: 1,
          title: '数学统计基础',
          description: '掌握数据分析必备的数学和统计学知识',
          completed: true,
          current: false,
          locked: false,
          lessons: [
            { id: '1-1', title: '概率论基础', duration: '2小时', type: '理论课', completed: true, current: false, locked: false },
            { id: '1-2', title: '描述性统计', duration: '1.5小时', type: '理论课', completed: true, current: false, locked: false },
            { id: '1-3', title: '假设检验', duration: '2小时', type: '实践课', completed: true, current: false, locked: false }
          ],
          skills: ['概率论', '统计学', '假设检验', '数据分布'],
          expReward: 100,
          certificate: '统计学基础认证'
        },
        {
          id: 2,
          title: 'Python编程基础',
          description: '学习Python语言及数据分析常用库',
          completed: false,
          current: true,
          locked: false,
          lessons: [
            { id: '2-1', title: 'Python语法基础', duration: '3小时', type: '编程课', completed: true, current: false, locked: false },
            { id: '2-2', title: 'NumPy数值计算', duration: '2小时', type: '实践课', completed: false, current: true, locked: false, progress: 60 },
            { id: '2-3', title: 'Pandas数据处理', duration: '3小时', type: '实践课', completed: false, current: false, locked: true }
          ],
          skills: ['Python编程', 'NumPy', 'Pandas', '数据处理'],
          expReward: 150,
          certificate: 'Python数据分析认证'
        },
        {
          id: 3,
          title: '数据可视化',
          description: '掌握各种数据可视化工具和技巧',
          completed: false,
          current: false,
          locked: true,
          lessons: [
            { id: '3-1', title: 'Matplotlib基础', duration: '2小时', type: '实践课', completed: false, current: false, locked: true },
            { id: '3-2', title: 'Seaborn高级图表', duration: '2小时', type: '实践课', completed: false, current: false, locked: true },
            { id: '3-3', title: 'Plotly交互式图表', duration: '2.5小时', type: '项目课', completed: false, current: false, locked: true }
          ],
          skills: ['Matplotlib', 'Seaborn', 'Plotly', '数据可视化'],
          expReward: 120,
          certificate: '数据可视化专家'
        },
        {
          id: 4,
          title: '高级数据分析',
          description: '学习机器学习和高级分析方法',
          completed: false,
          current: false,
          locked: true,
          lessons: [
            { id: '4-1', title: '回归分析', duration: '2.5小时', type: '理论+实践', completed: false, current: false, locked: true },
            { id: '4-2', title: '聚类分析', duration: '2小时', type: '实践课', completed: false, current: false, locked: true },
            { id: '4-3', title: '时间序列分析', duration: '3小时', type: '项目课', completed: false, current: false, locked: true }
          ],
          skills: ['机器学习', '回归分析', '聚类', '时间序列'],
          expReward: 200,
          certificate: '高级数据分析师'
        },
        {
          id: 5,
          title: '实战项目',
          description: '完成端到端的数据分析项目',
          completed: false,
          current: false,
          locked: true,
          lessons: [
            { id: '5-1', title: '业务理解与数据收集', duration: '2小时', type: '项目课', completed: false, current: false, locked: true },
            { id: '5-2', title: '数据清洗与探索', duration: '4小时', type: '项目课', completed: false, current: false, locked: true },
            { id: '5-3', title: '建模与结果解释', duration: '3小时', type: '项目课', completed: false, current: false, locked: true },
            { id: '5-4', title: '报告撰写与汇报', duration: '2小时', type: '项目课', completed: false, current: false, locked: true }
          ],
          skills: ['项目管理', '业务理解', '报告撰写', '结果解释'],
          expReward: 300,
          certificate: '数据分析项目专家'
        }
      ]
    },

    // 生成AI工程师路径（简化版）
    generateAIEngineerPath() {
      return [
        {
          id: 1,
          title: 'Python & 数学基础',
          description: '掌握AI开发必备的编程和数学基础',
          completed: true,
          current: false,
          locked: false,
          lessons: [
            { id: '1-1', title: 'Python高级编程', duration: '4小时', type: '编程课', completed: true },
            { id: '1-2', title: '线性代数', duration: '3小时', type: '理论课', completed: true },
            { id: '1-3', title: '微积分基础', duration: '3小时', type: '理论课', completed: true }
          ],
          skills: ['Python', '线性代数', '微积分', '编程思维'],
          expReward: 150,
          certificate: 'AI基础认证'
        },
        // ... 更多阶段
      ]
    },

    // 生成默认路径
    generateDefaultPath() {
      return this.generateDataAnalystPath() // 默认使用数据分析师路径
    },

    // 更新进度
    updateProgress() {
      const completed = this.learningStages.filter(s => s.completed).length
      this.completedStages = completed
      this.totalStages = this.learningStages.length
      this.progress = (completed / this.totalStages) * 100
    },

    // 获取状态样式类
    getStatusClass(stage) {
      if (stage.completed) return 'completed'
      if (stage.current) return 'current'
      return 'locked'
    },

    // 获取状态图标
    getStatusIcon(stage) {
      if (stage.completed) return 'el-icon-check'
      if (stage.current) return 'el-icon-loading'
      return 'el-icon-lock'
    },

    // 获取状态文本
    getStatusText(stage) {
      if (stage.completed) return '已完成'
      if (stage.current) return '进行中'
      return '未解锁'
    },

    // 获取难度文本
    getDifficultyText(level) {
      const texts = ['', '入门', '简单', '中等', '困难', '专家']
      return texts[level] || '中等'
    },

    // 打开课程详情
    openLessonDetail(lesson, stage) {
      this.lessonDetail = {
        ...lesson,
        description: `这是${stage.title}阶段的${lesson.title}课程，将帮助您掌握相关技能。`,
        difficulty: Math.floor(Math.random() * 5) + 1,
        resources: [
          '官方文档和教程',
          '实践练习题集',
          '项目案例代码',
          '在线讨论社区'
        ]
      }
      this.showLessonDialog = true
    },

    // 获取课程状态样式
    getLessonStatusClass(lesson) {
      if (lesson.completed) return 'completed'
      if (lesson.current) return 'current'
      return 'locked'
    },

    // 获取课程状态文本
    getLessonStatusText(lesson) {
      if (lesson.completed) return '已完成'
      if (lesson.current) return '进行中'
      return '未开始'
    },

    // 开始学习
    startLesson() {
      this.$message.success('开始学习！')
      this.showLessonDialog = false
      // 这里可以跳转到具体的学习页面
    },

    // 编辑目标
    editGoal() {
      this.hasSelectedGoal = false
    },

    // 重新规划路径
    async regeneratePath() {
      this.isGenerating = true
      await this.simulateAIAnalysis()
      this.generateLearningStages()
      this.isGenerating = false
      this.$message.success('路径已重新规划！')
    },

    // 刷新AI建议
    refreshSuggestions() {
      this.$message.success('AI建议已刷新！')
      // 这里可以调用API获取新的建议
    },

    // 应用建议
    applySuggestion(suggestion) {
      this.$message.success(`已应用建议：${suggestion.title}`)
      // 这里可以根据建议类型执行相应操作
    }
  }
}
</script>

<style lang="scss" scoped>
.learning-path-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;

  // 页面头部样式
  .page-header {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .header-content {
      .page-title {
        font-size: 32px;
        font-weight: bold;
        color: #333;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 12px;

        i {
          color: #667eea;
        }
      }

      .page-subtitle {
        font-size: 16px;
        color: #666;
        margin: 0;
      }
    }

    .ai-status {
      display: flex;
      align-items: center;
      gap: 10px;

      .ai-indicator {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: linear-gradient(45deg, #4CAF50, #45a049);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 20px;
        transition: all 0.3s ease;

        &.analyzing {
          background: linear-gradient(45deg, #FF6B6B, #FF8E8E);
          animation: pulse 2s infinite;
        }
      }

      .ai-text {
        font-size: 14px;
        font-weight: 600;
        color: #333;
      }
    }
  }

  // 目标选择界面样式
  .goal-selection-section {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 40px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

    .selection-header {
      text-align: center;
      margin-bottom: 40px;

      .section-title {
        font-size: 28px;
        font-weight: bold;
        color: #333;
        margin-bottom: 10px;
      }

      .section-desc {
        font-size: 16px;
        color: #666;
        margin: 0;
      }
    }

    // 职业目标网格
    .career-goals-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
      gap: 20px;
      margin-bottom: 40px;

      .career-card {
        background: white;
        border-radius: 16px;
        padding: 25px;
        border: 2px solid transparent;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;

        &::before {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          height: 4px;
          background: linear-gradient(90deg, #667eea, #764ba2);
        }

        &:hover {
          transform: translateY(-5px);
          box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
          border-color: #667eea;
        }

        &.selected {
          border-color: #667eea;
          background: linear-gradient(135deg, #f0f4ff 0%, #e6f0ff 100%);
          transform: translateY(-5px);
          box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        }

        .career-icon {
          width: 60px;
          height: 60px;
          border-radius: 12px;
          background: linear-gradient(45deg, #667eea, #764ba2);
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: 20px;

          i {
            font-size: 28px;
            color: white;
          }
        }

        .career-info {
          .career-title {
            font-size: 20px;
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
          }

          .career-desc {
            font-size: 14px;
            color: #666;
            line-height: 1.5;
            margin-bottom: 15px;
          }

          .career-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 15px;

            .tag {
              background: #f0f4ff;
              color: #667eea;
              padding: 4px 8px;
              border-radius: 6px;
              font-size: 12px;
              font-weight: 500;
            }
          }

          .career-stats {
            .stat-item {
              display: flex;
              justify-content: space-between;
              align-items: center;
              margin-bottom: 8px;
              font-size: 14px;

              .stat-label {
                color: #666;
              }

              .stat-value {
                color: #333;
                font-weight: 600;
              }

              .difficulty-stars {
                display: flex;
                gap: 2px;

                i {
                  font-size: 14px;
                  color: #ddd;

                  &.active {
                    color: #FFD700;
                  }
                }
              }
            }
          }
        }

        .selected-indicator {
          position: absolute;
          top: 15px;
          right: 15px;
          width: 30px;
          height: 30px;
          border-radius: 50%;
          background: #67C23A;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          font-size: 16px;
        }
      }
    }

    // 自定义目标区域
    .custom-goal-section {
      margin-bottom: 30px;

      .custom-input-area {
        background: #f8f9ff;
        border-radius: 12px;
        padding: 25px;

        .custom-title {
          font-size: 18px;
          font-weight: 600;
          color: #333;
          margin-bottom: 15px;
        }

        .custom-input {
          ::v-deep .el-textarea__inner {
            border-radius: 8px;
            border: 1px solid #ddd;
            font-family: inherit;

            &:focus {
              border-color: #667eea;
              box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
            }
          }
        }
      }
    }

    // 学习偏好设置
    .preferences-section {
      margin-bottom: 30px;

      .preferences-title {
        font-size: 20px;
        font-weight: 600;
        color: #333;
        margin-bottom: 20px;
      }

      .preference-item {
        .preference-label {
          display: block;
          font-size: 14px;
          font-weight: 600;
          color: #333;
          margin-bottom: 8px;
        }

        ::v-deep .el-select {
          width: 100%;
        }
      }
    }

    // 生成按钮区域
    .generate-section {
      text-align: center;

      .generate-btn {
        padding: 15px 40px;
        font-size: 16px;
        font-weight: 600;
        border-radius: 12px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        border: none;
        margin-bottom: 15px;

        &:hover {
          background: linear-gradient(45deg, #5a67d8, #6b46c1);
        }

        i {
          margin-right: 8px;
        }
      }

      .generate-tip {
        font-size: 14px;
        color: #666;
        max-width: 500px;
        margin: 0 auto;
        line-height: 1.5;

        i {
          color: #409EFF;
          margin-right: 6px;
        }
      }
    }
  }

  // 学习路径展示界面样式
  .learning-path-section {
    // 路径头部
    .path-header {
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(10px);
      border-radius: 20px;
      padding: 30px;
      margin-bottom: 30px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

      .path-info {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 30px;

        .goal-display {
          display: flex;
          align-items: center;
          gap: 20px;

          .goal-icon {
            width: 80px;
            height: 80px;
            border-radius: 16px;
            background: linear-gradient(45deg, #667eea, #764ba2);
            display: flex;
            align-items: center;
            justify-content: center;

            i {
              font-size: 36px;
              color: white;
            }
          }

          .goal-details {
            .goal-title {
              font-size: 24px;
              font-weight: bold;
              color: #333;
              margin-bottom: 8px;
            }

            .goal-description {
              font-size: 16px;
              color: #666;
              margin-bottom: 15px;
              line-height: 1.5;
            }

            .path-meta {
              display: flex;
              gap: 20px;

              .meta-item {
                display: flex;
                align-items: center;
                gap: 6px;
                font-size: 14px;
                color: #666;

                i {
                  color: #667eea;
                }
              }
            }
          }
        }

        .path-actions {
          display: flex;
          gap: 10px;
        }
      }

      // 整体进度
      .overall-progress {
        .progress-info {
          display: flex;
          align-items: center;
          gap: 15px;
          margin-bottom: 15px;

          .progress-label {
            font-size: 16px;
            font-weight: 600;
            color: #333;
          }

          .progress-value {
            font-size: 16px;
            color: #667eea;
            font-weight: 600;
          }

          .progress-percentage {
            font-size: 14px;
            color: #666;
          }
        }

        .progress-bar {
          margin-bottom: 20px;

          ::v-deep .el-progress-bar__outer {
            border-radius: 6px;
          }

          ::v-deep .el-progress-bar__inner {
            border-radius: 6px;
          }
        }

        .progress-stats {
          display: flex;
          justify-content: space-around;

          .stat {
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

    // 学习阶段容器
    .stages-container {
      .stage-section {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 25px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;

        &::before {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          height: 4px;
          background: #ddd;
          transition: all 0.3s ease;
        }

        &.completed::before {
          background: linear-gradient(90deg, #67C23A, #85CE61);
        }

        &.current::before {
          background: linear-gradient(90deg, #409EFF, #66B1FF);
          animation: shimmer 2s ease-in-out infinite alternate;
        }

        &.locked {
          opacity: 0.6;

          &::before {
            background: #E4E7ED;
          }
        }

        .stage-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 25px;

          .stage-title-area {
            display: flex;
            align-items: center;
            gap: 20px;

            .stage-number {
              width: 50px;
              height: 50px;
              border-radius: 50%;
              background: linear-gradient(45deg, #667eea, #764ba2);
              color: white;
              display: flex;
              align-items: center;
              justify-content: center;
              font-size: 20px;
              font-weight: bold;
            }

            .stage-info {
              .stage-title {
                font-size: 22px;
                font-weight: bold;
                color: #333;
                margin-bottom: 8px;
              }

              .stage-description {
                font-size: 16px;
                color: #666;
                margin: 0;
              }
            }
          }

          .stage-status {
            display: flex;
            align-items: center;
            gap: 10px;

            .status-indicator {
              width: 40px;
              height: 40px;
              border-radius: 50%;
              display: flex;
              align-items: center;
              justify-content: center;
              font-size: 18px;

              &.completed {
                background: #67C23A;
                color: white;
              }

              &.current {
                background: #409EFF;
                color: white;
                animation: pulse 2s infinite;
              }

              &.locked {
                background: #E4E7ED;
                color: #909399;
              }
            }

            .status-text {
              font-size: 14px;
              font-weight: 600;
              color: #666;
            }
          }
        }

        // 阶段内容
        .stage-content {
          // 课程轨道
          .lessons-track {
            display: flex;
            gap: 20px;
            align-items: flex-start;
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9ff;
            border-radius: 12px;
            overflow-x: auto;

            .lesson-node {
              display: flex;
              flex-direction: column;
              align-items: center;
              gap: 10px;
              min-width: 120px;
              cursor: pointer;
              transition: all 0.3s ease;
              position: relative;

              &:hover {
                transform: translateY(-5px);
              }

              .lesson-circle {
                width: 60px;
                height: 60px;
                border-radius: 50%;
                position: relative;
                transition: all 0.3s ease;

                .lesson-inner {
                  width: 100%;
                  height: 100%;
                  border-radius: 50%;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  font-size: 20px;
                  background: #E4E7ED;
                  color: #909399;
                }

                .lesson-progress {
                  position: absolute;
                  top: 0;
                  left: 0;

                  .progress-ring {
                    transform: rotate(-90deg);
                  }
                }
              }

              &.completed .lesson-inner {
                background: #67C23A;
                color: white;
              }

              &.current .lesson-inner {
                background: #409EFF;
                color: white;
              }

              .lesson-info {
                text-align: center;

                .lesson-title {
                  font-size: 14px;
                  font-weight: 600;
                  color: #333;
                  margin-bottom: 5px;
                  word-break: break-word;
                }

                .lesson-meta {
                  display: flex;
                  flex-direction: column;
                  gap: 2px;

                  .lesson-duration, .lesson-type {
                    font-size: 12px;
                    color: #666;
                  }
                }
              }

              .lesson-connector {
                position: absolute;
                top: 30px;
                right: -25px;
                width: 30px;
                height: 2px;
                background: #ddd;

                &::after {
                  content: '';
                  position: absolute;
                  right: -6px;
                  top: -3px;
                  width: 0;
                  height: 0;
                  border-left: 8px solid #ddd;
                  border-top: 4px solid transparent;
                  border-bottom: 4px solid transparent;
                }
              }
            }
          }

          // 阶段成就
          .stage-achievements {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;

            .skills-section, .rewards-section {
              .skills-title, .rewards-title {
                font-size: 16px;
                font-weight: 600;
                color: #333;
                margin-bottom: 15px;
              }

              .skills-list {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
              }

              .rewards-list {
                .reward-item {
                  display: flex;
                  align-items: center;
                  gap: 8px;
                  margin-bottom: 8px;
                  font-size: 14px;
                  color: #666;

                  i {
                    color: #E6A23C;
                  }
                }
              }
            }
          }
        }
      }
    }

    // AI建议区域
    .ai-suggestions {
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(10px);
      border-radius: 20px;
      padding: 30px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);

      .suggestions-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 25px;

        .suggestions-title {
          font-size: 20px;
          font-weight: bold;
          color: #333;
          display: flex;
          align-items: center;
          gap: 10px;

          i {
            color: #667eea;
          }
        }
      }

      .suggestions-list {
        display: grid;
        gap: 20px;

        .suggestion-card {
          display: flex;
          align-items: center;
          gap: 20px;
          padding: 20px;
          border-radius: 12px;
          border-left: 4px solid transparent;
          transition: all 0.3s ease;

          &:hover {
            transform: translateX(5px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
          }

          &.optimization {
            background: #f0f9ff;
            border-left-color: #409EFF;
          }

          &.resource {
            background: #f0fdf4;
            border-left-color: #67C23A;
          }

          &.adjustment {
            background: #fffbeb;
            border-left-color: #E6A23C;
          }

          .suggestion-icon {
            width: 50px;
            height: 50px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;

            i {
              color: #667eea;
            }
          }

          .suggestion-content {
            flex: 1;

            .suggestion-title {
              font-size: 16px;
              font-weight: 600;
              color: #333;
              margin-bottom: 8px;
            }

            .suggestion-text {
              font-size: 14px;
              color: #666;
              line-height: 1.5;
              margin: 0;
            }
          }

          .suggestion-action {
            flex-shrink: 0;
          }
        }
      }
    }
  }
}

// 课程详情弹窗样式
::v-deep .lesson-dialog {
  .el-dialog {
    border-radius: 16px;
    overflow: hidden;
  }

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
      font-size: 20px;

      &:hover {
        color: #FFD700;
      }
    }
  }

  .lesson-detail-content {
    .lesson-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;

      .lesson-status-badge {
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;

        &.completed {
          background: #f0f9ff;
          color: #67C23A;
        }

        &.current {
          background: #eff6ff;
          color: #409EFF;
        }

        &.locked {
          background: #f5f5f5;
          color: #909399;
        }
      }

      .lesson-progress-info {
        font-size: 14px;
        color: #666;
      }
    }

    .lesson-description {
      margin-bottom: 20px;

      p {
        font-size: 16px;
        color: #666;
        line-height: 1.6;
      }
    }

    .lesson-details {
      margin-bottom: 20px;

      .detail-item {
        margin-bottom: 10px;
        font-size: 14px;
        color: #666;

        strong {
          color: #333;
        }
      }
    }

    .lesson-resources {
      h4 {
        font-size: 16px;
        color: #333;
        margin-bottom: 10px;
      }

      ul {
        padding-left: 20px;

        li {
          font-size: 14px;
          color: #666;
          margin-bottom: 5px;
        }
      }
    }
  }

  .lesson-dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }
}

// 动画效果
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

@keyframes shimmer {
  0% {
    background-position: -200px 0;
  }
  100% {
    background-position: calc(200px + 100%) 0;
  }
}

// 响应式设计
@media (max-width: 1200px) {
  .learning-path-container {
    .career-goals-grid {
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    }
  }
}

@media (max-width: 768px) {
  .learning-path-container {
    padding: 15px;

    .page-header {
      flex-direction: column;
      gap: 20px;
      text-align: center;

      .page-title {
        font-size: 24px;
      }
    }

    .career-goals-grid {
      grid-template-columns: 1fr;
    }

    .path-info {
      flex-direction: column;
      gap: 20px;
      text-align: center;
    }

    .lessons-track {
      flex-direction: column;
      align-items: center;

      .lesson-connector {
        display: none;
      }
    }

    .stage-achievements {
      grid-template-columns: 1fr;
    }

    .progress-stats {
      flex-direction: column;
      gap: 15px;
    }
  }
}

// Element UI 组件样式覆盖
::v-deep {
  .el-button--primary {
    background: linear-gradient(45deg, #667eea, #764ba2);
    border: none;

    &:hover {
      background: linear-gradient(45deg, #5a67d8, #6b46c1);
    }
  }

  .el-select .el-input__inner {
    border-radius: 8px;

    &:focus {
      border-color: #667eea;
    }
  }

  .el-tag {
    border-radius: 6px;
  }

  .el-progress-bar__outer {
    border-radius: 6px;
  }

  .el-progress-bar__inner {
    border-radius: 6px;
  }

  .el-divider__text {
    background: rgba(255, 255, 255, 0.95);
    color: #666;
    font-weight: 600;
  }
}
</style>
