<template>
  <n-layout has-sider class="layout">
    <n-layout-sider
      bordered
      collapse-mode="width"
      :collapsed-width="64"
      :width="240"
      :collapsed="collapsed"
      show-trigger
      @collapse="collapsed = true"
      @expand="collapsed = false"
    >
      <div class="logo">
        <span v-if="!collapsed">培训管理系统</span>
        <span v-else>培</span>
      </div>
      <n-menu
        :collapsed="collapsed"
        :collapsed-width="64"
        :collapsed-icon-size="22"
        :options="menuOptions"
        :value="activeKey"
        @update:value="handleMenuClick"
      />
    </n-layout-sider>
    <n-layout>
      <n-layout-header bordered class="header">
        <div class="header-right">
          <n-dropdown :options="userOptions" @select="handleUserSelect">
            <n-button text>
              <template #icon>
                <n-icon><PersonOutline /></n-icon>
              </template>
              {{ userStore.username }}
            </n-button>
          </n-dropdown>
        </div>
      </n-layout-header>
      <n-layout-content class="content">
        <router-view />
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useDialog, useMessage } from 'naive-ui'
import {
  HomeOutline,
  SchoolOutline,
  PeopleOutline,
  PersonOutline,
  CreateOutline,
  CheckmarkCircleOutline,
  NewspaperOutline,
  RibbonOutline,
  ThumbsUpOutline,
  BarChartOutline,
  LogOutOutline
} from '@vicons/ionicons5'
import { NIcon } from 'naive-ui'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const dialog = useDialog()
const message = useMessage()

const collapsed = ref(false)

const activeKey = computed(() => route.name)

const renderIcon = (icon) => {
  return () => h(NIcon, null, { default: () => h(icon) })
}

const menuOptions = [
  { label: '仪表盘', key: 'Dashboard', icon: renderIcon(HomeOutline) },
  { label: '培训班管理', key: 'Trainings', icon: renderIcon(SchoolOutline) },
  { label: '讲师管理', key: 'Instructors', icon: renderIcon(PeopleOutline) },
  { label: '学员管理', key: 'Students', icon: renderIcon(PersonOutline) },
  { label: '报名管理', key: 'Enrollments', icon: renderIcon(CreateOutline) },
  { label: '签到管理', key: 'CheckIns', icon: renderIcon(CheckmarkCircleOutline) },
  { label: '考试成绩', key: 'Exams', icon: renderIcon(NewspaperOutline) },
  { label: '证书管理', key: 'Certificates', icon: renderIcon(RibbonOutline) },
  { label: '满意度调查', key: 'Satisfaction', icon: renderIcon(ThumbsUpOutline) },
  { label: '统计报表', key: 'Statistics', icon: renderIcon(BarChartOutline) }
]

const userOptions = [
  { label: '退出登录', key: 'logout', icon: renderIcon(LogOutOutline) }
]

const handleMenuClick = (key) => {
  router.push({ name: key })
}

const handleUserSelect = (key) => {
  if (key === 'logout') {
    dialog.warning({
      title: '确认退出',
      content: '确定要退出登录吗？',
      positiveText: '确定',
      negativeText: '取消',
      onPositiveClick: () => {
        userStore.logout()
        message.success('已退出登录')
        router.push('/login')
      }
    })
  }
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #eee;
}

.header {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 24px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.content {
  padding: 24px;
  background: #f5f7fa;
  min-height: calc(100vh - 64px);
}
</style>
