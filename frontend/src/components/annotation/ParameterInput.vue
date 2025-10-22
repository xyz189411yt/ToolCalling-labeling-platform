<template>
  <div class="parameter-input">
    <div class="param-header">
      <label>
        <span v-if="required" class="required">*</span>
        {{ paramName }}
        <span class="type-hint">({{ typeHint }})</span>
      </label>
      <el-button
        v-if="removable"
        @click="$emit('remove')"
        size="small"
        type="danger"
        text
      >
        删除
      </el-button>
    </div>

    <div v-if="paramSchema.description" class="param-description">
      {{ paramSchema.description }}
    </div>

    <!-- anyOf 多类型选择器 -->
    <div v-if="hasMultipleTypes" class="anyof-selector">
      <el-select 
        v-model="selectedTypeIndex" 
        placeholder="选择类型" 
        style="margin-bottom: 12px"
        @change="onTypeChange"
      >
        <el-option
          v-for="(typeSchema, index) in normalizedSchema.anyOf"
          :key="index"
          :label="getTypeLabel(typeSchema)"
          :value="index"
        />
      </el-select>
      
      <!-- 递归渲染选中的类型 -->
      <ParameterInput
        v-if="selectedTypeIndex !== null && normalizedSchema.anyOf"
        :param-name="paramName"
        :param-schema="normalizedSchema.anyOf[selectedTypeIndex]"
        :model-value="modelValue"
        @update:model-value="$emit('update:modelValue', $event)"
        :removable="false"
      />
    </div>

    <!-- 基础类型 -->
    <div v-else-if="isBasicType">
      <!-- 字符串 -->
      <el-input
        v-if="paramType === 'string' && !paramSchema.enum"
        :model-value="modelValue"
        @update:model-value="$emit('update:modelValue', $event)"
        placeholder="请输入"
      />

      <!-- 枚举 -->
      <el-select
        v-else-if="paramSchema.enum"
        :model-value="modelValue"
        @update:model-value="$emit('update:modelValue', $event)"
        placeholder="请选择"
      >
        <el-option
          v-for="option in paramSchema.enum"
          :key="option"
          :label="option"
          :value="option"
        />
      </el-select>

      <!-- 数字 -->
      <el-input-number
        v-else-if="paramType === 'integer' || paramType === 'number'"
        :model-value="modelValue"
        @update:model-value="$emit('update:modelValue', $event)"
      />

      <!-- 布尔值 -->
      <el-switch
        v-else-if="paramType === 'boolean'"
        :model-value="booleanValue"
        @update:model-value="$emit('update:modelValue', $event)"
      />
    </div>

    <!-- 数组类型 -->
    <div v-else-if="paramType === 'array'" class="array-input">
      <div
        v-for="(item, index) in arrayValue"
        :key="index"
        class="array-item"
      >
        <ParameterInput
          :param-name="`项${index + 1}`"
          :param-schema="paramSchema.items || {}"
          :model-value="item"
          @update:model-value="updateArrayItem(index, $event)"
          :removable="true"
          @remove="removeArrayItem(index)"
        />
      </div>
      <el-button @click="addArrayItem" size="small">添加项</el-button>
    </div>

    <!-- 对象类型 -->
    <div v-else-if="paramType === 'object'" class="object-input">
      <el-card>
        <div v-for="(propSchema, propName) in paramSchema.properties" :key="propName" style="margin-bottom: 12px">
          <ParameterInput
            :param-name="propName"
            :param-schema="propSchema"
            :model-value="objectValue[propName]"
            @update:model-value="updateObjectProp(propName, $event)"
            :required="paramSchema.required?.includes(propName)"
          />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { Property } from '@/types/common'
import { normalizeAnyOf } from '@/utils/schema'

const props = defineProps<{
  paramName: string
  paramSchema: Property
  modelValue: any
  required?: boolean
  removable?: boolean
}>()

const emit = defineEmits(['update:modelValue', 'remove'])

// 标准化schema（处理anyOf）
const normalizedSchema = computed(() => {
  return normalizeAnyOf(props.paramSchema)
})

// 检查是否有多个类型（anyOf多类型）
const hasMultipleTypes = computed(() => {
  return normalizedSchema.value.anyOf && normalizedSchema.value.anyOf.length > 1
})

// anyOf 类型选择
const selectedTypeIndex = ref<number | null>(0)

// 参数类型
const paramType = computed(() => {
  // 如果是 anyOf 多类型，type 为空，不应该返回默认值
  if (hasMultipleTypes.value) {
    return null
  }
  return normalizedSchema.value.type || 'string'
})

// 类型提示
const typeHint = computed(() => {
  if (props.paramSchema.enum) return '枚举'
  const typeMap: Record<string, string> = {
    string: '字符串',
    integer: '整数',
    number: '数字',
    boolean: '布尔',
    array: '数组',
    object: '对象'
  }
  return paramType.value ? typeMap[paramType.value] || '未知' : '未知'
})

// 是否基础类型
const isBasicType = computed(() => {
  if (!paramType.value) return false
  return ['string', 'integer', 'number', 'boolean'].includes(paramType.value)
})

// 数组值
const arrayValue = computed(() => {
  return Array.isArray(props.modelValue) ? props.modelValue : []
})

// 对象值
const objectValue = computed(() => {
  return typeof props.modelValue === 'object' && props.modelValue !== null ? props.modelValue : {}
})

// 布尔值（处理各种可能的输入格式）
const booleanValue = computed(() => {
  const value = props.modelValue
  
  // 如果是 boolean 类型，直接返回
  if (typeof value === 'boolean') {
    return value
  }
  
  // 处理字符串 "true"/"false"（可能来自 JSON 序列化）
  if (typeof value === 'string') {
    return value.toLowerCase() === 'true'
  }
  
  // 处理数字（0 为 false，非 0 为 true）
  if (typeof value === 'number') {
    return value !== 0
  }
  
  // undefined 或 null 返回 false
  return false
})

// 添加数组项
function addArrayItem() {
  const newArray = [...arrayValue.value, getDefaultValue(props.paramSchema.items || {})]
  emit('update:modelValue', newArray)
}

// 更新数组项
function updateArrayItem(index: number, value: any) {
  const newArray = [...arrayValue.value]
  newArray[index] = value
  emit('update:modelValue', newArray)
}

// 删除数组项
function removeArrayItem(index: number) {
  const newArray = arrayValue.value.filter((_: any, i: number) => i !== index)
  emit('update:modelValue', newArray)
}

// 更新对象属性
function updateObjectProp(propName: string, value: any) {
  const newObj = { ...objectValue.value, [propName]: value }
  emit('update:modelValue', newObj)
}

// 获取默认值
function getDefaultValue(schema: Property): any {
  const type = schema.type || 'string'
  const defaultValues: Record<string, any> = {
    string: '',
    integer: 0,
    number: 0,
    boolean: false,
    array: [],
    object: {}
  }
  return defaultValues[type]
}

// 获取类型显示标签
function getTypeLabel(typeSchema: Property): string {
  const typeMap: Record<string, string> = {
    string: '字符串',
    integer: '整数',
    number: '数字',
    boolean: '布尔',
    array: '数组',
    object: '对象'
  }
  return typeMap[typeSchema.type || ''] || '未知类型'
}

// 类型切换时重置值
function onTypeChange() {
  if (selectedTypeIndex.value !== null && normalizedSchema.value.anyOf) {
    const newTypeSchema = normalizedSchema.value.anyOf[selectedTypeIndex.value]
    const defaultValue = getDefaultValue(newTypeSchema)
    emit('update:modelValue', defaultValue)
  }
}

// 监听 schema 变化，重置类型选择
watch(() => props.paramSchema, () => {
  selectedTypeIndex.value = 0
}, { deep: true })
</script>

<style scoped>
.parameter-input {
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: #fafafa;
}

.param-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-weight: 500;
}

.required {
  color: red;
  margin-right: 4px;
}

.type-hint {
  color: #999;
  font-size: 12px;
  font-weight: normal;
}

.param-description {
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.array-input,
.object-input {
  padding: 8px;
  background: #fff;
  border-radius: 4px;
}

.array-item {
  margin-bottom: 8px;
}

.anyof-selector {
  padding: 8px;
  background: #fff3e0;
  border-radius: 4px;
  border: 1px solid #ffb74d;
}
</style>

