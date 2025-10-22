import { createRouter, createWebHistory } from 'vue-router'
import DatasetList from '@/views/DatasetList.vue'
import DataList from '@/views/DataList.vue'
import AnnotationPage from '@/views/AnnotationPage.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/datasets'
    },
    {
      path: '/datasets',
      name: 'DatasetList',
      component: DatasetList
    },
    {
      path: '/datasets/:datasetId/data',
      name: 'DataList',
      component: DataList
    },
    {
      path: '/datasets/:datasetId/data/:dataId/annotate',
      name: 'AnnotationPage',
      component: AnnotationPage
    }
  ]
})

export default router

