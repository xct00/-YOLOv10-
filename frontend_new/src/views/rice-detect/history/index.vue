<script setup lang="ts" name="DetectHistory">
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { ZoomIn, ZoomOut } from "@element-plus/icons-vue";
import { useUserStore } from "@/pinia";
import type { DetectResult } from "@/common/api/detect";

const userStore = useUserStore();
const records = ref<DetectResult[]>([]);
const loading = ref(false);
const page = ref(1);
const pageSize = ref(10);
const total = ref(0);

// 图片/视频查看器
const showViewer = ref(false);
const currentRecord = ref<DetectResult | null>(null);
const scale = ref(1);
const translateX = ref(0);
const translateY = ref(0);
const isDragging = ref(false);
const dragStartX = ref(0);
const dragStartY = ref(0);

async function fetchData() {
  loading.value = true;
  try {
    const res = await fetch(`/api/detect/history?page=${page.value}&page_size=${pageSize.value}`, {
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
    });
    const data = await res.json();
    records.value = data.items;
    total.value = data.total;
  } catch {
    ElMessage.error("获取历史记录失败");
  } finally {
    loading.value = false;
  }
}

async function handleDelete(id: number) {
  await ElMessageBox.confirm("确定删除该记录吗？", "提示", { type: "warning" });
  const res = await fetch(`/api/detect/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${userStore.accessToken}` },
  });
  if (res.ok) {
    ElMessage.success("删除成功");
    fetchData();
  }
}

function viewResult(record: DetectResult) {
  currentRecord.value = record;
  showViewer.value = true;
  resetZoom();
}

function getCategoryCount(record: DetectResult, category: string): number {
  if (!record.boxes) return 0;
  return record.boxes.filter(box => box.class_name === category).length;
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

onMounted(fetchData);
</script>

<template>
  <div>
    <el-card>
      <template #header>历史检测记录</template>

      <el-table :data="records" v-loading="loading" style="width: 100%">
        <el-table-column label="类型" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.detect_type === 'photo' ? 'success' : 'primary'">
              {{ row.detect_type === "photo" ? "图片" : "视频" }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="结果预览" width="130">
          <template #default="{ row }">
            <div class="preview-wrapper" @click="viewResult(row)">
              <el-image
                v-if="row.detect_type === 'photo'"
                :src="row.result_image_url"
                fit="cover"
                class="preview-image"
              />
              <video v-else :src="row.result_image_url" class="preview-video" />
              <div class="preview-mask">点击查看</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="检测结果" min-width="300">
          <template #default="{ row }">
            <div class="category-stats">
              <el-tag type="success" size="small">麦穗头部: {{ getCategoryCount(row, "rice") }}</el-tag>
              <el-tag type="warning" size="small">堆叠头部: {{ getCategoryCount(row, "rices") }}</el-tag>
              <el-tag type="primary" size="small">麦穗花朵: {{ getCategoryCount(row, "flower") }}</el-tag>
              <el-tag type="info" size="small">麦穗幼苗: {{ getCategoryCount(row, "seedling") }}</el-tag>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="检测时间" width="180" />

        <el-table-column label="操作" width="100" align="center">
          <template #default="{ row }">
            <el-button type="danger" size="small" text @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div style="display: flex; justify-content: flex-end; margin-top: 16px">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 查看器 -->
    <el-dialog
      v-model="showViewer"
      :title="currentRecord?.detect_type === 'photo' ? '检测结果图片' : '检测结果视频'"
      width="90%"
      :close-on-click-modal="true"
      append-to-body
      :z-index="3000"
    >
      <div v-if="currentRecord" class="result-viewer">
        <div v-if="currentRecord.detect_type === 'photo'" class="image-viewer">
          <div class="viewer-toolbar">
            <el-button-group>
              <el-button :icon="ZoomIn" @click="zoomIn">放大</el-button>
              <el-button :icon="ZoomOut" @click="zoomOut">缩小</el-button>
              <el-button @click="resetZoom">重置</el-button>
            </el-button-group>
          </div>
          <div class="viewer-content" @wheel.prevent="handleWheel">
            <img
              :src="currentRecord.result_image_url"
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
        <div v-else class="video-viewer">
          <video :src="currentRecord.result_image_url" controls style="max-width: 100%; max-height: 70vh" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped lang="scss">
.preview-wrapper {
  position: relative;
  width: 90px;
  height: 65px;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;

  &:hover .preview-mask {
    opacity: 1;
  }
}

.preview-image,
.preview-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  opacity: 0;
  transition: opacity 0.3s;
}

.category-stats {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.result-viewer {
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

      img {
        max-width: 100%;
        max-height: 100%;
        transition: transform 0.1s ease-out;
        user-select: none;
      }
    }
  }

  .video-viewer {
    text-align: center;

    video {
      max-width: 100%;
      max-height: 70vh;
    }
  }
}
</style>

<style>
/* 确保对话框在最上层 */
.el-dialog__wrapper {
  z-index: 3000 !important;
}

.el-overlay {
  z-index: 2999 !important;
}
</style>
