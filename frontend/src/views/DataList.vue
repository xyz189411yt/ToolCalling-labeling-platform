<template>
  <div class="data-list-page">
    <el-container>
      <el-header height="60px" style="border-bottom: 1px solid #eee">
        <div class="header-content">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/datasets' }">数据集列表</el-breadcrumb-item>
            <el-breadcrumb-item>{{ datasetId }}</el-breadcrumb-item>
          </el-breadcrumb>
          <el-button type="primary" @click="exportData">导出已标注数据</el-button>
        </div>
      </el-header>

      <el-main>
        <div class="filter-bar">
          <div style="display: flex; gap: 12px; align-items: center;">
            <el-radio-group v-model="statusFilter" @change="loadData">
              <el-radio-button label="all">全部</el-radio-button>
              <el-radio-button label="unlabeled">未标注</el-radio-button>
              <el-radio-button label="draft">未完成</el-radio-button>
              <el-radio-button label="pending">待审核</el-radio-button>
              <el-radio-button label="annotated">已标注</el-radio-button>
            </el-radio-group>
            <el-button @click="resetFilters" type="info" plain>重置筛选</el-button>
          </div>
          <el-input
            v-model="searchText"
            placeholder="搜索 trace_id 或任务描述"
            style="width: 300px"
            clearable
            @clear="loadData"
            @keyup.enter="loadData"
          >
            <template #append>
              <el-button icon="Search" @click="loadData" />
            </template>
          </el-input>
        </div>

        <el-table
          :data="tableData"
          v-loading="loading"
          stripe
          @row-click="goToAnnotate"
          style="cursor: pointer"
        >
          <el-table-column prop="id" label="序号" width="80" type="index" :index="getIndex" />
          <el-table-column prop="trace_id" label="Trace ID" width="120" show-overflow-tooltip />
          <el-table-column prop="task" label="任务描述" min-width="200" show-overflow-tooltip />
          <el-table-column prop="annotation_status" label="标注状态" width="120">
            <template #default="{ row }">
              <el-tag 
                :style="getStatusStyle(row.annotation_status)"
                :type="getStatusType(row.annotation_status)"
              >
                {{ getStatusText(row.annotation_status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="annotator" label="标注人员" width="120" />
          <el-table-column prop="annotated_at" label="标注日期" width="180">
            <template #default="{ row }">
              {{ row.annotated_at ? formatDate(row.annotated_at) : '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click.stop="goToAnnotate(row)">
                {{ row.annotation_status === 'unlabeled' ? '标注' : '查看' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @current-change="loadData"
          @size-change="loadData"
          style="margin-top: 20px; justify-content: center"
        />
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { dataAPI } from '@/api/data'
import { datasetAPI } from '@/api/dataset'
import type { DataListItem } from '@/types/data'

const route = useRoute()
const router = useRouter()
const datasetId = route.params.datasetId as string

const loading = ref(false)
const tableData = ref<DataListItem[]>([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const statusFilter = ref('all')
const searchText = ref('')

function getIndex(index: number) {
  return (currentPage.value - 1) * pageSize.value + index + 1
}

function getStatusType(_status: string) {
  // 对于自定义颜色的状态，返回空字符串（不使用 element-plus 预设类型）
  return ''
}

function getStatusStyle(status: string) {
  const styleMap: Record<string, string> = {
    unlabeled: 'background-color: #909399; color: white; border-color: #909399',  // 灰色
    draft: 'background-color: #E6A23C; color: white; border-color: #E6A23C',      // 黄色
    pending: 'background-color: #F56C6C; color: white; border-color: #F56C6C',    // 红色
    annotated: 'background-color: #67C23A; color: white; border-color: #67C23A'   // 绿色
  }
  return styleMap[status] || styleMap.unlabeled
}

function getStatusText(status: string) {
  const textMap: Record<string, string> = {
    unlabeled: '未标注',
    draft: '未完成',
    pending: '待审核',
    annotated: '已标注'
  }
  return textMap[status] || status
}

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

function goToAnnotate(row: DataListItem) {
  // 跳转时携带筛选条件，以便在标注页面的上一条/下一条功能中保持筛选
  router.push({
    path: `/datasets/${datasetId}/data/${row.id}/annotate`,
    query: {
      status: statusFilter.value,
      search: searchText.value || undefined,
      page: String(currentPage.value),
      pageSize: String(pageSize.value)
    }
  })
}

async function loadData() {
  loading.value = true
  try {
    const result = await dataAPI.getList({
      dataset_id: datasetId,
      page: currentPage.value,
      page_size: pageSize.value,
      status: statusFilter.value,
      search: searchText.value || undefined
    })
    tableData.value = result.data
    total.value = result.total
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  // 重置所有筛选条件
  statusFilter.value = 'all'
  searchText.value = ''
  currentPage.value = 1
  pageSize.value = 20
  
  // 清除 URL query 参数
  router.replace({ query: {} })
  
  // 重新加载数据
  loadData()
}

async function exportData() {
  try {
    const data = await datasetAPI.export(datasetId)
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `dataset_${datasetId}_export.json`
    a.click()
    ElMessage.success('导出成功')
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  // 从 URL query 恢复筛选条件（从标注页面返回时）
  if (route.query.status) {
    statusFilter.value = route.query.status as string
  }
  if (route.query.search) {
    searchText.value = route.query.search as string
  }
  if (route.query.page) {
    currentPage.value = Number(route.query.page)
  }
  if (route.query.pageSize) {
    pageSize.value = Number(route.query.pageSize)
  }
  
  loadData()
})
</script>

<style scoped>
.data-list-page {
  height: 100vh;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>

