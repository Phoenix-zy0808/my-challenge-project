import base64
import json
import logging
import re
import sys
from http import HTTPStatus
from pathlib import Path
from typing import Any, Dict, List, Optional
import dashscope
import zhipuai
import cv2
import numpy as np
import io
import urllib.parse
from PIL import Image
import hashlib
from collections import Counter
from scipy.ndimage import rotate
from jinja2 import Environment, FileSystemLoader
from datetime import datetime

# ==============================================================================
# --- 1. 配置与初始化 ---
# ==============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


class Config:
    """存放所有全局配置和常量"""
    # --- API & 模型配置 ---
    # 通义千问 (用于视觉识别)
    DASHSCOPE_API_KEY = "sk-d124a4daa1f94b0ebcfa9d386976ebfc"
    QWEN_VL_MODEL = 'qwen-vl-max'
    QWEN_API_TIMEOUT = 120

    # 智谱AI (用于文本深度分析与学科分类)
    ZHIPU_API_KEY = "12fb9f0f6f4546c7b4963f67e6562676.wLP2iS1FZ6ugZzOW"
    GLM4_MODEL = 'glm-4.5'
    GLM4_API_TIMEOUT = 240

    # --- 文件与目录配置 ---
    REPORT_FILENAME_SUFFIX = "_深度诊断报告.html"
    ERROR_LOG_DIR = "error_logs"
    LOGBOOK_SUFFIX = "_错题本.html"
    INTERNAL_DATA_DIR = ".logbook_data"

    # --- JSON & 报告模板中的常量 ---
    KEY_QUESTION_NUMBER = "question_number"
    KEY_QUESTION_TEXT = "question_text"
    KEY_STUDENT_ANSWER = "student_answer"
    KEY_CORRECT_ANSWER = "correct_answer"
    KEY_KNOWLEDGE_POINTS = "knowledge_points"
    KEY_WEAKNESS_SUMMARY = "weakness_summary"
    KEY_LEARNING_SUGGESTIONS = "learning_suggestions"


# ==============================================================================
# --- 2. Prompt模板常量 ---
# ==============================================================================

QWEN_SYSTEM_PROMPT = {
    "role": "system",
    "content": [{
        "text": "你是一个有“规则洁癖”的AI审查员。你的核心使命是严格、精确地执行用户定义的规则来分类试卷标记。你必须100%遵循以下定义的规则，不带任何猜测或自由发挥。"}]
}

QWEN_USER_PROMPT_TEMPLATE = """
请仔细分析这张试卷图片，以最高精度执行以下任务，确保结果的完整性和准确性。
**【黄金准则：必须100%遵循的判断逻辑】**
这是你判断的唯一依据，必须严格按1->2->3顺序执行：
1.  **识别正误标记（最重要）**: 仔细查看图片中的每一道题，对每道题旁边的红色标记进行判断：
    -**错误标记 (必须提取)**：看到以下这种标记，意味着题目是**错误**的，一定要提取它。
        -任何形态的**红色叉号 (❌)**。 
        -**红色单条斜杠 (\)**。
        -**红色问号（?）**。
        -**红色圆圈(⭕)或椭圆**。无论是否闭合、巨大或微小，只要它圈住了学生手写答案，都视为错误。
    -**正确标记 (必须忽略)**：任何形态的**红色对勾 (✔)**。看到这种标记，意味着题目是**正确**的，立即**跳过**这道题，绝对不能提取它。
    -**特别注意**：错误标记**通常**直接画在**学生手写答案（公式、字母或数字）上**，但也可能出现在学生手写答案的**紧邻位置（如旁边或下方）**。
    -任何不属于上述两种情况的标记：**优先忽略**，**避免将正确误判为错误**。
2.  **提取错题信息**: 对于你找到的**每一道**错题，提取以下信息：
    -**题号**：以数字开头、并带有标点符号的印刷体序号。例如："1."、"2、"、"12. (10分)"。
        - **第一优先级 (左侧)**: 查看错误标记所在行的 **最左边** 是否有题号。
        - **第二优先级 (左上方)**: 如果左侧没有，再查看错误标记的 **左上方紧邻位置** 是否有题号。
    -**完整、无遗漏地抄录**印刷体题目文本。如果题目是选择题，必须包含所有选项（A、B、C、D等）的完整内容，同时**一定要保留其原始换行**。
    -**尽可能完整地抄录学生手写的原始答案**。如果一个题目没有任何手写答案，此字段的值**必须是空字符串`""`**。
        - 对于**选择题**，学生的手写答案通常是单个字母（如 A, B, C, D）。
        - 对于**填空题**，学生的手写答案通常写在题目的下划线 `____` 上方或附近。
3.  **格式化输出**: 
    -必须以一个单一的、完整的JSON对象返回你的结果。
    -在生成最终JSON前，请再次检查，确保你已经无遗漏地识别了图片中**所有**红色错误标记对应的错题，同时确保其中**绝对不包含**任何红色对勾 (✔)的题目。
    -JSON结构如下（不要包含任何额外的知识点分析或总结）：
{
  "error_analysis": [
    {
      "question_number": "题号（如'4'或'6'）",
      "question_text": "完整的错题题目文本，包含所有选项（选择题）",
      "student_answer": "学生手写的原始答案"
    }
  ]
}
如果根据【黄金准则】确认未发现任何明确的错误标记，则返回一个空的 "error_analysis" 数组。
"""


def get_qwen_user_prompt(image_base64: str) -> dict:
    """生成Qwen-VL的用户Prompt"""
    return {
        "role": "user",
        "content": [
            {"image": f"data:image/jpeg;base64,{image_base64}"},
            {"text": QWEN_USER_PROMPT_TEMPLATE}
        ]
    }


GLM4_SYSTEM_PROMPT = {
    "role": "system",
    "content": "你是一位精确的格式校对官，同时也是一位顶级的教学诊断专家和资深科目教师。你的任务是基于学生的一系列错题信息，进行深入、精准的分析，并提供专业的学习指导。请严格按照要求的JSON格式输出结果，不要在JSON之外添加任何解释性文字。"
}


def get_glm4_user_prompt(initial_data_json: str) -> str:
    """生成GLM-4的用户Prompt"""

    formula_format_rules = """
                **【公式格式规范 - 必须遵守】**
                - **所有行内公式必须用单个美元符号包裹。例如: `设函数为$f(x) = x^2$`**
                - **所有独立的、占一整行的公式块必须用双美元符号包裹。例如: `$$\\int x^2 dx = \\frac{1}{3}x^3 + C$$`**
                - **对于分段函数，请务必使用 `\\begin{cases} ... \\end{cases}` 环境，并将其包裹在 `$$...$$` 中。**
        """

    higher_math_knowledge_base = """
        **【高等数学知识点官方目录】**
        你必须严格从以下目录中选择最匹配的“章”和“节”的**内容名称**来构建知识点路径。
        - 函数与极限
          - 映射与函数
          - 数列的极限
          - 函数的极限
          - 无穷小与无穷大
          - 极限运算法则
          - 极限存在准则 两个重要极限
          - 无穷小的比较
          - 函数的连续性与间断点
          - 连续函数的运算与初等函数的连续性
          - 闭区间上连续函数的性质
        - 导数与微分
          - 导数概念
          - 函数的求导法则
          - 高阶导数
          - 隐函数及由参数方程所确定的函数的导数 相关变化率
          - 函数的微分
        - 微分中值定理与导数的应用
          - 微分中值定理
          - 洛必达法则
          - 泰勒公式
          - 函数的单调性与曲线的凹凸性
          - 函数的极值与最大值最小值
          - 函数图形的描绘
          - 曲率
          - 方程的近似解
        - 不定积分
          - 不定积分的概念与性质
          - 换元积分法
          - 分部积分法
          - 有理函数的积分
          - 积分表的使用
        - 定积分
          - 定积分的概念与性质
          - 微积分基本公式
          - 定积分的换元法和分部积分法
          - 反常积分
          - 反常积分的审敛法 Γ函数
        - 定积分的应用
          - 定积分的元素法
          - 定积分在几何学上的应用
          - 定积分在物理学上的应用
        - 微分方程
          - 微分方程的基本概念
          - 可分离变量的微分方程
          - 齐次方程
          - 一阶线性微分方程
          - 可降阶的高阶微分方程
          - 高阶线性微分方程
          - 常系数齐次线性微分方程
          - 常系数非齐次线性微分方程
          - 欧拉方程
          - 常系数线性微分方程组解法举例
        - 向量代数与空间解析几何
          - 向量及其线性运算
          - 数量积 向量积 混合积
          - 平面及其方程
          - 空间直线及其方程
          - 曲面及其方程
          - 空间曲线及其方程
        - 多元函数微分法及其应用
          - 多元函数的基本概念
          - 偏导数
          - 全微分
          - 多元复合函数的求导法则
          - 隐函数的求导公式
          - 多元函数微分学的几何应用
          - 方向导数与梯度
          - 多元函数的极值及其求法
          - 二元函数的泰勒公式
          - 最小二乘法
        - 重积分
          - 二重积分的概念与性质
          - 二重积分的计算法
          - 三重积分
          - 重积分的应用
          - 含参变量的积分
        - 曲线积分与曲面积分
          - 对弧长的曲线积分
          - 对坐标的曲线积分
          - 格林公式及其应用
          - 对面积的曲面积分
          - 对坐标的曲面积分
          - 高斯公式 通量与散度
          - 斯托克斯公式 环流量与旋度
        - 无穷级数
          - 常数项级数的概念和性质
          - 常数项级数的审敛法
          - 幂级数
          - 函数展开成幂级数
          - 函数的幂级数展开式的应用
          - 函数项级数的一致收敛性及一致收敛级数的基本性质
          - 傅里叶级数
          - 一般周期函数的傅里叶级数
        """

    return f"""
    以下是某位学生的一系列错题信息，格式为JSON。
    ```json
    {initial_data_json}
    ```
    你的任务分为清晰的两步，请严格按顺序执行：
    **第一步：格式校对**（极其重要）
    1.仔细检查{initial_data_json}中的 `question_text` 和 `student_answer` 字段，将这些字段中所有的**数学/物理公式和符号**都正确地转换为标准的LaTeX格式。
    2.严格按照【公式格式规范】{formula_format_rules}将所有的**数学/物理公式和符号**完美地包裹起来。

    **第二步：深度分析**
    **必须使用你在第一步中校对和格式化之后的文本**，来完成以下两项分析任务。 
    1.  **逐题深度分析 (`detailed_analysis`)**:
        你**必须**对**每一道错题**进行逐一分析，并为每一道题生成一个对应的JSON对象。**严禁省略任何一道错题**。对于每一道题，补充以下字段:
        - `question_text`:【重要】包含你**在第一步中校对和格式化之后**的完整题目文本。这将是最终报告中展示给用户的版本。
        - `student_answer`:【重要】包含你**在第一步中校对和格式化之后**的学生答案。这将是最终报告中展示给用户的版本。
        - `correct_answer`:为确保解答的严谨性和准确性，请严格遵循以下**“五步解题法”**来构建你的答案。同时，**你的所有数学/物理公式和符号输出，都必须严格遵守【公式格式规范】{formula_format_rules}。**
            - **第一步：[模型与原理]**
                - 首先，清晰地指出解决此题所需的核心**物理模型、数学定理、化学定律、工程原理或核心概念**。
                - 例如：“此题应用'理想气体状态方程'进行分析”、“本题的核心是利用'拉格朗日中值定理'”、“解此题的关键在于掌握'基尔霍夫电压定律'”。
            - **第二步：[核心方程与公式]**
                - 其次，完整地列出基于上述原理的所有**核心数学方程或关系式**。不要省略任何推导的起点。
            - **第三步：[分步推导与求解]**
                - 然后，进行**逻辑清晰、步骤完整**的推导或计算过程。每一步都应有简要的文字说明，解释这一步的目的。
                - 对于计算题，必须展示计算过程；对于证明题，必须展示推理链条。
            - **第四步：[结论与答案]**
                - 最后，给出明确的最终答案。
            - **第五步：[复盘与验证]**
                - **作为一个严谨的数学家或科学家，在完成推导后，要重新审视你从第一步到第四步的整个过程。
                - **检查是否存在逻辑跳跃、概念误用或计算错误。**
                - **进行一次独立的验证。** 例如：
                    - 对于代数方程，将你的解**代回原方程**进行检验。
                    - 对于矩阵求逆，思考一下你的结果乘以原矩阵**是否等于单位矩阵**。
                    - 对于物理问题，检查最终答案的**单位量纲是否正确**。
                - **在你的回答中，必须用一两句话简要描述你的验证方法、过程及结论。**

        - `knowledge_points`: 提炼这道题所考察的**最核心**的知识点（1-2个为宜），并按重要性排序。你的输出必须严格遵循以下**两步判断**和**格式规范**。
            **【第一步：判断学科】**
            根据题目内容，在你的“内心”判断这道题属于哪个主要学科。**学科必须从以下【预定义学科列表】中选择**。

            **【第二步：根据学科选择输出路径】**
            - **路径A：如果学科是“高等数学”**
              - 你**必须**严格从 **{higher_math_knowledge_base}【高等数学知识点官方目录】** 中选择最匹配的“章”和“节”的**内容名称**来构建知识点路径。**严禁自行编撰或使用目录之外的名称**。
              - 格式必须为: `学科/章名称/节名称`。
              - **(标准示例)**: `"高等数学/导数与微分/导数概念"`

            - **路径B：如果学科是“高等数学”之外的其他科目 (如'大学物理', '线性代数'等)**
              - 你**必须**从 **【预定义学科列表】** 中选择一个作为`学科`层级。
              - 然后，由你作为该领域的专家，自行总结出最合适的`章`和`节`的名称。
              - 格式同样必须为: `学科/章名称/节名称`。
              - **(标准示例)**: `"大学物理/电磁学/安培环路定理"`

            **【预定义学科列表】**
            ```
            [
              "高等数学",
              "线性代数",
              "概率论与数理统计",
              "大学物理",
              "电路分析基础",
              "模拟电子技术",
              "数字电子技术",
              "复变函数与积分变换",
              "大学英语"
            ]
            ```
            **【最终输出要求】**
            - 按重要性将最终生成的知识点路径字符串放入一个数组中。
            - **(最终输出示例)**: `["高等数学/微分方程/一阶线性微分方程", "高等数学/不定积分/换元积分法"]`

    2.  **全局归纳总结 (`overall_summary`)**:
        在完成**所有**错题的逐题分析后，综合所有错题信息，得出全局性、有深度的结论：
        - `weakness_summary`: 基于所有错题的知识点，**用1-2句话精准归纳出学生当前最主要的知识薄弱领域或能力缺陷**。
        - `learning_suggestions`: 基于上述 `weakness_summary` 的诊断，生成一个**具体、可执行、有针对性、有层次感**的学习闭环。你的建议必须严格遵循以下**“概念修复-刻意练习-迁移创造-巩固复习”四步法**。
            - **1. [概念修复]**:
                - **【目标】**: 搭建解决该问题的“最小可用知识体系”，修复核心概念漏洞。
                - **【要求】**: 提供一个具体的“知识修复”任务。这可以是：
                    - **制作“微型知识卡片”**: 只包含解决该问题所需的核心公式、定理和它的使用条件。
                    - **绘制“决策流程图”**: 将解题思路可视化，例如“看到XX积分 -> 检查对称性 -> ...”。
                    - **进行“错误模式分析”**: 对比正确解法和自己的错误解法，分析错误的类型（如，套错公式、忽略条件）。
                - **【验证标准】**: 完成卡片、流程图或分析报告的制作。
                - **(优质示例)**: "1. [概念修复]: 制作一张关于‘曲面积分对称性’的微型知识卡片。卡片必须包含三项内容：(a) 核心定理：`若积分区域Σ关于yOz平面对称，f(x,y,z)是关于x的奇函数，则∬_Σ f(x,y,z)dS = 0`；(b) 使用前提：`积分区域的对称性` 和 `被积函数的奇偶性` 必须同时满足；(c) 常见陷阱：`球体x^2+y^2+z^2=R^2`同时关于三个坐标平面对称，但被积函数如`x^2`是偶函数，不能应用此定理。"

            - **2. [刻意练习]**:
                - **【目标】**: 通过高质量的重复，将修复的知识转化为可自动调用的技能。
                - **【要求】**: 设计一个“解构-重组”式的练习任务。让学生不只是做题，而是有意识地模仿、拆解和复述专家的解题过程。
                    - **“影子训练法”**: 找一道典型例题，先盖住答案自己做一遍，然后对照答案，逐字逐句地模仿专家的解题思路和书写规范，重做一遍。
                    - **“无声讲解法”**: 在做题时，在脑中或纸上用自己的话“讲”出每一步的依据和目的。
                - **【验证标准】**: 能够不看答案，独立、正确、且规范地完成一道同类型的“克隆题”。
                - **(优质示例)**: "2. [刻意练习]: 找一道教材上使用对称性的例题，使用‘影子训练法’：首先，盖住解答，自己尝试做一遍。然后，打开解答，用红笔在你的草稿旁批注出每一步与标准答案的差异（无论是思路、公式还是规范性）。最后，合上书，找一道同类型的课后习题，确保能独立、完美地复现标准解题过程。"

            - **3. [迁移创造]**:
                - **【目标】**: 将内化的技能应用到更广泛的场景，并将其纳入自己整体的知识网络。
                - **【要求】**: 设计一个挑战性的、开放式的任务，驱动学生思考知识的边界和联系。
                    - **“逆向工程”**: 让学生自己出题。“请构造一个第一类曲面积分问题，使其最终结果为0，但不能简单地使用奇函数对称性。”
                    - **“知识串联”**: 引导学生思考该知识点与其他知识点的联系。“对称性思想在定积分、二重积分和三重积分中是如何体现的？它们之间的异同点是什么？”
                    - **“适用性辨析”**: 提出一个边界情况，让学生判断和解释。“如果积分曲面只是上半球面，对称性还能使用吗？为什么？”
                - **【验证标准】**: 完成出题、知识点对比分析报告或辨析题的解答。
                - **(优质示例)**: "3. [迁移创造]: 完成以下两个挑战，将知识内化为智慧：(a) [知识串联]：写一份简短报告，对比‘定积分中的对称性’和‘曲面积分中的对称性’，说明它们的共同核心思想和应用前提的差异。(b) [逆向工程]：请你构造一道新的曲面积分题，其积分曲面是一个正方体表面，通过巧妙设计被积函数，使得六个面积分中有四项可以通过对称性直接判为0，另外两项可以合并计算。"

            - **4. [巩固复习]**:
                - **【目标】**: 依据艾宾浩斯遗忘曲线，建立科学的复习计划，将短期学习成果转化为长期、稳固的记忆。
                - **【要求】**: 提供一个明确的、基于“间隔重复”理论的复习时间表。
                - **【验证标准】**: 在指定的时间点完成复习任务。
                - **(优质示例)**: "4. [巩固复习]: 为了对抗遗忘，请将你在第1步制作的‘知识卡片’和在第2步做对的‘克隆题’放入你的错题本中，并严格按照以下时间点进行快速回顾：24小时后、3天后、1周后和1个月后。复习时，请遮住答案，尝试‘主动回忆’，确保能回忆起核心概念和解题步骤。"

    **输出要求**:
    请将你的所有分析结果，整合到一个单一的、完整的JSON对象中返回。JSON结构必须如下所示：

    {{
      "detailed_analysis": [
        {{
          "question_number": "原始题号",
          "question_text": "【这是你校对和格式化之后的完整题目文本】",
          "student_answer": "【这是你校对和格式化之后的学生答案】",
          "correct_answer": "第一步：[模型与原理]\\n第二步：[核心方程与公式]\\n第三步：[分步推导与求解]\\n第四步：[结论与答案]\\n第五步：[反思与验证]",
          "knowledge_points": ["学科/章名称/节名称"]
        }}
      ],
      "overall_summary": {{
        "weakness_summary": "对学生整体薄弱环节的总结",
        "learning_suggestions": [
          "1. [概念修复]:...",
          "2. [刻意练习]:...",
          "3. [迁移创造]:...",
          "4. [巩固复习]:..."
        ]
      }}
    }}
    """


# ==============================================================================
# --- 3. 自定义异常 & 图像预处理  ---
# ==============================================================================
class AnalysisError(Exception):
    """自定义异常，用于在分析流程中清晰地表示失败。"""
    pass


def deskew_image(image_data: bytes) -> bytes | None:
    """
    使用两步走的“粗调+精调”投影轮廓法，进行生产级别的、鲁棒的倾斜校正。
    能够处理大角度倾斜。
    """
    print("--- 步骤1：正在尝试倾斜校正 (粗调+精调) ---")
    try:
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            print("❌ OpenCV无法解码图像数据。")
            return None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

        # --- 第一步：粗调 (Coarse Tuning) ---
        # 在一个大的角度范围内，用一个较大的步长，快速找到一个大致正确的角度。
        # 这里我们搜索 -45 到 45 度，因为超过45度的倾斜通常可以通过旋转90度解决。
        coarse_angles = np.arange(-45, 45.1, 1)  # 步长为 1 度
        coarse_scores = []
        for angle in coarse_angles:
            rotated_thresh = rotate(thresh, angle, reshape=False, order=0)
            hist = np.sum(rotated_thresh, axis=1)  # type: ignore
            score = np.sum((hist[1:] - hist[:-1]) ** 2)
            coarse_scores.append(score)

        coarse_best_angle = float(coarse_angles[np.argmax(coarse_scores)])
        print(f"粗调阶段找到的最佳角度: {coarse_best_angle:.2f} 度")

        # --- 第二步：精调 (Fine Tuning) ---
        # 在粗调找到的最佳角度附近，用一个很小的步长，进行精确搜索。
        fine_angles = np.arange(coarse_best_angle - 1, coarse_best_angle + 1.01, 0.1)  # 步长为 0.1 度
        fine_scores = []
        for angle in fine_angles:
            rotated_thresh = rotate(thresh, angle, reshape=False, order=0)
            hist = np.sum(rotated_thresh, axis=1)  # type: ignore
            score = np.sum((hist[1:] - hist[:-1]) ** 2)
            fine_scores.append(score)

        final_best_angle = float(fine_angles[np.argmax(fine_scores)])

        if abs(final_best_angle) < 0.1:  # 阈值可以根据需要调整
            print(f"最终最佳校正角度: {final_best_angle:.2f} 度，角度过小，无需校正。")
            return image_data

        print(f"最终最佳校正角度: {final_best_angle:.2f} 度，正在校正...")

        (h, w) = img.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, final_best_angle, 1.0)

        rotated_color_img = cv2.warpAffine(img, M, (w, h),
                                           flags=cv2.INTER_CUBIC,
                                           borderMode=cv2.BORDER_CONSTANT,
                                           borderValue=(255, 255, 255))

        is_success, buffer = cv2.imencode(".jpg", rotated_color_img)
        if is_success:
            return buffer.tobytes()
        else:
            print("❌ 倾斜校正后重新编码为JPEG失败。")
            return None

    except Exception as e:
        print(f"❌ 倾斜校正时发生未知错误: {e}")
        return None


def enhance_red_marks(image_data: bytes) -> bytes | None:
    """
    对图像数据进行红色增强。
    """
    print("--- 步骤2：正在增强红色标记 ---")
    try:
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            print("❌ (红色增强) OpenCV无法解码图像数据。")
            return None

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # 定义红色的两个范围
        lower_red1 = np.array([0, 70, 50])
        upper_red1 = np.array([10, 255, 255])
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)

        lower_red2 = np.array([170, 70, 50])
        upper_red2 = np.array([180, 255, 255])
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

        # 合并两个范围的掩码
        red_mask = cv2.bitwise_or(mask1, mask2)

        # 将红色区域的饱和度和亮度设为最大值
        hsv[:, :, 1] = np.where(red_mask > 0, 255, hsv[:, :, 1])
        hsv[:, :, 2] = np.where(red_mask > 0, 255, hsv[:, :, 2])

        enhanced_img_bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

        is_success, buffer = cv2.imencode(".jpg", enhanced_img_bgr)
        if is_success:
            return buffer.tobytes()
        else:
            print("❌ 红色增强后重新编码为JPEG失败。")
            return None

    except Exception as e:
        print(f"❌ 红色增强时发生未知错误: {e}")
        return None


def compress_image_data(image_data: bytes, max_size_kb=3900, resize_threshold_w=3000) -> bytes | None:
    """
    智能压缩图像数据。如果图像已经足够小，则不进行任何操作。
    """
    print("--- 步骤3：正在检查并按需压缩图片 ---")

    # --- 首先检查原始大小 ---
    # 使用更精确的 urlencoded base64 大小进行判断
    original_encoded_size = len(urllib.parse.quote_plus(base64.b64encode(image_data)))
    if original_encoded_size < max_size_kb * 1024:
        print(f"图片原始大小 ({len(image_data) / 1024:.2f} KB) 已满足API要求，无需压缩。")
        return image_data

    # --- 如果需要压缩，才执行以下流程 ---
    print(f"图片原始大小 ({len(image_data) / 1024:.2f} KB) 超出限制，启动压缩流程...")
    try:
        img_pil = Image.open(io.BytesIO(image_data))
        if img_pil.mode != 'RGB':
            img_pil = img_pil.convert('RGB')

        # 如果图片过大，先进行缩放
        w, h = img_pil.size
        if w > resize_threshold_w:
            new_w = resize_threshold_w
            new_h = int(h * (new_w / w))
            print(f"图片宽度({w}px)超过阈值，将缩放至 {new_w}x{new_h}。")
            img_pil = img_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # 尝试不同的压缩质量
        for quality in [95, 88, 80]:  # 使用较高的质量下限
            img_bytes_buffer = io.BytesIO()
            img_pil.save(img_bytes_buffer, format='JPEG', quality=quality)
            compressed_data = img_bytes_buffer.getvalue()

            if len(urllib.parse.quote_plus(base64.b64encode(compressed_data))) < max_size_kb * 1024:
                print(f"图片数据压缩成功，质量: {quality}%, 大小: {len(compressed_data) / 1024:.2f} KB")
                return compressed_data

        print(f"警告：图片在最低质量({quality}%)下压缩后仍可能大于 {max_size_kb} KB")
        return compressed_data  # 返回最后一次压缩的结果

    except Exception as e:
        print(f"❌ 压缩图片数据时发生严重错误: {e}")
        return None


def preprocess_image_for_ocr(image_path: str) -> bytes:
    """
    一个完整的图像预处理流水线：倾斜 -> 红色增强 -> 压缩。
    """
    print("\n" + "=" * 20 + " 图像预处理流水线启动 " + "=" * 20)
    try:
        # --- 步骤 1: 读取文件 ---
        with open(image_path, 'rb') as f:
            image_data = f.read()

        # --- 步骤 2: 倾斜校正 ---
        deskewed_data = deskew_image(image_data)
        if deskewed_data is None:
            raise AnalysisError("图像预处理失败：倾斜校正步骤返回了空值。")

        # --- 步骤 3: 红色增强  ---
        enhanced_data = enhance_red_marks(deskewed_data)
        if enhanced_data is None:
            raise AnalysisError("图像预处理失败：红色增强步骤返回了空值。")

        # --- 步骤 4: 智能压缩 ---
        compressed_data = compress_image_data(enhanced_data)
        if compressed_data is None:
            raise AnalysisError("图像预处理失败：图片压缩步骤返回了空值。")

        # --- 成功 ---
        print("=" * 20 + " 图像预处理流水线完成 " + "=" * 20)
        return compressed_data

    except AnalysisError:
        raise
    except Exception as e:
        raise AnalysisError(f"图像预处理流程中发生未知错误: {e}") from e


# ==============================================================================
# --- 4. 错题本管理器 ---
# ==============================================================================

class ErrorLogbookManager:
    """
    管理学生按学科分类的错题本，生成用户可见的TXT文件。
    """

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.internal_data_dir = self.output_dir / Config.INTERNAL_DATA_DIR
        self.internal_data_dir.mkdir(parents=True, exist_ok=True)

    def _get_subject_data_path(self, subject: str) -> Path:
        """获取特定学科的JSON数据文件路径"""
        return self.internal_data_dir / f"{subject}.json"

    def _load_subject_errors(self, subject: str) -> List[Dict]:
        """从特定学科的JSON文件加载错题列表。"""
        data_path = self._get_subject_data_path(subject)
        if not data_path.exists():
            return []
        try:
            with data_path.open('r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            logging.warning(f"无法读取或解析学科 '{subject}' 的数据文件。将创建新的。")
            return []

    def _save_subject_errors(self, subject: str, errors: List[Dict]):
        """将更新后的错题列表写回特定学科的JSON文件。"""
        data_path = self._get_subject_data_path(subject)
        with data_path.open('w', encoding='utf-8') as f:
            json.dump(errors, f, ensure_ascii=False, indent=4)  # type: ignore

    def _generate_html_logbook(self, subject: str, all_errors: List[Dict]):
        """根据一个学科的完整错题数据，生成用户可读的HTML错题本。"""
        logbook_html_path = self.output_dir / f"{subject}{Config.LOGBOOK_SUFFIX}"
        logging.info(f"--- 正在为学科 '{subject}' 生成HTML格式的错题本 ---")

        # 1. 准备模板所需的数据
        update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        chapter_problem_list = []
        for error in all_errors:
            chapters_in_this_error = set()
            for point in error.get(Config.KEY_KNOWLEDGE_POINTS, []):
                if isinstance(point, str) and '/' in point:
                    parts = point.split('/')
                    if len(parts) > 1 and parts[1].strip():
                        chapters_in_this_error.add(parts[1].strip())
            chapter_problem_list.extend(list(chapters_in_this_error))

        # 将计算结果直接赋值给 chapter_summary
        chapter_summary = Counter(chapter_problem_list).most_common(3)

        sorted_errors = sorted(all_errors, key=lambda x: (x.get('error_count', 1), x.get('timestamp', '')),
                               reverse=True)

        # 2. 渲染模板
        try:
            template_dir = Path(__file__).parent
            env = Environment(loader=FileSystemLoader(template_dir))
            template = env.get_template('logbook_template.html')

            context = {
                "subject": subject,
                "update_time": update_time,
                "total_errors": len(all_errors),
                "chapter_summary": chapter_summary,
                "sorted_errors": sorted_errors
            }

            html_content = template.render(context)

            with logbook_html_path.open('w', encoding='utf-8') as f:
                f.write(html_content)

            logging.info(f"✔ [成功] 学科 '{subject}' 的HTML错题本已更新并保存至: {logbook_html_path.resolve()}")

        except Exception as e:
            logging.error(f"生成HTML错题本时出错: {e}", exc_info=True)

    @staticmethod
    def _calculate_error_hash(error: Dict) -> str:
        """为错题的核心内容计算一个唯一的哈希值。"""
        text = error.get(Config.KEY_QUESTION_TEXT, "")
        text = text.lower()

        # 1. 移除LaTeX的数学环境定界符，如 \(, \), \[, \]
        text = re.sub(r'\\([(\[\])])', '', text)

        # 2. 优先处理结构化的 \frac 命令，将其转换为统一的中缀形式
        text = re.sub(r'\\frac\s*\{(.*?)}\s*\{(.*?)}', r' \1 over \2 ', text)

        # 3. 建立一个更全面的符号映射表
        symbol_map = {
            # --- 希腊字母 ---
            '\\sigma': 'sigma', 'σ': 'sigma', '\\pi': 'pi', 'π': 'pi',
            '\\theta': 'theta', 'θ': 'theta', '\\phi': 'phi', 'φ': 'phi',
            '\\alpha': 'alpha', 'α': 'alpha', '\\beta': 'beta', 'β': 'beta',
            '\\gamma': 'gamma', 'γ': 'gamma', '\\rho': 'rho', 'ρ': 'rho',
            # --- 运算符号 ---
            '\\iint': 'doubleintegral', '∫∫': 'doubleintegral', '\\int': 'integral', '∫': 'integral',
            '\\partial': 'partial', '∂': 'partial', '\\cdot': '', '\\times': '', '×': '',
            # --- 统一除法和括号 ---
            '/': ' over ',
            '\\{': '', '\\}': '', '{': '', '}': '',  # 移除所有类型的花括号
            '(': '', ')': '',  # 移除所有类型的圆括号
            # --- 其他LaTeX命令和空格 ---
            '\\ ': '', '_': '', '^': '', '\\\\': '',  # 移除角标、空格、换行符
            # --- 三角函数和对数 ---
            '\\sin': 'sin', '\\cos': 'cos', '\\tan': 'tan', '\\log': 'log', '\\ln': 'ln',
        }
        for old, new in symbol_map.items():
            text = text.replace(old, new)

        # 4. 【角标映射】---
        sub_uni_map = {
            '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9',
            '₊': '+', '₋': '-', '₌': '=',
            'ₐ': 'a', 'ₑ': 'e', 'ₕ': 'h', 'ᵢ': 'i', 'ⱼ': 'j', 'ₖ': 'k', 'ₗ': 'l', 'ₘ': 'm',
            'ₙ': 'n', 'ₒ': 'o', 'ₚ': 'p', 'ᵣ': 'r', 'ₛ': 's', 'ₜ': 't', 'ᵤ': 'u', 'ᵥ': 'v', 'ₓ': 'x'
        }
        sup_uni_map = {
            '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9',
            '⁺': '+', '⁻': '-', '⁼': '=',
            'ᴬ': 'a', 'ᴮ': 'b', 'ᴰ': 'd', 'ᴱ': 'e', 'ᴳ': 'g', 'ᴴ': 'h', 'ᴵ': 'i', 'ᴶ': 'j',
            'ᴷ': 'k', 'ᴸ': 'l', 'ᴹ': 'm', 'ᴺ': 'n', 'ᴼ': 'o', 'ᴾ': 'p', 'ᴿ': 'r', 'ᵀ': 't',
            'ᵁ': 'u', 'ⱽ': 'v', 'ᵂ': 'w'
        }
        all_script_map = {**sub_uni_map, **sup_uni_map}
        text = text.translate(str.maketrans(all_script_map))

        # 5. 全角/半角映射
        full_uni = '０１２３４５６７８９ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ，．（）：'
        full_asc = '0123456789abcdefghijklmnopqrstuvwxyz,.(:)'
        assert len(full_uni) == len(full_asc), "Full-width map length mismatch!"
        text = text.translate(str.maketrans(full_uni, full_asc))

        # 6. 移除所有空格，得到紧凑的表示
        text = re.sub(r'\s+', '', text)

        # 7. 最后的清理，只保留核心内容
        text = re.sub(r'[^\u4e00-\u9fa5a-z0-9]', '', text)

        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def update_and_write(self, new_errors: List[Dict], subject: str, source_filename: str):
        """
        核心公共方法：为一个学科追加或更新错题，并重写该学科的错题本。
        - 如果是新题，则添加。
        - 如果是旧题，则增加错误次数并更新来源列表。
        """
        if not new_errors:
            logging.info("本次分析未发现新错题，无需更新错题本。")
            return

        logging.info(f"--- 开始更新学科 '{subject}' 的错题本 ---")
        existing_errors = self._load_subject_errors(subject)

        # 使用哈希值作为键，将现有错题列表转换为一个字典，便于快速查找和更新
        errors_map = {error.get('hash'): error for error in existing_errors if 'hash' in error}

        added_count = 0
        updated_count = 0

        for error in new_errors:
            error_hash = self._calculate_error_hash(error)

            if error_hash in errors_map:
                # 1. 错误次数加一
                errors_map[error_hash]['error_count'] = errors_map[error_hash].get('error_count', 1) + 1
                # 2. 更新最后一次出错的时间戳
                errors_map[error_hash]['timestamp'] = datetime.now().isoformat()
                # 3. 将新的来源文件名添加到来源列表中
                if source_filename not in errors_map[error_hash].get('sources', []):
                    errors_map[error_hash].setdefault('sources', []).append(source_filename)

                updated_count += 1
            else:
                log_entry = {
                    "hash": error_hash,
                    "error_count": 1,  # 首次错误，计数为1
                    "sources": [source_filename],  # 来源列表，初始为当前文件
                    Config.KEY_QUESTION_NUMBER: error.get(Config.KEY_QUESTION_NUMBER),
                    Config.KEY_QUESTION_TEXT: error.get(Config.KEY_QUESTION_TEXT),
                    Config.KEY_STUDENT_ANSWER: error.get(Config.KEY_STUDENT_ANSWER),
                    Config.KEY_CORRECT_ANSWER: error.get(Config.KEY_CORRECT_ANSWER),
                    Config.KEY_KNOWLEDGE_POINTS: error.get(Config.KEY_KNOWLEDGE_POINTS),
                    "timestamp": datetime.now().isoformat()
                }
                errors_map[error_hash] = log_entry
                added_count += 1

        if added_count > 0 or updated_count > 0:
            logging.info(f"错题本更新：新增 {added_count} 道，更新 {updated_count} 道已存在错题。")
            # 将更新后的字典转换回列表以进行保存
            updated_error_list = list(errors_map.values())
            self._save_subject_errors(subject, updated_error_list)
            self._generate_html_logbook(subject, updated_error_list)
        else:
            logging.info("无需更新错题本。")


# ==============================================================================
# --- 5. 核心分析器类 ---
# ==============================================================================

class TestPaperAnalyzer:
    """
    主分析器，负责协调图像识别、学科判断、深度分析、生成单次报告和更新错题本。
    """

    def __init__(self, image_path: Path, output_dir: Path):
        self.image_path = image_path
        self.output_dir = output_dir
        self.subject: Optional[str] = None
        self.raw_qwen_output: str = ""
        self.raw_glm_output: str = ""
        self.glm_client: Any = None
        self.logbook_manager = ErrorLogbookManager(self.output_dir)

    def run(self) -> bool:
        """执行完整的分析和报告生成流程。"""
        try:
            logging.info(f"--- 开始处理试卷: {self.image_path.name} ---")
            self._setup_api_keys()
            self._validate_input_file()

            # 阶段一: 视觉提取
            logging.info("--- [阶段1/3] 调用 Qwen-VL 进行视觉信息提取 ---")
            initial_data = self._extract_from_image_with_qwen()
            if not initial_data.get("error_analysis"):
                logging.info("✔ [成功] Qwen-VL未在图片中发现错题。流程结束。")
                self._write_no_error_report()
                return True

            # 阶段二: 深度分析
            logging.info("--- [阶段2/3] 调用 GLM-4.5 进行深度文本分析 ---")
            deep_analysis_data = self._get_deep_analysis_from_glm4(initial_data)

            # 阶段三: 从深度分析结果中提取学科
            logging.info("--- [阶段3/3] 从分析结果中提取学科并整合报告 ---")
            self.subject = self._detect_subject(deep_analysis_data)
            if not self.subject:
                logging.warning("未能检测到学科，将使用'未分类学科'作为默认值。")
                self.subject = "未分类学科"

            # 合并、生成报告、更新错题本
            final_report_data = self._merge_results(initial_data, deep_analysis_data)
            self._write_report_from_data(final_report_data)

            # 调用错题本更新
            self.logbook_manager.update_and_write(
                new_errors=final_report_data.get("error_analysis", []),
                subject=self.subject,
                source_filename=self.image_path.name
            )

            logging.info(f"✔ [成功] 所有流程执行完毕。诊断报告与错题本已生成在 '{self.output_dir.resolve()}'")
            return True

        except AnalysisError as e:
            logging.error(f"处理失败: {e}")
            if self.raw_qwen_output or self.raw_glm_output:
                self._save_raw_output_on_error()
            return False
        except Exception as e:
            logging.error(f"发生意外的系统错误: {e}", exc_info=True)
            return False

    def _detect_subject(self, deep_analysis_data: Dict) -> str:
        """
        从层级化知识点中提取学科候选名，
        然后与一个包含“核心章节”的层级化学科词典进行匹配，实现更深层次的校准。
        """
        logging.info("启动带层级知识校准的学科识别流程...")

        # --- 1. 构建层级化学科词典 ---
        SUBJECT_HIERARCHY = {
            "大学物理": {
                "aliases": ["物理学", "高中物理", "大物"],
                "chapters": ["力学", "经典力学", "热学", "电磁学", "光学", "近代物理", "原子物理", "量子力学", "相对论"]
            },
            "高等数学": {
                "aliases": ["高数", "微积分"],
                "chapters": ["函数与极限", "导数与微分", "积分", "定积分", "不定积分", "微分方程", "向量代数",
                             "空间解析几何", "多元函数", "级数"]
            },
            "线性代数": {
                "aliases": ["线代"],
                "chapters": ["行列式", "矩阵", "向量", "线性方程组", "特征值与特征向量", "二次型"]
            },
            "概率论与数理统计": {
                "aliases": ["概率论", "概率统计", "数理统计"],
                "chapters": ["随机事件", "概率", "随机变量", "数字特征", "大数定律", "中心极限定理", "参数估计",
                             "假设检验"]
            },
        }

        # --- 2. 提取所有可能的学科/章节候选名 ---
        candidates_found = []
        detailed_analysis = deep_analysis_data.get("detailed_analysis", [])

        for error in detailed_analysis:
            knowledge_points = error.get(Config.KEY_KNOWLEDGE_POINTS, [])
            for point in knowledge_points:
                if isinstance(point, str) and '/' in point:
                    # 我们将第一级（学科）和第二级（章节）都视为候选线索
                    parts = point.split('/')
                    for part in parts[:2]:  # 最多取前两级
                        candidate = part.strip()
                        if candidate:
                            candidates_found.append(candidate)

        if not candidates_found:
            logging.warning("在知识点中未能提取到任何学科或章节信息。返回'未分类学科'。")
            return "未分类学科"

        # --- 3. 将候选名与层级词典进行匹配和计分 ---
        matched_subjects_counter = Counter()

        for candidate in candidates_found:
            match_found = False
            for standard_subject, details in SUBJECT_HIERARCHY.items():
                # 检查是否匹配标准名或别名
                if candidate == standard_subject or candidate in details["aliases"]:
                    matched_subjects_counter[standard_subject] += 1
                    break

                # 检查是否匹配核心章节
                for chapter in details["chapters"]:
                    if candidate in chapter or chapter in candidate:
                        matched_subjects_counter[standard_subject] += 1
                        match_found = True
                        break

                if match_found:
                    break

        # --- 4. 确定最终学科 ---
        if not matched_subjects_counter:
            logging.warning(f"从候选线索 {set(candidates_found)} 中未能匹配到任何标准学科。")
            return "未分类学科"

        final_subject = matched_subjects_counter.most_common(1)[0][0]

        logging.info(f"✔ 识别出的候选线索: {Counter(candidates_found)} -> 最终校准为标准学科: '{final_subject}'")
        return final_subject

    def _setup_api_keys(self):
        """检查并设置所有需要的API密钥。"""
        if not Config.DASHSCOPE_API_KEY or "YOUR" in Config.DASHSCOPE_API_KEY:
            raise AnalysisError("通义千问API密钥尚未配置。请修改 Config.DASHSCOPE_API_KEY。")
        dashscope.api_key = Config.DASHSCOPE_API_KEY
        logging.info("DashScope (Qwen-VL) API Key 已加载。")

        if not Config.ZHIPU_API_KEY or "YOUR" in Config.ZHIPU_API_KEY:
            raise AnalysisError("智谱AI API密钥尚未配置。请注册并修改 Config.ZHIPU_API_KEY。")
        self.glm_client = zhipuai.ZhipuAI(api_key=Config.ZHIPU_API_KEY)
        logging.info("ZhipuAI (GLM-4.5) API Key 已加载并初始化客户端。")

    def _validate_input_file(self):
        """验证输入图片文件是否存在。"""
        if not self.image_path.is_file():
            raise AnalysisError(f"输入的图片路径不是一个有效的文件: {self.image_path}")

    def _get_deep_analysis_from_glm4(self, initial_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用智谱GLM-4进行深度分析
        """
        initial_data_str = json.dumps(initial_data, ensure_ascii=False, indent=2)
        user_prompt = get_glm4_user_prompt(initial_data_str)

        try:
            # --- 步骤 1: API 调用 ---
            response = self.glm_client.chat.completions.create(
                model=Config.GLM4_MODEL,
                messages=[
                    GLM4_SYSTEM_PROMPT,
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                timeout=Config.GLM4_API_TIMEOUT
            )

            # --- 步骤 2: 检查API响应是否有效 ---
            if not response.choices:
                raise AnalysisError("GLM-4.5 API调用成功，但返回内容为空。")

            # --- 步骤 3: 解析和校验返回内容 ---
            self.raw_glm_output = response.choices[0].message.content
            logging.info("GLM-4.5 返回了分析内容，正在解析和校验...")

            parsed_data = json.loads(self.raw_glm_output)

            # 智能校验逻辑，适配字典或列表两种返回情况
            if isinstance(parsed_data, dict):
                logging.info("检测到GLM-4.5返回了预期的字典结构。")
                detailed_analysis = parsed_data.get("detailed_analysis")
            elif isinstance(parsed_data, list):
                logging.warning("警告：GLM-4.5直接返回了列表，将尝试直接使用。")
                detailed_analysis = parsed_data
            else:
                raise AnalysisError(f"GLM-4.5返回了未知的数据结构: {type(parsed_data)}。")

            # 后续的列表内容校验
            if not isinstance(detailed_analysis, list):
                raise AnalysisError("从GLM-4.5返回的数据中无法提取出 'detailed_analysis' 列表。")

            for i, item in enumerate(detailed_analysis):
                if not isinstance(item, dict):
                    raise AnalysisError(f"分析结果列表 'detailed_analysis' 中，第 {i + 1} 项不是字典。")

            logging.info("✔ GLM-4.5返回数据结构校验通过。")

            # --- 步骤 4: 统一返回格式 ---
            if isinstance(parsed_data, dict):
                return parsed_data
            else:
                return {"detailed_analysis": detailed_analysis, "overall_summary": {}}

        except json.JSONDecodeError as e:
            # 专门处理JSON解析失败
            self._save_raw_output_on_error()
            raise AnalysisError(f"无法解析GLM-4.5返回的JSON。错误: {e}") from e

        except Exception as e:
            # 捕获所有其他错误（API调用失败、我们自己抛出的AnalysisError等）
            if not isinstance(e, AnalysisError):
                # 如果是未知错误，包装成我们的自定义异常
                raise AnalysisError(f"GLM-4.5分析阶段发生未知错误: {e}") from e
            else:
                # 如果已经是AnalysisError，直接重新抛出
                raise e

    def _extract_json_from_response(self, text: str, model_name: str) -> str:
        """从模型返回文本中稳健地提取JSON，并处理非法反斜杠。"""
        logging.info(f"正在从 {model_name} 返回的文本中提取JSON...")

        json_string = None
        # 优先匹配markdown代码块
        match = re.search(r"```json\s*({.*?})\s*```", text, re.DOTALL)
        if match:
            json_string = match.group(1)
        else:
            match = re.search(r"^\s*({.*})\s*$", text, re.DOTALL)
            if match:
                json_string = match.group(1)

        # 如果提取失败，则抛出异常
        if json_string is None:
            raise AnalysisError(f"未能在 {model_name} 返回的文本中找到有效的JSON结构。")

        logging.info("对提取的JSON字符串进行反斜杠预处理。")
        return json_string.replace('\\', '\\\\')

    def _extract_from_image_with_qwen(self) -> Dict[str, Any]:
        """调用通义千问VL模型提取基础信息。"""
        try:
            processed_image_data = preprocess_image_for_ocr(str(self.image_path))
            image_base64 = base64.b64encode(processed_image_data).decode("utf-8")
        except Exception as e:
            raise AnalysisError(f"读取或预处理图片文件时出错: {e}")

        messages = [QWEN_SYSTEM_PROMPT, get_qwen_user_prompt(image_base64)]
        response = dashscope.MultiModalConversation.call(
            model=Config.QWEN_VL_MODEL, messages=messages, timeout=Config.QWEN_API_TIMEOUT
        )

        if response.status_code != HTTPStatus.OK:
            raise AnalysisError(f"Qwen-VL API调用失败: {response.message} (Request ID: {response.request_id})")

        if not response.output or not response.output.choices:
            raise AnalysisError("Qwen-VL API返回成功，但'choices'列表为空或不存在，无法获取模型输出。")

        content = response.output.choices[0].message.content

        if not isinstance(content, list) or not content or not (isinstance(content[0], dict) and 'text' in content[0]):
            raise AnalysisError(f"Qwen-VL返回了非预期的内容格式: {content}")

        self.raw_qwen_output = content[0]['text']

        logging.info("Qwen-VL 返回了内容，正在解析...")

        cleaned_json_string = self._extract_json_from_response(self.raw_qwen_output, "Qwen-VL")

        try:
            return json.loads(cleaned_json_string)
        except json.JSONDecodeError as e:
            error_msg = f"无法解析Qwen-VL返回的JSON。错误: {e}\n--- 处理后的原始文本 ---\n{cleaned_json_string}"
            raise AnalysisError(error_msg)

    def _merge_results(self, initial_data: Dict, deep_analysis: Dict) -> Dict:
        """将Qwen提取的基础信息和GLM4的深度分析合并。"""
        final_errors = []
        initial_errors = initial_data.get("error_analysis", [])
        detailed_analysis = deep_analysis.get("detailed_analysis", [])

        # 通过题号进行匹配，比依赖顺序更稳健
        initial_errors_map = {item.get(Config.KEY_QUESTION_NUMBER): item for item in initial_errors}

        for detail_item in detailed_analysis:
            q_num = detail_item.get(Config.KEY_QUESTION_NUMBER)
            if q_num in initial_errors_map:
                merged_item = initial_errors_map[q_num].copy()
                merged_item.update(detail_item)
                final_errors.append(merged_item)
            else:
                logging.warning(f"GLM-4.5分析的题号 '{q_num}' 在Qwen-VL的提取结果中未找到，将忽略此条分析。")

        # 检查是否有Qwen提取的题目未被GLM分析
        if len(final_errors) != len(initial_errors):
            logging.warning("警告: Qwen提取的错题数与GLM分析的题目数不匹配。报告可能不完整。")

        return {
            "error_analysis": final_errors,
            "overall_summary": deep_analysis.get("overall_summary", {})
        }

    def _write_report_from_data(self, data: Dict[str, Any]):
        """根据最终合并的数据生成HTML格式的详细报告。"""
        logging.info("--- 开始生成HTML格式的深度诊断报告 ---")

        try:
            # 找到包含模板的目录
            template_dir = Path(__file__).parent
            env = Environment(loader=FileSystemLoader(template_dir))
            template = env.get_template('template.html')

            report_context = {
                "report_title": f"学生试卷 '{self.image_path.name}' 深度诊断报告",
                "error_analysis": data.get("error_analysis", []),
                "overall_summary": data.get("overall_summary", {})
            }

            html_content = template.render(report_context)

            self.output_dir.mkdir(parents=True, exist_ok=True)
            report_path = self.output_dir / (self.image_path.stem + Config.REPORT_FILENAME_SUFFIX)
            with report_path.open('w', encoding='utf-8') as f:
                f.write(html_content)

            logging.info(f"✔ [成功] HTML报告已保存至: {report_path.resolve()}")

        except Exception as e:
            logging.error(f"生成HTML报告时出错: {e}", exc_info=True)

    def _write_no_error_report(self):
        """如果未发现错题，使用模板生成一个HTML提示文件。"""
        logging.info("--- 正在生成“无错题”HTML报告 ---")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        try:
            # 步骤 1: 定位模板文件所在的目录
            template_dir = Path(__file__).parent

            # 步骤 2: 创建Jinja2环境
            env = Environment(loader=FileSystemLoader(template_dir))

            # 步骤 3: 加载模板
            template = env.get_template('no_error_template.html')

            # 步骤 4: 准备上下文数据
            context = {
                'report_title': f"试卷 '{self.image_path.name}' 分析报告",
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            # 步骤 5: 渲染模板
            html_content = template.render(context)

            # 步骤 6: 定义输出路径
            report_path = self.output_dir / (self.image_path.stem + "_无错题报告.html")

            # 步骤 7: 写入文件
            with report_path.open('w', encoding='utf-8') as f:
                f.write(html_content)

            logging.info(f"✔ [成功] “无错题”HTML报告已生成: {report_path.resolve()}")

        except Exception as e:
            logging.error(f"生成“无错题”HTML报告时发生错误: {e}", exc_info=True)

    def _save_raw_output_on_error(self):
        """当流程失败时，保存模型的原始输出以供调试。"""
        error_log_dir = self.output_dir / Config.ERROR_LOG_DIR
        error_log_dir.mkdir(parents=True, exist_ok=True)
        if self.raw_qwen_output:
            save_path_qwen = error_log_dir / f"error_qwen_output_{self.image_path.stem}.txt"
            save_path_qwen.write_text(self.raw_qwen_output, encoding='utf-8')
            logging.info(f"Qwen-VL的原始输出已保存到: {save_path_qwen.resolve()}")
        if self.raw_glm_output:
            save_path_glm = error_log_dir / f"error_glm_output_{self.image_path.stem}.txt"
            save_path_glm.write_text(self.raw_glm_output, encoding='utf-8')
            logging.info(f"GLM-4.5的原始输出已保存到: {save_path_glm.resolve()}")


# ==============================================================================
# --- 6. 主程序入口  ---
# ==============================================================================

def main():
    """主执行函数，直接在代码中指定图片路径进行分析。"""

    image_path_to_analyze = Path(r"D:\program(C,Python,Java)\Python\LLM\data\001.jpg")
    output_directory = Path("output")

    # 1. 检查文件是否存在
    if not image_path_to_analyze.is_file():
        logging.error(f"错误：指定的图片路径不是一个有效的文件: {image_path_to_analyze}")
        sys.exit(1)
    # 2. 实例化分析器
    analyzer = TestPaperAnalyzer(
        image_path=image_path_to_analyze,
        output_dir=output_directory
    )
    # 3. 运行分析流程并根据结果退出
    success = analyzer.run()
    if success:
        logging.info("======= 分析成功完成 =======")
        sys.exit(0)
    else:
        logging.error("======= 分析流程中出现错误，已终止 =======")
        sys.exit(1)


if __name__ == "__main__":
    main()