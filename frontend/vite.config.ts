import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    host: '0.0.0.0',  // 允许外部访问（局域网）
    port: 50328,       // 端口号，可以改成任意可用端口
    proxy: {
      '/api': {
        target: 'http://localhost:50327',  // 后端实际运行的端口
        changeOrigin: true
      }
    }
  }
})

