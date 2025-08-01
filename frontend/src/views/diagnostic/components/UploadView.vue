<template>
  <div class="diagnostic-container">

    <el-card class="box-card" shadow="always">
      <div slot="header" class="clearfix">
        <span>第一步：上传试卷</span>
        <i class="el-icon-document-add header-icon" />
      </div>
      <div class="card-content upload-section">
        <el-upload
          class="upload-component"
          drag
          action="https://jsonplaceholder.typicode.com/posts/"
          :on-success="handleUploadSuccess"
        >
          <img src="@/assets/upload/upload_illustration.png" class="upload-illustration" alt="Upload">
          <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
          <div slot="tip" class="el-upload__tip">支持JPG, PNG, PDF格式</div>
        </el-upload>
      </div>
    </el-card>

    <el-card class="box-card" shadow="always">
      <div slot="header" class="clearfix">
        <span>第二步：获取报告</span>
        <i class="el-icon-data-analysis header-icon" />
      </div>
      <div class="card-content report-section">
        <div class="placeholder-box">
          <img src="@/assets/upload/report_illustration.png" class="report-illustration" alt="Report">
          <p>上传试卷并分析后，将在此处生成您的可视化诊断报告。</p>
        </div>
        <div class="button-group">
          <el-button type="primary" class="main-button" @click="$emit('show-report')">生成可视化报告</el-button>
          <el-button class="sub-button">查看针对性练习</el-button>
        </div>
      </div>
    </el-card>

  </div>
</template>

<script>
// 您需要准备两张配图，放到 src/assets/ 文件夹下
// 1. upload_illustration.png (一个代表上传的插画)
// 2. report_illustration.png (一个代表报告的插画)
export default {
  methods: {
    handleUploadSuccess(res, file) {
      this.$message.success(`${file.name} 上传成功！`)
    }
  }
}
</script>

<style lang="scss" scoped>
.diagnostic-container {
  display: flex;
  gap: 30px;
  padding: 10px;
}

.box-card {
  width: 50%;
  border-radius: 15px; // 更大的圆角
  border: 0; // 去掉边框，完全依赖阴影
  transition: all 0.3s ease-in-out;

  &:hover {
    transform: translateY(-5px);
  }

  // 卡片标题样式
  ::v-deep .el-card__header {
    background-color: #fcfcfc;
    border-bottom: 1px solid #f0f0f0;
    font-size: 18px;
    font-weight: 500;
    color: #333;
  }
}

.clearfix {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-icon {
  font-size: 20px;
  color: #909399;
}

.card-content {
  padding: 20px;
}

// 上传组件区域
.upload-section {
  .upload-component {
    width: 100%;
    & ::v-deep .el-upload-dragger {
      border: 2px dashed #dcdfe6;
      border-radius: 10px;
      transition: all 0.3s;
      &:hover {
        border-color: #409EFF;
      }
    }
  }
  .upload-illustration {
    width: 150px;
    margin-bottom: 20px;
  }
  .el-upload__text {
    font-size: 16px;
  }
  .el-upload__tip {
    margin-top: 10px;
  }
}

// 报告区域
.report-section {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.placeholder-box {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  color: #909399;

  .report-illustration {
    width: 180px;
    margin-bottom: 20px;
  }
}

// 按钮组对齐
.button-group {
  display: flex;
  flex-direction: column; // 垂直排列
  gap: 15px; // 按钮间距
}

.main-button {
  font-size: 16px;
  padding: 15px 0;
  border-radius: 8px;
}

.sub-button {
  font-size: 16px;
  padding: 15px 0;
  border-radius: 8px;
}
</style>
