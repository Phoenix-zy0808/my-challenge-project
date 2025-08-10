// src/utils/MathPathConverter.js
export class MathPathConverter {
  // 将JSON数据转换为学习阶段格式
  convertJsonToStages(jsonData) {
    const mathData = this.findMathSection(jsonData)
    if (!mathData || !mathData.children) {
      return []
    }

    return mathData.children.map((section, index) => {
      return {
        id: index + 1,
        title: section.name,
        description: section.content?.desc || `${section.name}的核心知识点学习`,
        completed: index === 0, // 第一个阶段标记为已完成（示例）
        current: index === 1, // 第二个阶段标记为当前进行
        locked: index > 1, // 其他阶段标记为锁定
        lessons: this.convertToLessons(section.children || [], index),
        skills: this.extractSkills(section),
        expReward: 100 + index * 50,
        certificate: `${section.name}认证`,
        knowledgeGraph: this.buildKnowledgeGraph(section), // 知识图谱数据
        totalNodes: this.countNodes(section), // 总知识点数
        completedNodes: index === 0 ? this.countNodes(section) : 0 // 已完成知识点数
      }
    })
  }

  // 查找考研数学部分
  findMathSection(data) {
    if (Array.isArray(data.children)) {
      for (const child of data.children) {
        if (child.name === '考研数学') {
          return child
        }
      }
    }
    return null
  }

  // 转换为课程数据
  convertToLessons(children, stageIndex) {
    return children.slice(0, 4).map((child, index) => {
      const lessonId = `${stageIndex + 1}-${index + 1}`
      return {
        id: lessonId,
        title: child.name,
        duration: this.estimateDuration(child),
        type: this.getLessonType(child),
        completed: stageIndex === 0 && index < 2,
        current: stageIndex === 1 && index === 0,
        locked: stageIndex > 1 || (stageIndex === 1 && index > 0),
        progress: stageIndex === 1 && index === 0 ? 60 : 0,
        description: child.content?.desc || `学习${child.name}的核心概念和方法`,
        difficulty: Math.floor(Math.random() * 5) + 1,
        resources: this.generateResources(child),
        subTopics: this.extractSubTopics(child.children || []),
        links: this.parseLinks(child.content?.link || '')
      }
    })
  }

  // 构建知识图谱数据
  buildKnowledgeGraph(section) {
    const nodes = []
    const links = []

    // 添加根节点
    nodes.push({
      id: section.name,
      name: section.name,
      type: 'root',
      level: 0,
      size: 30,
      x: 400, // 初始位置
      y: 300
    })

    // 递归添加子节点
    this.addGraphNodes(section.children || [], section.name, nodes, links, 1)

    return { nodes, links }
  }

  // 递归添加图谱节点
  addGraphNodes(children, parentId, nodes, links, level) {
    children.forEach((child, index) => {
      const nodeId = `${parentId}_${index}`

      nodes.push({
        id: nodeId,
        name: child.name.length > 15 ? child.name.substring(0, 15) + '...' : child.name,
        fullName: child.name,
        type: level === 1 ? 'chapter' : 'topic',
        level: level,
        size: Math.max(20 - level * 3, 8),
        description: child.content?.desc || '',
        links: this.parseLinks(child.content?.link || '')
      })

      links.push({
        source: parentId,
        target: nodeId,
        type: 'hierarchy'
      })

      // 递归处理子节点（限制层级避免过于复杂）
      if (level < 3 && child.children && child.children.length > 0) {
        this.addGraphNodes(
          child.children.slice(0, 5), // 每层最多5个子节点
          nodeId,
          nodes,
          links,
          level + 1
        )
      }
    })
  }

  // 工具方法
  estimateDuration(node) {
    const nodeCount = this.countNodes(node)
    if (nodeCount <= 5) return '1-2小时'
    if (nodeCount <= 10) return '2-3小时'
    if (nodeCount <= 20) return '3-4小时'
    return '4-6小时'
  }

  getLessonType(node) {
    const name = node.name
    if (name.includes('定理') || name.includes('概念')) return '理论课'
    if (name.includes('应用') || name.includes('实例')) return '实践课'
    if (name.includes('综合') || name.includes('分析')) return '综合课'
    return '基础课'
  }

  extractSkills(section) {
    const skills = []
    const name = section.name

    if (name.includes('积分')) skills.push('积分计算', '积分应用')
    if (name.includes('二次型')) skills.push('二次型', '矩阵分析')
    if (name.includes('函数')) skills.push('函数分析', '极值问题')
    if (name.includes('向量')) skills.push('向量运算', '线性代数')

    return skills.length > 0 ? skills : ['数学建模', '逻辑推理', '问题求解']
  }

  generateResources(node) {
    return [
      `${node.name}理论讲解`,
      `${node.name}练习题集`,
      `${node.name}应用案例`,
      '在线答疑社区'
    ]
  }

  extractSubTopics(children) {
    return children.slice(0, 6).map(child => ({
      name: child.name,
      description: child.content?.desc || `${child.name}相关内容`,
      completed: false
    }))
  }

  parseLinks(linkStr) {
    try {
      if (!linkStr) return {}
      return JSON.parse(linkStr)
    } catch {
      return {}
    }
  }

  countNodes(node) {
    if (!node.children || node.children.length === 0) {
      return 1
    }
    return 1 + node.children.reduce((sum, child) => sum + this.countNodes(child), 0)
  }

  // 生成树形数据
  generateTreeData(stages) {
    return stages.map(stage => ({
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
  }
}

export default MathPathConverter
