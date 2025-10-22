<template>
  <div class="chat-history">
    <div class="chat-title">💬 对话历史</div>
    <div v-if="chatHistory && chatHistory.length > 0" class="chat-messages">
      <div
        v-for="(message, index) in chatHistory"
        :key="index"
        :class="['message', message.role]"
      >
        <div class="message-header">
          <span class="role-icon">{{ message.role === 'user' ? '👤' : '🤖' }}</span>
          <span class="role-text">{{ message.role === 'user' ? '用户' : '助手' }}</span>
          <span class="turn-id">(轮次{{ message.turn_id }})</span>
        </div>
        <div class="message-content">{{ message.content }}</div>
      </div>
    </div>
    <div v-else class="empty-state">
      <span style="color: #999; font-size: 14px">暂无对话历史</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ChatMessage } from '@/types/common'

defineProps<{
  chatHistory: ChatMessage[]
}>()
</script>

<style scoped>
.chat-history {
  margin-bottom: 16px;
}

.chat-title {
  font-weight: bold;
  margin-bottom: 12px;
  font-size: 16px;
}

.chat-messages {
  max-height: 400px;
  overflow-y: auto;
}

.message {
  padding: 12px;
  margin-bottom: 8px;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.message.user {
  background: #e3f2fd;
}

.message.assistant {
  background: #f5f5f5;
}

.message-header {
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.role-icon {
  margin-right: 4px;
}

.role-text {
  font-weight: 500;
}

.turn-id {
  color: #999;
  margin-left: 4px;
}

.message-content {
  line-height: 1.6;
  white-space: pre-wrap;
}

.empty-state {
  padding: 20px;
  text-align: center;
  background: #f5f5f5;
  border-radius: 4px;
  border: 1px dashed #ddd;
}
</style>

