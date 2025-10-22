<template>
  <el-dialog
    v-model="visible"
    title="设置标注人员信息"
    width="400px"
    :close-on-click-modal="false"
    :close-on-press-escape="false"
    :show-close="false"
  >
    <el-form :model="form" label-width="100px">
      <el-form-item label="姓名" required>
        <el-input
          v-model="form.annotator"
          placeholder="请输入您的姓名"
          maxlength="20"
          show-word-limit
        />
      </el-form-item>
      <el-alert
        type="info"
        :closable="false"
        style="margin-top: 12px"
      >
        <template #default>
          <div style="font-size: 13px">
            💡 提示：此姓名将用于所有标注记录，请确保输入正确。<br/>
            设置后可在页面右上角修改。
          </div>
        </template>
      </el-alert>
    </el-form>
    <template #footer>
      <el-button type="primary" @click="confirm" :disabled="!form.annotator.trim()">
        确定
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const visible = ref(false)
const form = ref({
  annotator: ''
})

const emit = defineEmits(['confirmed'])

onMounted(() => {
  const savedAnnotator = localStorage.getItem('annotator')
  if (!savedAnnotator) {
    visible.value = true
  }
})

function confirm() {
  const name = form.value.annotator.trim()
  if (name) {
    localStorage.setItem('annotator', name)
    visible.value = false
    emit('confirmed', name)
  }
}

// 提供外部调用的方法（用于修改姓名）
function show(currentName: string = '') {
  form.value.annotator = currentName
  visible.value = true
}

defineExpose({ show })
</script>

