/**
 * Created by PanJiaChen on 16/11/18.
 */

// 🔽 保留你原有的所有工具函数 🔽

/**
 * Parse the time to string
 * @param {(Object|string|number)} time
 * @param {string} cFormat
 * @returns {string | null}
 */
export function parseTime(time, cFormat) {
  if (arguments.length === 0 || !time) {
    return null
  }
  const format = cFormat || '{y}-{m}-{d} {h}:{i}:{s}'
  let date
  if (typeof time === 'object') {
    date = time
  } else {
    if ((typeof time === 'string')) {
      if ((/^[0-9]+$/.test(time))) {
        // support "1548221490638"
        time = parseInt(time)
      } else {
        // support safari
        // https://stackoverflow.com/questions/4310953/invalid-date-in-safari
        time = time.replace(new RegExp(/-/gm), '/')
      }
    }

    if ((typeof time === 'number') && (time.toString().length === 10)) {
      time = time * 1000
    }
    date = new Date(time)
  }
  const formatObj = {
    y: date.getFullYear(),
    m: date.getMonth() + 1,
    d: date.getDate(),
    h: date.getHours(),
    i: date.getMinutes(),
    s: date.getSeconds(),
    a: date.getDay()
  }
  const time_str = format.replace(/{([ymdhisa])+}/g, (result, key) => {
    const value = formatObj[key]
    // Note: getDay() returns 0 on Sunday
    if (key === 'a') { return ['日', '一', '二', '三', '四', '五', '六'][value ] }
    return value.toString().padStart(2, '0')
  })
  return time_str
}

/**
 * @param {number} time
 * @param {string} option
 * @returns {string}
 */
export function formatTime(time, option) {
  if (('' + time).length === 10) {
    time = parseInt(time) * 1000
  } else {
    time = +time
  }
  const d = new Date(time)
  const now = Date.now()

  const diff = (now - d) / 1000

  if (diff < 30) {
    return '刚刚'
  } else if (diff < 3600) {
    // less 1 hour
    return Math.ceil(diff / 60) + '分钟前'
  } else if (diff < 3600 * 24) {
    return Math.ceil(diff / 3600) + '小时前'
  } else if (diff < 3600 * 24 * 2) {
    return '1天前'
  }
  if (option) {
    return parseTime(time, option)
  } else {
    return (
      d.getMonth() +
      1 +
      '月' +
      d.getDate() +
      '日' +
      d.getHours() +
      '时' +
      d.getMinutes() +
      '分'
    )
  }
}

/**
 * @param {string} url
 * @returns {Object}
 */
export function getQueryObject(url) {
  url = url == null ? window.location.href : url
  const search = url.substring(url.lastIndexOf('?') + 1)
  const obj = {}
  const reg = /([^?&=]+)=([^?&=]*)/g
  search.replace(reg, (rs, $1, $2) => {
    const name = decodeURIComponent($1)
    let val = decodeURIComponent($2)
    val = String(val)
    obj[name] = val
    return rs
  })
  return obj
}

/**
 * @param {string} input value
 * @returns {number} output value
 */
export function byteLength(str) {
  // returns the byte length of an utf8 string
  let s = str.length
  for (var i = str.length - 1; i >= 0; i--) {
    const code = str.charCodeAt(i)
    if (code > 0x7f && code <= 0x7ff) s++
    else if (code > 0x7ff && code <= 0xffff) s += 2
    if (code >= 0xDC00 && code <= 0xDFFF) i--
  }
  return s
}

/**
 * @param {Array} actual
 * @returns {Array}
 */
export function cleanArray(actual) {
  const newArray = []
  for (let i = 0; i < actual.length; i++) {
    if (actual[i]) {
      newArray.push(actual[i])
    }
  }
  return newArray
}

/**
 * @param {Object} json
 * @returns {Array}
 */
export function param(json) {
  if (!json) return ''
  return cleanArray(
    Object.keys(json).map(key => {
      if (json[key] === undefined) return ''
      return encodeURIComponent(key) + '=' + encodeURIComponent(json[key])
    })
  ).join('&')
}

/**
 * @param {string} url
 * @returns {Object}
 */
export function param2Obj(url) {
  const search = decodeURIComponent(url.split('?')[1]).replace(/\+/g, ' ')
  if (!search) {
    return {}
  }
  const obj = {}
  const searchArr = search.split('&')
  searchArr.forEach(v => {
    const index = v.indexOf('=')
    if (index !== -1) {
      const name = v.substring(0, index)
      const val = v.substring(index + 1, v.length)
      obj[name] = val
    }
  })
  return obj
}

/**
 * @param {string} val
 * @returns {string}
 */
export function html2Text(val) {
  const div = document.createElement('div')
  div.innerHTML = val
  return div.textContent || div.innerText
}

/**
 * Merges two objects, giving the last one precedence
 * @param {Object} target
 * @param {(Object|Array)} source
 * @returns {Object}
 */
export function objectMerge(target, source) {
  if (typeof target !== 'object') {
    target = {}
  }
  if (Array.isArray(source)) {
    return source.slice()
  }
  Object.keys(source).forEach(property => {
    const sourceProperty = source[property]
    if (typeof sourceProperty === 'object') {
      target[property] = objectMerge(target[property], sourceProperty)
    } else {
      target[property] = sourceProperty
    }
  })
  return target
}

/**
 * @param {HTMLElement} element
 * @param {string} className
 */
export function toggleClass(element, className) {
  if (!element || !className) {
    return
  }
  let classString = element.className
  const nameIndex = classString.indexOf(className)
  if (nameIndex === -1) {
    classString += '' + className
  } else {
    classString =
      classString.substr(0, nameIndex) +
      classString.substr(nameIndex + className.length)
  }
  element.className = classString
}

/**
 * @param {string} type
 * @returns {Date}
 */
export function getTime(type) {
  if (type === 'start') {
    return new Date().getTime() - 3600 * 1000 * 24 * 90
  } else {
    return new Date(new Date().toDateString())
  }
}

/**
 * @param {Function} func
 * @param {number} wait
 * @param {boolean} immediate
 * @return {*}
 */
export function debounce(func, wait, immediate) {
  let timeout, args, context, timestamp, result

  const later = function() {
    // 据上一次触发时间间隔
    const last = +new Date() - timestamp

    // 上次被包装函数被调用时间间隔 last 小于设定时间间隔 wait
    if (last < wait && last > 0) {
      timeout = setTimeout(later, wait - last)
    } else {
      timeout = null
      // 如果设定为immediate===true，因为开始边界已经调用过了此处无需调用
      if (!immediate) {
        result = func.apply(context, args)
        if (!timeout) context = args = null
      }
    }
  }

  return function(...args) {
    context = this
    timestamp = +new Date()
    const callNow = immediate && !timeout
    // 如果延时不存在，重新设定延时
    if (!timeout) timeout = setTimeout(later, wait)
    if (callNow) {
      result = func.apply(context, args)
      context = args = null
    }

    return result
  }
}

/**
 * This is just a simple version of deep copy
 * Has a lot of edge cases bug
 * If you want to use a perfect deep copy, use lodash's _.cloneDeep
 * @param {Object} source
 * @returns {Object}
 */
export function deepClone(source) {
  if (!source && typeof source !== 'object') {
    throw new Error('error arguments', 'deepClone')
  }
  const targetObj = source.constructor === Array ? [] : {}
  Object.keys(source).forEach(keys => {
    if (source[keys] && typeof source[keys] === 'object') {
      targetObj[keys] = deepClone(source[keys])
    } else {
      targetObj[keys] = source[keys]
    }
  })
  return targetObj
}

/**
 * @param {Array} arr
 * @returns {Array}
 */
export function uniqueArr(arr) {
  return Array.from(new Set(arr))
}

/**
 * @returns {string}
 */
export function createUniqueString() {
  const timestamp = +new Date() + ''
  const randomNum = parseInt((1 + Math.random()) * 65536) + ''
  return (+(randomNum + timestamp)).toString(32)
}

/**
 * Check if an element has a class
 * @param {HTMLElement} elm
 * @param {string} cls
 * @returns {boolean}
 */
export function hasClass(ele, cls) {
  return !!ele.className.match(new RegExp('(\\s|^)' + cls + '(\\s|$)'))
}

/**
 * Add class to element
 * @param {HTMLElement} elm
 * @param {string} cls
 */
export function addClass(ele, cls) {
  if (!hasClass(ele, cls)) ele.className += ' ' + cls
}

/**
 * Remove class from element
 * @param {HTMLElement} elm
 * @param {string} cls
 */
export function removeClass(ele, cls) {
  if (hasClass(ele, cls)) {
    const reg = new RegExp('(\\s|^)' + cls + '(\\s|$)')
    ele.className = ele.className.replace(reg, ' ')
  }
}

// 🔽 以下是新增的学习路径相关工具类 🔽

/**
 * 高数学习路径数据转换器
 * 用于将JSON数据转换为学习阶段格式
 */
export { default as MathPathConverter } from './MathPathConverter'

// 图谱相关工具函数
export const graphUtils = {
  // 计算节点之间的距离
  calculateDistance(node1, node2) {
    const dx = node1.x - node2.x
    const dy = node1.y - node2.y
    return Math.sqrt(dx * dx + dy * dy)
  },

  // 获取节点颜色
  getNodeColor(nodeType) {
    const colors = {
      'root': '#667eea',
      'chapter': '#4ecdc4',
      'topic': '#45b7d1',
      'default': '#96ceb4'
    }
    return colors[nodeType] || colors.default
  },

  // 生成随机位置
  generateRandomPosition(width, height) {
    return {
      x: Math.random() * width,
      y: Math.random() * height
    }
  },

  // 格式化节点名称（截断过长的名称）
  formatNodeName(name, maxLength = 15) {
    if (name.length <= maxLength) return name
    return name.substring(0, maxLength) + '...'
  }
}

// 树形数据处理工具
export const treeUtils = {
  // 遍历树形数据
  traverseTree(nodes, callback) {
    nodes.forEach(node => {
      callback(node)
      if (node.children && node.children.length > 0) {
        this.traverseTree(node.children, callback)
      }
    })
  },

  // 查找节点
  findNode(nodes, predicate) {
    for (const node of nodes) {
      if (predicate(node)) {
        return node
      }
      if (node.children && node.children.length > 0) {
        const found = this.findNode(node.children, predicate)
        if (found) return found
      }
    }
    return null
  },

  // 统计节点数量
  countNodes(nodes, filter = () => true) {
    let count = 0
    this.traverseTree(nodes, node => {
      if (filter(node)) count++
    })
    return count
  },

  // 获取所有叶子节点
  getLeafNodes(nodes) {
    const leafNodes = []
    this.traverseTree(nodes, node => {
      if (!node.children || node.children.length === 0) {
        leafNodes.push(node)
      }
    })
    return leafNodes
  },

  // 计算树的深度
  getTreeDepth(nodes) {
    let maxDepth = 0

    function calculateDepth(nodes, currentDepth = 0) {
      nodes.forEach(node => {
        maxDepth = Math.max(maxDepth, currentDepth + 1)
        if (node.children && node.children.length > 0) {
          calculateDepth(node.children, currentDepth + 1)
        }
      })
    }

    calculateDepth(nodes)
    return maxDepth
  }
}

// 学习进度计算工具
export const progressUtils = {
  // 计算整体进度
  calculateOverallProgress(stages) {
    if (!stages || stages.length === 0) return 0

    const totalLessons = stages.reduce((sum, stage) =>
      sum + (stage.lessons ? stage.lessons.length : 0), 0)

    const completedLessons = stages.reduce((sum, stage) =>
      sum + (stage.lessons ? stage.lessons.filter(l => l.completed).length : 0), 0)

    return totalLessons > 0 ? Math.round((completedLessons / totalLessons) * 100) : 0
  },

  // 计算阶段进度
  calculateStageProgress(stage) {
    if (!stage.lessons || stage.lessons.length === 0) return 0

    const completedLessons = stage.lessons.filter(l => l.completed).length
    return Math.round((completedLessons / stage.lessons.length) * 100)
  },

  // 生成进度统计
  generateProgressStats(stages) {
    const stats = {
      totalStages: stages.length,
      completedStages: stages.filter(s => s.completed).length,
      totalLessons: 0,
      completedLessons: 0,
      totalKnowledgePoints: 0,
      completedKnowledgePoints: 0
    }

    stages.forEach(stage => {
      if (stage.lessons) {
        stats.totalLessons += stage.lessons.length
        stats.completedLessons += stage.lessons.filter(l => l.completed).length
      }

      stats.totalKnowledgePoints += stage.totalNodes || 0
      stats.completedKnowledgePoints += stage.completedNodes || 0
    })

    return {
      ...stats,
      overallProgress: stats.totalLessons > 0
        ? Math.round((stats.completedLessons / stats.totalLessons) * 100) : 0,
      knowledgeProgress: stats.totalKnowledgePoints > 0
        ? Math.round((stats.completedKnowledgePoints / stats.totalKnowledgePoints) * 100) : 0
    }
  }
}

// 数据格式化工具（扩展原有的时间格式化功能）
export const formatUtils = {
  // 格式化时长
  formatDuration(minutes) {
    if (minutes < 60) return `${minutes}分钟`
    const hours = Math.floor(minutes / 60)
    const remainingMinutes = minutes % 60
    return remainingMinutes > 0 ? `${hours}小时${remainingMinutes}分钟` : `${hours}小时`
  },

  // 格式化数字
  formatNumber(num) {
    if (num >= 1000) {
      return (num / 1000).toFixed(1) + 'k'
    }
    return num.toString()
  },

  // 格式化百分比
  formatPercentage(value, total) {
    if (total === 0) return '0%'
    return Math.round((value / total) * 100) + '%'
  },

  // 格式化学习难度
  formatDifficulty(level) {
    const difficulties = ['', '入门', '简单', '中等', '困难', '专家']
    return difficulties[level] || '中等'
  },

  // 格式化课程类型
  formatLessonType(type) {
    const types = {
      'theory': '理论课',
      'practice': '实践课',
      'project': '项目课',
      'exam': '考试',
      'review': '复习课'
    }
    return types[type] || type
  }
}

// 学习数据本地存储工具（基于现有项目可能需要的功能）
export const learningStorageUtils = {
  // 保存学习进度
  saveLearningProgress(userId, progressData) {
    const key = `learning_progress_${userId}`
    const data = {
      ...progressData,
      lastUpdated: new Date().toISOString()
    }
    localStorage.setItem(key, JSON.stringify(data))
  },

  // 获取学习进度
  getLearningProgress(userId) {
    const key = `learning_progress_${userId}`
    const data = localStorage.getItem(key)
    return data ? JSON.parse(data) : null
  },

  // 清除学习进度
  clearLearningProgress(userId) {
    const key = `learning_progress_${userId}`
    localStorage.removeItem(key)
  },

  // 保存学习偏好设置
  saveLearningPreferences(userId, preferences) {
    const key = `learning_preferences_${userId}`
    localStorage.setItem(key, JSON.stringify(preferences))
  },

  // 获取学习偏好设置
  getLearningPreferences(userId) {
    const key = `learning_preferences_${userId}`
    const data = localStorage.getItem(key)
    return data ? JSON.parse(data) : null
  }
}

// 数学公式渲染辅助工具（如果需要支持数学公式显示）
export const mathFormulaUtils = {
  // 转义数学公式中的特殊字符
  escapeMathFormula(formula) {
    return formula
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#x27;')
  },

  // 检测是否包含数学公式
  containsMathFormula(text) {
    return /\$.*?\$|\\\(.*?\\\)|\\\[.*?\\\]/.test(text)
  },

  // 格式化数学表达式显示
  formatMathExpression(expression) {
    // 简单的数学表达式格式化
    return expression
      .replace(/\^(\w+)/g, '<sup>$1</sup>')
      .replace(/_(\w+)/g, '<sub>$1</sub>')
      .replace(/\*/g, '×')
      .replace(/\//g, '÷')
  }
}
