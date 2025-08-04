// api/diagnosis.js - 诊断相关的API调用

// API配置
const API_CONFIG = {
  BASE_URL: 'http://localhost:8080/api',
  ENDPOINTS: {
    DIAGNOSE: '/diagnosis/analyze',
    HISTORY: '/diagnosis/history',
    SAVE_RESULT: '/diagnosis/save'
  }
}

// 发送诊断请求到后端
export const diagnosisRequest = async(diagnosisData) => {
  try {
    const response = await fetch(`${API_CONFIG.BASE_URL}${API_CONFIG.ENDPOINTS.DIAGNOSE}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        symptoms: diagnosisData.symptoms,
        answers: diagnosisData.answers,
        patientInfo: diagnosisData.patientInfo,
        timestamp: new Date().toISOString()
      })
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    return await response.json()
  } catch (error) {
    console.error('诊断请求失败:', error)
    throw error
  }
}

// 模拟API响应（开发阶段使用）
export const mockResponse = (diagnosisData) => {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        success: true,
        data: {
          diagnosis: '根据症状分析，可能是普通感冒',
          confidence: 0.85,
          recommendations: [
            '多休息，保证充足睡眠',
            '多喝温水',
            '如症状持续或加重，请及时就医'
          ],
          severity: '轻度',
          followUp: '3-5天后复查'
        }
      })
    }, 2000)
  })
}
