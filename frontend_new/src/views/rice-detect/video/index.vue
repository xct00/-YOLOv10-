<script setup lang="ts" name="VideoDetect">
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { UploadFilled } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import type { DetectResult } from "@/common/api/detect";
import { useUserStore } from "@/pinia";

const userStore = useUserStore();
const videoUrl = ref("");
const selectedFile = ref<File | null>(null);
const detecting = ref(false);
const result = ref<DetectResult | null>(null);

function handleFileChange(file: UploadFile) {
  if (!file.raw) return;
  selectedFile.value = file.raw;
  videoUrl.value = URL.createObjectURL(file.raw);
  result.value = null;
}

function clearVideo() {
  videoUrl.value = "";
  selectedFile.value = null;
  result.value = null;
}

async function handleDetect() {
  if (!selectedFile.value) return;
  detecting.value = true;
  try {
    const form = new FormData();
    form.append("file", selectedFile.value);

    const res = await fetch("/api/detect/video", {
      method: "POST",
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
      body: form,
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "检测失败");
    }

    result.value = await res.json();
    ElMessage.success("视频检测完成");
  } catch (e: any) {
    ElMessage.error(e?.message || "检测失败");
  } finally {
    detecting.value = false;
  }
}

function getCategoryCount(category: string): number {
  if (!result.value?.boxes) return 0;
  return result.value.boxes.filter(box => box.class_name === category).length;
}
</script>

<template>
  <div class="video-detect-page">
    <el-row :gutter="20">
      <!-- 上传区 -->
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>
            <span>上传视频</span>
          </template>

          <el-upload
            class="upload-area"
            drag
            :auto-upload="false"
            :show-file-list="false"
            accept="video/*"
            :on-change="handleFileChange"
          >
            <div v-if="!videoUrl" class="upload-placeholder">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <p>
                拖拽视频到此处，或
                <em>点击上传</em>
              </p>
              <p class="upload-tip">支持 MP4、AVI、MOV 格式</p>
            </div>
            <video v-else :src="videoUrl" class="preview-video" controls />
          </el-upload>

          <div class="upload-actions">
            <el-button v-if="videoUrl" @click="clearVideo">重新选择</el-button>
            <el-button type="primary" :loading="detecting" :disabled="!selectedFile" @click="handleDetect">
              {{ detecting ? "检测中..." : "开始检测" }}
            </el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 结果区 -->
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>
            <span>检测结果</span>
          </template>

          <div v-if="!result" class="result-empty">
            <el-empty description="上传视频后点击「开始检测」" />
          </div>

          <div v-else>
            <div class="video-result-wrapper">
              <video :src="result.result_image_url" class="result-video" controls />
            </div>

            <el-descriptions :column="2" border style="margin-top: 16px">
              <el-descriptions-item label="麦穗头部">
                <el-tag type="success" size="large">{{ getCategoryCount("rice") }} 个</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="堆叠头部">
                <el-tag type="warning" size="large">{{ getCategoryCount("rices") }} 个</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="麦穗花朵">
                <el-tag type="primary" size="large">{{ getCategoryCount("flower") }} 个</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="麦穗幼苗">
                <el-tag type="info" size="large">{{ getCategoryCount("seedling") }} 个</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="检测时间" :span="2">
                {{ result.created_at }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped lang="scss">
.video-detect-page {
  padding: 4px;
}

.upload-area {
  width: 100%;

  :deep(.el-upload-dragger) {
    width: 100%;
    height: 280px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.upload-placeholder {
  text-align: center;
  color: var(--el-text-color-secondary);

  em {
    color: var(--el-color-primary);
    font-style: normal;
  }
}

.upload-icon {
  font-size: 52px;
  color: var(--el-text-color-placeholder);
  margin-bottom: 12px;
}

.upload-tip {
  font-size: 12px;
  margin-top: 8px;
}

.preview-video {
  max-width: 100%;
  max-height: 260px;
}

.upload-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}

.result-empty {
  height: 280px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.video-result-wrapper {
  width: 100%;
  max-height: 280px;
  overflow: auto;
  background: var(--el-fill-color-light);
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.result-video {
  max-width: 100%;
  max-height: 280px;
}
</style>
