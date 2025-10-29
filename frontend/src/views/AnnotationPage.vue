<template>
  <div class="annotation-page" v-loading="loading">
    <el-container>
      <!-- 顶部导航 -->
      <el-header height="60px" style="border-bottom: 1px solid #eee">
        <div class="header-content">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/datasets' }">数据集列表</el-breadcrumb-item>
            <el-breadcrumb-item :to="{ path: `/datasets/${datasetId}/data` }">
              数据列表
            </el-breadcrumb-item>
            <el-breadcrumb-item>标注</el-breadcrumb-item>
          </el-breadcrumb>
          <div>
            <el-button @click="goToPrev" :disabled="!prevId">上一条</el-button>
            <el-button @click="goToNext" :disabled="!nextId">下一条</el-button>
          </div>
        </div>
      </el-header>

      <el-container>
        <!-- 左侧：原始数据展示 -->
        <el-aside width="500px" style="border-right: 1px solid #eee; overflow-y: auto; padding: 20px">
          <div v-if="currentData">
            <!-- 核心信息区 -->
            <div class="section">
              <h3>📌 当前任务</h3>
              <div class="task-content">{{ currentData.task }}</div>
            </div>

            <!-- 对话历史 -->
            <ChatHistory :chat-history="currentData.chat_history" />

            <!-- 意图识别 -->
            <div v-if="currentData.intent && currentData.intent.length > 0" class="section">
              <h3>🎯 意图识别</h3>
              <div v-for="(item, index) in currentData.intent" :key="index" class="intent-item">
                <div class="intent-name">• {{ item.name }}</div>
                <div v-if="item.description" class="intent-desc">{{ item.description }}</div>
              </div>
            </div>

            <!-- 关键信息 -->
            <MentionsTags :mentions="currentData.mentions" />

            <!-- 数据日期 -->
            <div class="section">
              <h3>🗓️ 数据日期</h3>
              <p>创建日期: {{ currentData.create_date }}</p>
              <p>星期: {{ currentData.create_weekday }}</p>
            </div>

            <!-- 可用工具 -->
            <el-collapse>
              <el-collapse-item title="🛠️ 可用工具列表" name="tools">
                <div v-for="tool in currentData.tools" :key="tool.name" class="tool-item">
                  <h4>{{ tool.name }}</h4>
                  <p style="color: #666; font-size: 12px">{{ tool.description }}</p>
                </div>
              </el-collapse-item>
            </el-collapse>

            <!-- 元数据 -->
            <el-collapse>
              <el-collapse-item title="ℹ️ 元数据信息" name="meta">
                <p>Trace ID: {{ currentData.trace_id }}</p>
                <p>Group: {{ currentData.group_name }}</p>
              </el-collapse-item>
            </el-collapse>
          </div>
        </el-aside>

        <!-- 右侧：标注操作区 -->
        <el-main>
          <div v-if="currentData" class="annotation-area">
            <div class="annotation-header">
              <h2>标注区域</h2>
              <el-tag :type="getStatusTagType(currentData.annotation_status)" size="large">
                {{ getStatusText(currentData.annotation_status) }}
              </el-tag>
            </div>

            <!-- 步骤管理 -->
            <el-tabs v-model="activeStep" type="card" @tab-click="handleTabClick">
              <el-tab-pane
                v-for="(step, index) in annotation"
                :key="index"
                :label="`步骤${step.step}`"
                :name="String(index)"
              >
                <!-- 工具列表 -->
                <div class="tools-list">
                  <div v-for="(tool, toolIndex) in step.tools" :key="toolIndex" class="tool-form">
                    <ParameterForm
                      :available-tools="getAvailableToolsForStep(index)"
                      :default-args="currentData.default_args"
                      :model-value="tool"
                      @update:model-value="updateTool(index, toolIndex, $event)"
                      @remove="removeTool(index, toolIndex)"
                    />
                  </div>
                  
                  <!-- 添加工具按钮 -->
                  <div>
                    <el-button 
                      @click="addTool(index)" 
                      type="primary" 
                      plain
                      :disabled="!canAddToolToStep(index)"
                      style="margin-bottom: 12px"
                    >
                      + 添加工具
                    </el-button>
                  </div>
                  <!-- 提示信息 -->
                  <div v-if="!canAddToolToStep(index)" class="add-tool-hint">
                    <span v-if="step.tools.some(t => isSpecialTool(t.name))">
                      ℹ️ finish/clarification 必须是最后一步的唯一工具
                    </span>
                    <span v-else-if="findSpecialToolStep() === annotation.length - 1">
                      ℹ️ 最后一步已有 finish/clarification，无法添加更多工具
                    </span>
                  </div>
                  <div v-if="findSpecialToolStep() !== null && annotation.length > 1" class="add-step-hint">
                    ℹ️ 已有 finish/clarification 工具，无法添加新步骤
                  </div>
                  
                  <!-- 删除当前步骤按钮 -->
                  <div>
                    <el-button 
                      @click="removeStep" 
                      type="danger" 
                      plain
                      :disabled="annotation.length <= 1"
                      style="margin-top: 12px"
                    >
                      删除当前步骤
                    </el-button>
                  </div>
                </div>
              </el-tab-pane>
              <!-- 添加步骤的特殊 tab -->
              <el-tab-pane name="add-step" :disabled="findSpecialToolStep() !== null">
                <template #label>
                  <el-icon><Plus /></el-icon>
                </template>
              </el-tab-pane>
            </el-tabs>

            <!-- 操作按钮 -->
            <div class="action-buttons">
              <div class="annotator-display">
                <span class="label">标注人：</span>
                <span class="name">{{ annotator || '未设置' }}</span>
                <el-button link type="primary" @click="changeAnnotator" style="margin-left: 8px">
                  修改
                </el-button>
              </div>
              <div style="flex: 1"></div>
              <el-button @click="saveDraft" :loading="saving">保存草稿</el-button>
              <el-button @click="submitAnnotation" type="success" :loading="saving">
                提交标注
              </el-button>
              <el-button @click="submitPending" type="warning" :loading="saving">
                待审核
              </el-button>
              <el-button @click="resetAnnotation">重置</el-button>
            </div>
          </div>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, inject, watch, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { dataAPI } from '@/api/data'
import { annotationAPI } from '@/api/annotation'
import type { InputData } from '@/types/data'
import type { AnnotationStep } from '@/types/annotation'
import ChatHistory from '@/components/annotation/ChatHistory.vue'
import MentionsTags from '@/components/annotation/MentionsTags.vue'
import ParameterForm from '@/components/annotation/ParameterForm.vue'

const showUserSetup = inject<(() => void) | undefined>('showUserSetup')

const route = useRoute()
const router = useRouter()

// 使用 computed 而不是直接读取，这样可以响应路由变化
const datasetId = computed(() => route.params.datasetId as string)
const dataId = computed(() => route.params.dataId as string)

const loading = ref(false)
const saving = ref(false)
const currentData = ref<InputData | null>(null)
const annotation = ref<AnnotationStep[]>([{ step: 1, tools: [] }])
const activeStep = ref('0')
const annotator = ref(localStorage.getItem('annotator') || '')
const prevId = ref<string | null>(null)
const nextId = ref<string | null>(null)

// 特殊工具定义
const SPECIAL_TOOLS = {
  finish: {
    name: 'finish',
    description: '任务已完成，无需继续执行其他操作',
    input_schema: { type: 'object', properties: {} }
  },
  clarification: {
    name: 'clarification',
    description: '需要用户进一步澄清需求或提供更多信息',
    input_schema: { type: 'object', properties: {} }
  }
}

// 判断是否是特殊工具
function isSpecialTool(toolName: string): boolean {
  return toolName === 'finish' || toolName === 'clarification'
}

// 查找特殊工具在哪个 step
function findSpecialToolStep(): number | null {
  for (let i = 0; i < annotation.value.length; i++) {
    if (annotation.value[i].tools.some(tool => isSpecialTool(tool.name))) {
      return i
    }
  }
  return null
}

// 获取指定 step 的可用工具列表
function getAvailableToolsForStep(stepIndex: number) {
  if (!currentData.value) return []
  
  const isLastStep = stepIndex === annotation.value.length - 1
  const currentStep = annotation.value[stepIndex]
  const currentStepTools = currentStep.tools
  
  // 基础工具列表（来自数据）
  const normalTools = currentData.value.tools

  if (!isLastStep) {
    return normalTools
  }

  if (currentStepTools.length > 1) {
    return normalTools
  }

  return [...normalTools, SPECIAL_TOOLS.finish, SPECIAL_TOOLS.clarification]
}

// 判断是否可以在指定 step 添加工具
function canAddToolToStep(stepIndex: number): boolean {
  const currentStep = annotation.value[stepIndex]
  
  // 如果当前 step 有特殊工具，不能再添加（因为特殊工具必须是唯一的）
  if (currentStep.tools.some(tool => isSpecialTool(tool.name))) {
    return false
  }
  return true
}

async function loadData() {
  loading.value = true
  try {
    const data = await dataAPI.getDetail(datasetId.value, dataId.value)
    currentData.value = data

    // 加载标注数据（后端已统一格式，reference_results 和 annotation 都是 AnnotationStep[] 格式）
    if (data.reference_results && data.reference_results.length > 0 && data.annotation_status === 'unlabeled') {
      annotation.value = data.reference_results
    } else if (data.annotation && data.annotation.length > 0) {
      annotation.value = data.annotation
    } else {
      annotation.value = [{ step: 1, tools: [] }]
    }

    // 加载相邻数据ID
    const neighbors = await dataAPI.getNeighbors(datasetId.value, dataId.value)
    prevId.value = neighbors.prev_id
    nextId.value = neighbors.next_id
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

function updateTool(stepIndex: number, toolIndex: number, value: any) {
  annotation.value[stepIndex].tools[toolIndex] = value
}

function removeTool(stepIndex: number, toolIndex: number) {
  annotation.value[stepIndex].tools.splice(toolIndex, 1)
}

function addTool(stepIndex: number) {
  annotation.value[stepIndex].tools.push({ name: '', arguments: {} })
}

function addStep() {
  const newStep = annotation.value.length + 1
  annotation.value.push({ step: newStep, tools: [] })
  activeStep.value = String(annotation.value.length - 1)
}

function removeStep() {
  if (annotation.value.length > 1) {
    const currentIndex = Number(activeStep.value)
    annotation.value.splice(currentIndex, 1)
    // 重新编号
    annotation.value.forEach((step, index) => {
      step.step = index + 1
    })
    activeStep.value = '0'
  }
}

// 处理标签点击（包括点击"+"按钮）
async function handleTabClick(tab: any) {
  // 如果点击的是"添加步骤"标签
  if (tab.paneName === 'add-step') {
    const oldLength = annotation.value.length
    addStep()
    // 等待DOM更新后，手动切换到新步骤
    await nextTick()
    activeStep.value = String(oldLength)  // 新步骤的索引
    return
  }
}

// 获取状态显示文本
function getStatusText(status: string): string {
  const statusMap: Record<string, string> = {
    unlabeled: '未标注',
    draft: '草稿',
    pending: '待审核',
    annotated: '已标注'
  }
  return statusMap[status] || '未知状态'
}

// 获取状态标签类型
function getStatusTagType(status: string): 'info' | 'warning' | 'danger' | 'success' | '' {
  const typeMap: Record<string, 'info' | 'warning' | 'danger' | 'success'> = {
    unlabeled: 'info',
    draft: 'warning',
    pending: 'danger',
    annotated: 'success'
  }
  return typeMap[status] || 'info'
}

// 验证提交标注的完整性（仅用于提交标注）
function validateAnnotationForSubmit(): { valid: boolean; message: string } {
  // 0. 检查是否至少有一个step
  if (annotation.value.length === 0) {
    return {
      valid: false,
      message: '至少需要一个步骤才能提交标注'
    }
  }

  // 1. 检查中间步骤都有工具且没有特殊工具
  for (let i = 0; i < annotation.value.length - 1; i++) {
    const currentStep = annotation.value[i]
    if (currentStep.tools.length === 0) {
      return {
        valid: false,
        message: `步骤${currentStep.step}没有添加任何工具，请至少添加一个工具`
      }
    }
    for (const tool of currentStep.tools) {
      if (isSpecialTool(tool.name)) {
        return {
          valid: false,
          message: `步骤${currentStep.step}不能使用特殊工具（finish/clarification），特殊工具只能在最后一个步骤使用`
        }
      }
    }    
  }

  // 2. 检查最后一个step
  const lastStep = annotation.value[annotation.value.length - 1]
  const lastStepTools = lastStep.tools
  
  // 2.1 最后一个step必须有且只有一个工具
  if (lastStepTools.length !== 1) {
    return {
      valid: false,
      message: `最后一个步骤（步骤${lastStep.step}）必须有且只有一个工具，当前有${lastStepTools.length}个工具`
    }
  }
  
  // 2.2 这个工具必须是特殊工具
  const lastTool = lastStepTools[0]
  if (!isSpecialTool(lastTool.name)) {
    return {
      valid: false,
      message: `最后一个步骤（步骤${lastStep.step}）必须使用特殊工具（finish 或 clarification），当前使用的是：${lastTool.name}`
    }
  }
  
  return { valid: true, message: '' }
}

async function saveDraft() {
  await saveAnnotationWithStatus('draft')
}

async function submitAnnotation() {
  // 提交标注前，先进行完整性验证
  const validation = validateAnnotationForSubmit()
  if (!validation.valid) {
    ElMessage.warning(validation.message)
    return
  }
  
  await saveAnnotationWithStatus('annotated')
}

async function submitPending() {
  await saveAnnotationWithStatus('pending')
}

async function saveAnnotationWithStatus(status: 'draft' | 'annotated' | 'pending') {
  if (!annotator.value) {
    ElMessage.warning('请输入标注人员姓名')
    return
  }

  // 基础验证：检查是否有未选择工具名的工具
  for (const step of annotation.value) {
    for (const tool of step.tools) {
      if (!tool.name) {
        ElMessage.warning(`步骤${step.step}存在未选择的工具`)
        return
      }
    }
  }

  saving.value = true
  try {
    localStorage.setItem('annotator', annotator.value)
    await annotationAPI.save(datasetId.value, dataId.value, {
      annotation: annotation.value,
      status,
      annotator: annotator.value
    })
    
    const statusText = status === 'draft' ? '草稿保存成功' : 
                       status === 'pending' ? '已标记为待审核' : '标注提交成功'
    ElMessage.success(statusText)
    
    // 如果是提交，跳转到下一条或返回列表
    if (status !== 'draft') {
      if (nextId.value) {
        router.push(`/datasets/${datasetId.value}/data/${nextId.value}/annotate`)
      } else {
        router.push(`/datasets/${datasetId.value}/data`)
      }
    }
  } catch (error) {
    console.error(error)
  } finally {
    saving.value = false
  }
}

function resetAnnotation() {
  annotation.value = [{ step: 1, tools: [] }]
  activeStep.value = '0'
}

function goToPrev() {
  if (prevId.value) {
    router.push(`/datasets/${datasetId.value}/data/${prevId.value}/annotate`)
  }
}

function goToNext() {
  if (nextId.value) {
    router.push(`/datasets/${datasetId.value}/data/${nextId.value}/annotate`)
  }
}

function changeAnnotator() {
  if (showUserSetup) {
    showUserSetup()
  }
}

// 监听 localStorage 的变化，实时更新标注人姓名
let checkAnnotatorInterval: number | null = null

// 监听路由参数变化，重新加载数据
watch(() => route.params.dataId, (newDataId, oldDataId) => {
  if (newDataId && newDataId !== oldDataId) {
    // 重置状态
    annotation.value = [{ step: 1, tools: [] }]
    activeStep.value = '0'
    // 重新加载数据
    loadData()
  }
})

onMounted(() => {
  loadData()
  
  // 首次加载时，如果没有设置姓名，强制设置
  if (!annotator.value && showUserSetup) {
    setTimeout(() => {
      showUserSetup()
    }, 500)
  }
  
  // 使用 setInterval 检查 localStorage 变化（因为 localStorage 没有原生监听事件）
  checkAnnotatorInterval = setInterval(() => {
    const currentAnnotator = localStorage.getItem('annotator') || ''
    if (currentAnnotator !== annotator.value) {
      annotator.value = currentAnnotator
    }
  }, 500)
})

onUnmounted(() => {
  if (checkAnnotatorInterval) {
    clearInterval(checkAnnotatorInterval)
  }
})
</script>

<style scoped>
.annotation-page {
  height: 100vh;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}

.section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.section h3 {
  margin-bottom: 12px;
  font-size: 16px;
}

.task-content {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  line-height: 1.6;
}

.intent-item {
  margin-bottom: 8px;
}

.intent-name {
  font-size: 14px;
  font-weight: 600;
  color: #409EFF;
  margin-bottom: 4px;
}

.intent-desc {
  font-size: 12px;
  color: #666;
  margin-left: 12px;
  line-height: 1.4;
}

.tool-item {
  padding: 12px;
  margin-bottom: 8px;
  border: 1px solid #eee;
  border-radius: 4px;
}

.tool-item h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
}

.annotation-area {
  padding: 20px;
}

.annotation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.annotation-header h2 {
  margin: 0;
}

.tools-list {
  margin-top: 20px;
}

.tool-form {
  margin-bottom: 20px;
}

.action-buttons {
  margin-top: 30px;
  padding-top: 20px;
  border-top: 2px solid #eee;
  display: flex;
  align-items: center;
  gap: 10px;
}

.annotator-display {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: #f5f7fa;
  border-radius: 4px;
  border: 1px solid #dcdfe6;
}

.annotator-display .label {
  color: #606266;
  font-size: 14px;
  margin-right: 8px;
}

.annotator-display .name {
  color: #409EFF;
  font-weight: 600;
  font-size: 14px;
}

.add-tool-hint,
.add-step-hint {
  margin-top: 12px;
  padding: 8px 12px;
  background: #fff3e0;
  border-left: 4px solid #ff9800;
  border-radius: 4px;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

.add-step-hint {
  margin-top: 10px;
  display: inline-block;
}
</style>

