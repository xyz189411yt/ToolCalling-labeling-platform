<template>
  <div class="parameter-form">
    <!-- 工具选择 -->
    <div class="tool-selector">
      <el-select
        v-model="currentTool"
        placeholder="选择工具"
        @change="onToolChange"
        style="flex: 1"
      >
        <el-option
          v-for="tool in availableTools"
          :key="tool.name"
          :label="tool.name"
          :value="tool.name"
        >
          <div>
            <div>{{ tool.name }}</div>
            <div style="font-size: 12px; color: #999">{{ tool.description }}</div>
          </div>
        </el-option>
      </el-select>
      <el-button @click="removeTool" type="danger" size="small">删除工具</el-button>
    </div>

    <!-- 参数输入区 -->
    <div v-if="currentTool" class="parameters">
      <div v-if="currentToolDescription" class="tool-description">
        📝 {{ currentToolDescription }}
      </div>

      <!-- 必选参数 -->
      <div v-for="param in requiredParams" :key="param" class="param-item">
        <ParameterInput
          :param-name="param"
          :param-schema="getParamSchema(param)"
          :model-value="formData[param]"
          @update:model-value="updateParam(param, $event)"
          :required="true"
        />
      </div>

      <!-- 已添加的可选参数 -->
      <div v-for="param in addedOptionalParams" :key="param" class="param-item">
        <ParameterInput
          :param-name="param"
          :param-schema="getParamSchema(param)"
          :model-value="formData[param]"
          @update:model-value="updateParam(param, $event)"
          :required="false"
          :removable="true"
          @remove="removeParam(param)"
        />
      </div>

      <!-- 添加可选参数 -->
      <div v-if="unaddedOptionalParams.length > 0" class="add-param-selector">
        <el-select
          v-model="paramToAdd"
          placeholder="+ 添加可选参数"
          @change="addParam"
          clearable
          style="width: 100%"
        >
          <el-option
            v-for="param in unaddedOptionalParams"
            :key="param"
            :label="param"
            :value="param"
          >
            <div>
              <div>{{ param }}</div>
              <div style="font-size: 12px; color: #999">
                {{ getParamSchema(param).description || '可选参数' }}
              </div>
            </div>
          </el-option>
        </el-select>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { Tool, Property } from '@/types/common'
import ParameterInput from './ParameterInput.vue'
import { filterParameters, getRequiredParams, getOptionalParams } from '@/utils/schema'

const props = defineProps<{
  availableTools: Tool[]
  defaultArgs: Record<string, any>
  modelValue: {
    name: string
    arguments: Record<string, any>
  }
}>()

const emit = defineEmits(['update:modelValue', 'remove'])

const currentTool = ref('')
const formData = ref<Record<string, any>>({})
const addedOptionalParams = ref<string[]>([])
const paramToAdd = ref('')

// 当前工具对象
const currentToolObject = computed(() => {
  return props.availableTools.find(t => t.name === currentTool.value)
})

// 当前工具的schema
const currentToolSchema = computed(() => {
  return currentToolObject.value?.input_schema
})

// 当前工具的描述
const currentToolDescription = computed(() => {
  return currentToolObject.value?.description || ''
})

// 过滤后的schema
const filteredSchema = computed(() => {
  if (!currentToolSchema.value) return null
  return filterParameters(currentToolSchema.value, props.defaultArgs)
})

// 必选参数
const requiredParams = computed(() => {
  if (!filteredSchema.value) return []
  return getRequiredParams(filteredSchema.value, props.defaultArgs)
})

// 可选参数
const optionalParams = computed(() => {
  if (!filteredSchema.value) return []
  return getOptionalParams(filteredSchema.value, props.defaultArgs)
})

// 未添加的可选参数
const unaddedOptionalParams = computed(() => {
  return optionalParams.value.filter(p => !addedOptionalParams.value.includes(p))
})

// 获取参数schema
function getParamSchema(paramName: string): Property {
  return filteredSchema.value?.properties?.[paramName] || {}
}

// 更新参数值
function updateParam(paramName: string, value: any) {
  formData.value[paramName] = value
  emitUpdate()
}

// 移除参数
function removeParam(paramName: string) {
  delete formData.value[paramName]
  const index = addedOptionalParams.value.indexOf(paramName)
  if (index > -1) {
    addedOptionalParams.value.splice(index, 1)
  }
  emitUpdate()
}

// 添加参数
function addParam() {
  if (paramToAdd.value && !addedOptionalParams.value.includes(paramToAdd.value)) {
    addedOptionalParams.value.push(paramToAdd.value)
    // 清空选择器，允许继续添加其他参数
    paramToAdd.value = ''
  }
}

// 移除工具
function removeTool() {
  emit('remove')
}

// 工具变化
function onToolChange() {
  formData.value = {}
  addedOptionalParams.value = []
  emitUpdate()
}

// 发送更新事件
function emitUpdate() {
  emit('update:modelValue', {
    name: currentTool.value,
    arguments: { ...formData.value }
  })
}

// 初始化
watch(() => props.modelValue, (val) => {
  if (val) {
    currentTool.value = val.name
    formData.value = { ...val.arguments }
    
    // 检测已添加的可选参数
    addedOptionalParams.value = Object.keys(val.arguments).filter(key =>
      optionalParams.value.includes(key)
    )
  }
}, { immediate: true })
</script>

<style scoped>
.parameter-form {
  padding: 16px;
  border: 1px solid #eee;
  border-radius: 4px;
  background: #fff;
}

.tool-selector {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.parameters {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.tool-description {
  padding: 12px 16px;
  background: #f0f9ff;
  border-left: 4px solid #409EFF;
  border-radius: 4px;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 16px;
}

.param-item {
  margin-bottom: 12px;
}

.add-param-selector {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  border: 1px dashed #dcdfe6;
}
</style>

