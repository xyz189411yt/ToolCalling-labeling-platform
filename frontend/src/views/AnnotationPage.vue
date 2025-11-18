<template>
  <div class="annotation-page" v-loading="loading">
    <el-container>
      <!-- 顶部导航 -->
      <el-header height="60px" style="border-bottom: 1px solid #eee">
        <div class="header-content">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/datasets' }">数据集列表</el-breadcrumb-item>
            <el-breadcrumb-item :to="{ path: `/datasets/${datasetId}/data`, query: route.query }">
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
                  <!-- 步骤管理按钮组 -->
                  <div class="step-actions">
                    <el-button 
                      @click="insertStep(index, 'before')" 
                      type="primary" 
                      plain
                    >
                      在此前插入步骤
                    </el-button>
                    <el-button 
                      @click="insertStep(index, 'after')" 
                      type="primary" 
                      plain
                      :disabled="!canInsertAfterStep(index)"
                    >
                      在此后插入步骤
                    </el-button>
                    <el-button 
                      @click="removeStep" 
                      type="danger" 
                      plain
                      :disabled="annotation.length <= 1"
                    >
                      删除当前步骤
                    </el-button>
                  </div>
                  
                  <!-- 插入按钮禁用提示 -->
                  <div v-if="!canInsertAfterStep(index)" class="insert-hint">
                    ℹ️ 当前步骤有特殊工具（finish/clarification），无法在其后插入步骤
                  </div>
                </div>
              </el-tab-pane>
              <!-- 添加步骤的特殊 tab -->
              <el-tab-pane name="add-step">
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

// 从 URL query 读取筛选条件（用于上一条/下一条功能）
const filterStatus = computed(() => route.query.status as string || 'all')
const filterSearch = computed(() => route.query.search as string || '')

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

// ========== 特殊工具相关辅助函数 ==========

// 判断是否是特殊工具
function isSpecialTool(toolName: string): boolean {
  return toolName === 'finish' || toolName === 'clarification'
}

// 检查指定步骤是否包含特殊工具
function stepHasSpecialTool(stepIndex: number): boolean {
  const currentStep = annotation.value[stepIndex]
  return currentStep.tools.some(tool => isSpecialTool(tool.name))
}

// 查找特殊工具在哪个 step
function findSpecialToolStep(): number | null {
  for (let i = 0; i < annotation.value.length; i++) {
    if (stepHasSpecialTool(i)) {
      return i
    }
  }
  return null
}

// ========== 步骤管理相关辅助函数 ==========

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
  // 如果当前 step 有特殊工具，不能再添加（因为特殊工具必须是唯一的）
  return !stepHasSpecialTool(stepIndex)
}

// 判断是否可以在指定 step 后插入新步骤
function canInsertAfterStep(stepIndex: number): boolean {
  // 如果当前步骤有特殊工具，不能在其后插入（因为特殊工具必须在最后一步）
  return !stepHasSpecialTool(stepIndex)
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

    // 加载相邻数据ID（传递筛选条件，确保上一条/下一条在筛选结果内）
    const neighbors = await dataAPI.getNeighbors(
      datasetId.value, 
      dataId.value,
      filterStatus.value,
      filterSearch.value
    )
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

// 智能添加步骤：确保最后一步始终有特殊工具，且不改变一般工具的位置
async function addStep() {
  const lastStepIndex = annotation.value.length - 1
  const hasSpecialTool = stepHasSpecialTool(lastStepIndex)
  
  if (hasSpecialTool) {
    // 情况1：最后一步有特殊工具
    // → 复用 insertStep 在最后一步前插入空步骤
    await insertStep(lastStepIndex, 'before')
    
  } else {
    // 情况2：最后一步无特殊工具（有一般工具或空步骤）
    // → 添加finish步骤（一个步骤）
    // → 原有工具的位置不变（重要！一般工具的位置有业务含义）
    const finishStep: AnnotationStep = { 
      step: annotation.value.length + 2, 
      tools: [{ name: 'finish', arguments: {} }] 
    }
    annotation.value.push(finishStep)
    
    // 重新编号所有步骤
    annotation.value.forEach((step, index) => {
      step.step = index + 1
    })
  }
  // 跳转到新的 finish 步骤（倒数第一步）
  const newStepIndex = annotation.value.length - 1
  await nextTick()
  activeStep.value = String(newStepIndex)
  
  ElMessage.success('已添加新步骤')
}

// 通用的插入步骤函数
async function insertStep(stepIndex: number, position: 'before' | 'after') {
  // 计算插入位置
  const insertPosition = position === 'before' ? stepIndex : stepIndex + 1
  
  // 创建新的空步骤（临时步骤号，后面会重新编号）
  const newStep: AnnotationStep = { step: insertPosition + 1, tools: [] }
  
  // 插入新步骤
  annotation.value.splice(insertPosition, 0, newStep)
  
  // 重新编号所有步骤
  annotation.value.forEach((step, index) => {
    step.step = index + 1
  })
  
  // 自动切换到新插入的步骤
  await nextTick()
  activeStep.value = String(insertPosition)
  
  // 提示消息
  const positionText = position === 'before' ? '前' : '后'
  ElMessage.success(`已在步骤${stepIndex + 1}${positionText}插入新步骤`)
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

// 验证并自动补全标注（仅用于提交标注）
function validateAndCompleteAnnotation(): { valid: boolean; message: string; autoCompleted: boolean } {
  // 0. 检查是否至少有一个step
  if (annotation.value.length === 0) {
    return {
      valid: false,
      message: '至少需要一个步骤才能提交标注',
      autoCompleted: false
    }
  }

  // 1. 检查中间步骤都有工具且没有特殊工具
  for (let i = 0; i < annotation.value.length - 1; i++) {
    const currentStep = annotation.value[i]
    if (currentStep.tools.length === 0) {
      return {
        valid: false,
        message: `步骤${currentStep.step}没有添加任何工具，请至少添加一个工具`,
        autoCompleted: false
      }
    }
    for (const tool of currentStep.tools) {
      if (isSpecialTool(tool.name)) {
        return {
          valid: false,
          message: `步骤${currentStep.step}不能使用特殊工具（finish/clarification），特殊工具只能在最后一个步骤使用`,
          autoCompleted: false
        }
      }
    }    
  }

  // 2. 检查最后一个step
  const lastStep = annotation.value[annotation.value.length - 1]
  const lastStepTools = lastStep.tools
  
  // 2.1 检查最后一步是否有特殊工具
  const specialTools = lastStepTools.filter(tool => isSpecialTool(tool.name))
  
  if (specialTools.length > 0) {
    // 有特殊工具：检查是否唯一
    if (lastStepTools.length !== 1) {
      return {
        valid: false,
        message: `最后一个步骤（步骤${lastStep.step}）有特殊工具，但不是唯一工具。特殊工具必须是最后一步的唯一工具，请删除其他工具或将特殊工具单独放在一步`,
        autoCompleted: false
      }
    }
    // 特殊工具是唯一的，验证通过
    return { valid: true, message: '', autoCompleted: false }
    
  } else {
    // 没有特殊工具：自动添加 finish 步骤
    const finishStep: AnnotationStep = {
      step: annotation.value.length + 1,
      tools: [{ name: 'finish', arguments: {} }]
    }
    annotation.value.push(finishStep)
    
    // 重新编号
    annotation.value.forEach((step, index) => {
      step.step = index + 1
    })
    
    return { 
      valid: true, 
      message: '', 
      autoCompleted: true 
    }
  }
}

async function saveDraft() {
  await saveAnnotationWithStatus('draft')
}

async function submitAnnotation() {
  // 提交标注前，先进行完整性验证并自动补全
  const validation = validateAndCompleteAnnotation()
  if (!validation.valid) {
    ElMessage.warning(validation.message)
    return
  }
  
  // 保存标注
  await saveAnnotationWithStatus('annotated', validation.autoCompleted)
}

async function submitPending() {
  await saveAnnotationWithStatus('pending')
}

async function saveAnnotationWithStatus(status: 'draft' | 'annotated' | 'pending', autoCompleted: boolean = false) {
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
    
    // 根据状态和是否自动补全显示不同消息
    let statusText = ''
    if (status === 'draft') {
      statusText = '草稿保存成功'
    } else if (status === 'pending') {
      statusText = '已标记为待审核'
    } else {
      // status === 'annotated'
      statusText = autoCompleted ? '标注提交成功，已自动添加默认 finish 工具' : '标注提交成功'
    }
    ElMessage.success(statusText)
    
    // 如果是提交，跳转到下一条或返回列表
    if (status !== 'draft') {
      if (nextId.value) {
        // 跳转到下一条时保留筛选条件
        router.push({
          path: `/datasets/${datasetId.value}/data/${nextId.value}/annotate`,
          query: route.query
        })
      } else {
        // 返回列表时保留筛选条件
        router.push({
          path: `/datasets/${datasetId.value}/data`,
          query: route.query
        })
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
    // 跳转时保留筛选条件
    router.push({
      path: `/datasets/${datasetId.value}/data/${prevId.value}/annotate`,
      query: route.query
    })
  }
}

function goToNext() {
  if (nextId.value) {
    // 跳转时保留筛选条件
    router.push({
      path: `/datasets/${datasetId.value}/data/${nextId.value}/annotate`,
      query: route.query
    })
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

.step-actions {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
  display: flex;
  gap: 12px;
}

.insert-hint {
  margin-top: 12px;
  padding: 8px 12px;
  background: #fff3e0;
  border-left: 4px solid #ff9800;
  border-radius: 4px;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}
</style>

