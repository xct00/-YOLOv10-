<script setup lang="ts" name="RiceDetect">
import { ref, nextTick } from "vue";
import { ElMessage } from "element-plus";
import { UploadFilled } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import type { DetectResult } from "@/common/api/detect";
import { useUserStore } from "@/pinia";

const userStore = useUserStore();
const previewUrl = ref("");
const selectedFile = ref<File | null>(null);
const detecting = ref(false);
const result = ref<DetectResult | null>(null);
const canvasRef = ref<HTMLCanvasElement | null>(null);

function handleFileChange(file: UploadFile) {
  if (!file.raw) return;
  selectedFile.value = file.raw;
  previewUrl.value = URL.createObjectURL(file.raw);
  result.value = null;
}

function clearImage() {
  previewUrl.value = "";
  selectedFile.value = null;
  result.value = null;
}

async function handleDetect() {
  if (!selectedFile.value) return;
  detecting.value = true;
  try {
    const form = new FormData();
    form.append("file", selectedFile.value);

    const res = await fetch("/api/detect", {
      method: "POST",
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
      body: form,
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "检测失败");
    }

    result.value = await res.json();
    await nextTick();
    drawBoxes();
  } catch (e: any) {
    ElMessage.error(e?.message || "检测失败");
  } finally {
    detecting.value = false;
  }
}

function drawBoxes() {
  if (!result.value || !canvasRef.value) return;
  const canvas = canvasRef.value;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const img = new Image();
  img.crossOrigin = "anonymous";
  img.src = result.value.result_image_url;
  img.onload = () => {
    canvas.width = img.width;
    canvas.height = img.height;
    ctx.drawImage(img, 0, 0);

    ctx.strokeStyle = "#00e676";
    ctx.lineWidth = 2;
    ctx.font = "bold 14px Arial";
    ctx.fillStyle = "#00e676";

    for (const box of result.value!.boxes) {
      const w = box.x2 - box.x1;
      const h = box.y2 - box.y1;
      ctx.strokeRect(box.x1, box.y1, w, h);
      // 标签背景
      ctx.fillStyle = "rgba(0,230,118,0.8)";
      ctx.fillRect(box.x1, box.y1 - 20, 60, 20);
      ctx.fillStyle = "#000";
      ctx.fillText(`${(box.confidence * 100).toFixed(1)}%`, box.x1 + 4, box.y1 - 5);
    }
  };
}
</script>

<template>
  <div class="detect-page">
    <el-row :gutter="20">
      <!-- 上传区 -->
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>
            <span>上传图片</span>
          </template>

          <el-upload
            class="upload-area"
            drag
            :auto-upload="false"
            :show-file-list="false"
            accept="image/*"
            :on-change="handleFileChange"
          >
            <div v-if="!previewUrl" class="upload-placeholder">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <p>
                拖拽图片到此处，或
                <em>点击上传</em>
              </p>
              <p class="upload-tip">支持 JPG、PNG、BMP 格式</p>
            </div>
            <img v-else :src="previewUrl" class="preview-img" alt="预览" />
          </el-upload>

          <div class="upload-actions">
            <el-button v-if="previewUrl" @click="clearImage">重新选择</el-button>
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
            <el-empty description="上传图片后点击「开始检测」" />
          </div>

          <div v-else>
            <div class="canvas-wrapper">
              <canvas ref="canvasRef" class="result-canvas" />
            </div>

            <el-descriptions :column="2" border style="margin-top: 16px">
              <el-descriptions-item label="检测穗头数">
                <el-tag type="success" size="large">{{ result.count }} 个</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="平均置信度">
                <el-tag type="warning">{{ (result.confidence_avg * 100).toFixed(2) }}%</el-tag>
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
.detect-page {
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

.preview-img {
  max-width: 100%;
  max-height: 260px;
  object-fit: contain;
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

.canvas-wrapper {
  width: 100%;
  max-height: 280px;
  overflow: auto;
  background: var(--el-fill-color-light);
  border-radius: 4px;
}

.result-canvas {
  max-width: 100%;
  display: block;
}
</style>
