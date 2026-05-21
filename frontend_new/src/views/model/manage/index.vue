<script setup lang="ts" name="ModelManage">
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { UploadFilled, Check } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import { useUserStore } from "@/pinia";

interface ModelFile {
  id: number;
  name: string;
  filename: string;
  file_size: number;
  is_active: boolean;
  created_at: string;
}

const userStore = useUserStore();
const models = ref<ModelFile[]>([]);
const loading = ref(false);
const uploading = ref(false);

async function fetchModels() {
  loading.value = true;
  try {
    const res = await fetch("/api/models", {
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
    });
    if (!res.ok) throw new Error("获取模型列表失败");
    models.value = await res.json();
  } catch (e: any) {
    ElMessage.error(e?.message || "获取模型列表失败");
  } finally {
    loading.value = false;
  }
}

async function handleUpload(file: UploadFile) {
  if (!file.raw) return;

  const ext = file.name.split(".").pop()?.toLowerCase();
  if (!["pt", "pth", "onnx"].includes(ext || "")) {
    ElMessage.error("仅支持 .pt / .pth / .onnx 格式的模型文件");
    return;
  }

  uploading.value = true;
  try {
    const form = new FormData();
    form.append("file", file.raw);

    const res = await fetch("/api/models", {
      method: "POST",
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
      body: form,
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "上传失败");
    }

    ElMessage.success("模型上传成功");
    fetchModels();
  } catch (e: any) {
    ElMessage.error(e?.message || "上传失败");
  } finally {
    uploading.value = false;
  }
}

async function activateModel(model: ModelFile) {
  try {
    await ElMessageBox.confirm(`确定切换到模型「${model.name}」吗？`, "提示", {
      type: "warning",
      confirmButtonText: "确定",
      cancelButtonText: "取消",
    });

    const res = await fetch(`/api/models/${model.id}/activate`, {
      method: "PUT",
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
    });

    if (!res.ok) throw new Error("切换失败");

    const data = await res.json();
    ElMessage.success(data.message || "模型切换成功");
    fetchModels();
  } catch (e: any) {
    if (e !== "cancel") {
      ElMessage.error(e?.message || "切换失败");
    }
  }
}

async function deleteModel(model: ModelFile) {
  try {
    await ElMessageBox.confirm(`确定删除模型「${model.name}」吗？`, "提示", {
      type: "warning",
      confirmButtonText: "确定",
      cancelButtonText: "取消",
    });

    const res = await fetch(`/api/models/${model.id}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${userStore.accessToken}` },
    });

    if (!res.ok) throw new Error("删除失败");

    ElMessage.success("删除成功");
    fetchModels();
  } catch (e: any) {
    if (e !== "cancel") {
      ElMessage.error(e?.message || "删除失败");
    }
  }
}

onMounted(fetchModels);
</script>

<template>
  <div class="model-manage-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>模型管理</span>
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept=".pt,.pth,.onnx"
            :on-change="handleUpload"
            :disabled="uploading"
          >
            <el-button type="primary" :icon="UploadFilled" :loading="uploading">
              {{ uploading ? "上传中..." : "上传模型" }}
            </el-button>
          </el-upload>
        </div>
      </template>

      <el-alert
        type="info"
        :closable="false"
        style="margin-bottom: 16px"
        title="支持上传 .pt / .pth / .onnx 格式的 YOLO 模型文件，上传后可切换使用"
      />

      <el-table :data="models" v-loading="loading" style="width: 100%">
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_active" type="success" :icon="Check">使用中</el-tag>
            <span v-else style="color: var(--el-text-color-secondary)">未激活</span>
          </template>
        </el-table-column>

        <el-table-column prop="name" label="模型名称" min-width="200" />

        <el-table-column prop="filename" label="文件名" min-width="200" />

        <el-table-column label="文件大小" width="120" align="center">
          <template #default="{ row }">{{ row.file_size }} MB</template>
        </el-table-column>

        <el-table-column prop="created_at" label="上传时间" width="180" />

        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="!row.is_active" type="primary" size="small" text @click="activateModel(row)">
              切换使用
            </el-button>
            <el-button type="danger" size="small" text :disabled="row.is_active" @click="deleteModel(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!loading && models.length === 0" description="暂无模型文件" />
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.model-manage-page {
  padding: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
