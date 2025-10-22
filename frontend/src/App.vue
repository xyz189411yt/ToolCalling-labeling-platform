<template>
  <el-config-provider :locale="zhCn">
    <router-view />
    <UserSetup ref="userSetupRef" />
  </el-config-provider>
</template>

<script setup lang="ts">
import { ref, provide } from 'vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import UserSetup from '@/components/UserSetup.vue'

const userSetupRef = ref()

// 提供给子组件调用的方法
provide('showUserSetup', () => {
  const currentName = localStorage.getItem('annotator') || ''
  userSetupRef.value?.show(currentName)
})
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

body {
  margin: 0;
  padding: 0;
}

* {
  box-sizing: border-box;
}
</style>

