<script setup lang="ts" name="PhotoDetect">
import { ref, nextTick } from "vue";
import { ElMessage } from "element-plus";
import { UploadFilled, ZoomIn, ZoomOut } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import type { DetectResult } from "@/common/api/detect";
import { useUserStore } from "@/pinia";

const userStore = useUserStore();
const previewUrl = ref("");
const selectedFile = ref<File | null>(null);
const detecting = ref(false);
const result = ref<DetectResult | null>(null);
const canvasRef = ref<HTMLCanvasElement | null>(null);

// 图片查看器相关
const showImageViewer = ref(false);
const scale = ref(1);
const translateX = ref(0);
const translateY = ref(0);
const isDragging = ref(false);
const dragStartX = ref(0);
const dragStartY = ref(0);
const viewerImageRef = ref<HTMLImageElement | null>(null);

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

// 图片查看器功能
function zoomIn() {
  scale.value = Math.min(scale.value + 0.2, 5);
}

function zoomOut() {
  scale.value = Math.max(scale.value - 0.2, 0.5);
}

function resetZoom() {
  scale.value = 1;
  translateX.value = 0;
  translateY.value = 0;
}

function handleWheel(e: WheelEvent) {
  if (e.deltaY < 0) {
    zoomIn();
  } else {
    zoomOut();
  }
}

function startDrag(e: MouseEvent) {
  isDragging.value = true;
  dragStartX.value = e.clientX - translateX.value;
  dragStartY.value = e.clientY - translateY.value;
}

function onDrag(e: MouseEvent) {
  if (!isDragging.value) return;
  translateX.value = e.clientX - dragStartX.value;
  translateY.value = e.clientY - dragStartY.value;
}

function endDrag() {
  isDragging.value = false;
}

function getCategoryCount(category: string): number {
  if (!result.value?.boxes) return 0;
  return result.value.boxes.filter(box => box.class_name === category).length;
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
            <div class="canvas-wrapper" @click="showImageViewer = true">
              <canvas ref="canvasRef" class="result-canvas" />
              <div class="zoom-hint">点击查看大图</div>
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

    <!-- 图片查看器 -->
    <el-dialog v-model="showImageViewer" title="检测结果" width="90%" :close-on-click-modal="true">
      <div class="image-viewer">
        <div class="viewer-toolbar">
          <el-button-group>
            <el-button :icon="ZoomIn" @click="zoomIn">放大</el-button>
            <el-button :icon="ZoomOut" @click="zoomOut">缩小</el-button>
            <el-button @click="resetZoom">重置</el-button>
          </el-button-group>
        </div>
        <div class="viewer-content" @wheel.prevent="handleWheel">
          <img
            ref="viewerImageRef"
            :src="result?.result_image_url"
            :style="{
              transform: `scale(${scale}) translate(${translateX}px, ${translateY}px)`,
              cursor: isDragging ? 'grabbing' : 'grab',
            }"
            @mousedown="startDrag"
            @mousemove="onDrag"
            @mouseup="endDrag"
            @mouseleave="endDrag"
            alt="检测结果"
          />
        </div>
      </div>
    </el-dialog>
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
  position: relative;
  cursor: pointer;

  &:hover .zoom-hint {
    opacity: 1;
  }
}

.zoom-hint {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  opacity: 0;
  transition: opacity 0.3s;
  pointer-events: none;
}

.result-canvas {
  max-width: 100%;
  display: block;
}

.image-viewer {
  .viewer-toolbar {
    margin-bottom: 16px;
    text-align: center;
  }

  .viewer-content {
    width: 100%;
    height: 70vh;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--el-fill-color-light);
    border-radius: 4px;
    position: relative;

    img {
      max-width: 100%;
      max-height: 100%;
      transition: transform 0.1s ease-out;
      user-select: none;
    }
  }
}
</style>
