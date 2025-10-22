<template>
  <div class="dataset-list-page">
    <el-container>
      <el-header height="60px" style="border-bottom: 1px solid #eee">
        <div class="header-content">
          <h2>工具调用数据标注系统</h2>
          <el-button type="primary" @click="showImportDialog = true">+ 导入数据集</el-button>
        </div>
      </el-header>

      <el-main>
        <el-input
          v-model="searchText"
          placeholder="搜索数据集名称"
          style="width: 300px; margin-bottom: 20px"
          clearable
        />

        <div v-loading="loading" class="dataset-grid">
          <el-card
            v-for="dataset in filteredDatasets"
            :key="dataset.id"
            class="dataset-card"
            shadow="hover"
          >
            <template #header>
              <div class="card-header">
                <span class="dataset-name" @click="goToDataList(dataset.id)">{{ dataset.name }}</span>
                <el-button
                  type="danger"
                  size="small"
                  :icon="Delete"
                  circle
                  @click.stop="confirmDelete(dataset)"
                />
              </div>
            </template>
            <div class="card-body" @click="goToDataList(dataset.id)">
              <p class="description">{{ dataset.description || '无描述' }}</p>
              <div class="stats">
                <div>总数: {{ dataset.total_count }}</div>
                <div>已标注: {{ dataset.annotated_count }}</div>
                <el-progress
                  :percentage="getProgress(dataset)"
                  :color="getProgressColor(dataset)"
                />
              </div>
              <div class="created-at">创建于: {{ formatDate(dataset.created_at) }}</div>
            </div>
          </el-card>
        </div>

        <el-empty v-if="!loading && datasets.length === 0" description="暂无数据集，请导入" />
      </el-main>
    </el-container>

    <!-- 导入对话框 -->
    <el-dialog v-model="showImportDialog" title="导入数据集" width="500px">
      <el-form :model="importForm" label-width="100px">
        <el-form-item label="数据集名称" required>
          <el-input v-model="importForm.name" placeholder="请输入数据集名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="importForm.description"
            type="textarea"
            placeholder="可选"
            :rows="3"
          />
        </el-form-item>
        <el-form-item label="JSON文件" required>
          <el-upload
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            accept=".json"
          >
            <el-button size="small">选择文件</el-button>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showImportDialog = false">取消</el-button>
        <el-button type="primary" @click="importDataset" :loading="importing">确定导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { datasetAPI } from '@/api/dataset'
import type { Dataset } from '@/types/dataset'

const router = useRouter()
const loading = ref(false)
const importing = ref(false)
const datasets = ref<Dataset[]>([])
const searchText = ref('')
const showImportDialog = ref(false)
const importForm = ref({
  name: '',
  description: '',
  data: [] as any[]
})

const filteredDatasets = computed(() => {
  if (!searchText.value) return datasets.value
  return datasets.value.filter(d =>
    d.name.toLowerCase().includes(searchText.value.toLowerCase())
  )
})

function getProgress(dataset: Dataset) {
  if (dataset.total_count === 0) return 0
  return Math.round((dataset.annotated_count / dataset.total_count) * 100)
}

function getProgressColor(dataset: Dataset) {
  const progress = getProgress(dataset)
  if (progress === 0) return '#909399'
  if (progress < 50) return '#E6A23C'
  if (progress < 100) return '#409EFF'
  return '#67C23A'
}

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function goToDataList(datasetId: string) {
  router.push(`/datasets/${datasetId}/data`)
}

async function handleFileChange(file: any) {
  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const json = JSON.parse(e.target?.result as string)
      importForm.value.data = Array.isArray(json) ? json : [json]
      ElMessage.success(`已读取 ${importForm.value.data.length} 条数据`)
    } catch (err) {
      ElMessage.error('JSON 格式错误')
    }
  }
  reader.readAsText(file.raw)
}

async function importDataset() {
  if (!importForm.value.name) {
    ElMessage.warning('请输入数据集名称')
    return
  }
  if (importForm.value.data.length === 0) {
    ElMessage.warning('请选择JSON文件')
    return
  }

  importing.value = true
  try {
    await datasetAPI.create(importForm.value)
    ElMessage.success('导入成功')
    showImportDialog.value = false
    importForm.value = { name: '', description: '', data: [] }
    await loadDatasets()
  } catch (error) {
    console.error(error)
  } finally {
    importing.value = false
  }
}

async function loadDatasets() {
  loading.value = true
  try {
    datasets.value = await datasetAPI.getAll()
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

async function confirmDelete(dataset: Dataset) {
  try {
    await ElMessageBox.confirm(
      `确定要删除数据集 "${dataset.name}" 吗？此操作将删除该数据集的所有数据和标注，且无法恢复。`,
      '删除确认',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    await deleteDataset(dataset.id)
  } catch (error) {
    // 用户取消删除
  }
}

async function deleteDataset(datasetId: string) {
  loading.value = true
  try {
    await datasetAPI.delete(datasetId)
    ElMessage.success('删除成功')
    await loadDatasets()
  } catch (error) {
    console.error(error)
    ElMessage.error('删除失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDatasets()
})
</script>

<style scoped>
.dataset-list-page {
  height: 100vh;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}

.dataset-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.dataset-card {
  transition: transform 0.2s;
}

.dataset-card:hover {
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dataset-name {
  font-weight: 600;
  font-size: 16px;
  cursor: pointer;
  flex: 1;
}

.dataset-name:hover {
  color: #409EFF;
}

.card-body {
  font-size: 14px;
  cursor: pointer;
}

.description {
  color: #666;
  margin-bottom: 12px;
  min-height: 40px;
}

.stats {
  margin-bottom: 12px;
}

.stats > div {
  margin-bottom: 8px;
  color: #666;
}

.created-at {
  color: #999;
  font-size: 12px;
}
</style>

