<template>
  <div v-if="mentions && mentions.length > 0" class="mentions-container">
    <div class="mentions-title">🏷️ 关键信息</div>
    <div v-for="mention in mentions" :key="mention.name" class="mention-group">
      <span class="mention-label">{{ mention.name }}:</span>
      <el-tag
        v-for="(content, index) in getContentArray(mention.content)"
        :key="index"
        @click="copyToClipboard(content)"
        class="mention-tag"
        type="info"
      >
        {{ content }}
      </el-tag>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ElMessage } from 'element-plus'
import type { Mention } from '@/types/common'

defineProps<{
  mentions: Mention[]
}>()

function getContentArray(content: string | string[]): string[] {
  return Array.isArray(content) ? content : [content]
}

async function copyToClipboard(text: string) {
  try {
    // 优先使用 Clipboard API
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text)
      ElMessage.success(`已复制: ${text}`)
    } else {
      // fallback 方法：使用传统的 execCommand
      const textArea = document.createElement('textarea')
      textArea.value = text
      textArea.style.position = 'fixed'
      textArea.style.left = '-999999px'
      textArea.style.top = '-999999px'
      document.body.appendChild(textArea)
      textArea.focus()
      textArea.select()
      
      try {
        const successful = document.execCommand('copy')
        if (successful) {
          ElMessage.success(`已复制: ${text}`)
        } else {
          ElMessage.error('复制失败')
        }
      } catch (err) {
        ElMessage.error('复制失败')
      } finally {
        document.body.removeChild(textArea)
      }
    }
  } catch (err) {
    ElMessage.error('复制失败')
  }
}
</script>

<style scoped>
.mentions-container {
  padding: 16px;
  background: #f0f9ff;
  border-radius: 4px;
  margin-bottom: 16px;
}

.mentions-title {
  font-weight: bold;
  margin-bottom: 12px;
  font-size: 16px;
}

.mention-group {
  margin-bottom: 8px;
}

.mention-label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
}

.mention-tag {
  margin-right: 8px;
  cursor: pointer;
}

.mention-tag:hover {
  opacity: 0.8;
}
</style>

