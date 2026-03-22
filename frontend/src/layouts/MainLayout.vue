<template>
  <div class="main-layout cyber-grid-bg">
    <!-- TopBar -->
    <header class="topbar">
      <div class="topbar__left">
        <div class="topbar__logo">
          <Cpu :size="24" class="topbar__logo-icon" />
          <span class="topbar__logo-text">One Person Company</span>
        </div>
      </div>
      <div class="topbar__center">
        <h1 class="topbar__title">{{ currentPageTitle }}</h1>
      </div>
      <div class="topbar__right">
        <router-link to="/tasks" class="topbar__icon-btn">
          <ListTodo :size="20" />
          <span v-if="pendingTaskCount > 0" class="topbar__badge">{{ pendingTaskCount > 99 ? '99+' : pendingTaskCount }}</span>
        </router-link>
        <button class="topbar__icon-btn" @click="toggleChatPanel">
          <MessageSquare :size="20" />
          <span v-if="unreadMessageCount > 0" class="topbar__badge">{{ unreadMessageCount > 99 ? '99+' : unreadMessageCount }}</span>
        </button>
        <router-link to="/settings" class="topbar__icon-btn">
          <Settings :size="20" />
        </router-link>
      </div>
    </header>

    <div class="main-layout__body">
      <!-- Sidebar -->
      <aside 
        class="sidebar"
        :class="{ 'sidebar--collapsed': isSidebarCollapsed }"
      >
        <button 
          class="sidebar__toggle"
          @click="isSidebarCollapsed = !isSidebarCollapsed"
        >
          <ChevronLeft v-if="!isSidebarCollapsed" :size="18" />
          <ChevronRight v-else :size="18" />
        </button>

        <nav class="sidebar__nav">
          <div class="sidebar__section">
            <div class="sidebar__section-title" v-if="!isSidebarCollapsed">部门</div>
            <ul class="sidebar__list">
              <li v-for="dept in departments" :key="dept.id">
                <router-link 
                  :to="`/departments/${dept.id}`"
                  class="sidebar__item"
                  :class="{ 'sidebar__item--active': $route.params.id === dept.id }"
                >
                  <component :is="getDeptIcon(dept)" :size="18" />
                  <span v-if="!isSidebarCollapsed" class="sidebar__item-text">{{ dept.name }}</span>
                  <CyberBadge 
                    v-if="!isSidebarCollapsed" 
                    :status="getDeptStatus(dept)" 
                    :pulse="getDeptStatus(dept) === 'success'"
                  />
                </router-link>
              </li>
            </ul>
          </div>

          <div class="sidebar__divider"></div>

          <div class="sidebar__section">
            <ul class="sidebar__list">
              <li>
                <router-link 
                  to="/"
                  class="sidebar__item"
                  :class="{ 'sidebar__item--active': $route.path === '/' }"
                >
                  <LayoutDashboard :size="18" />
                  <span v-if="!isSidebarCollapsed" class="sidebar__item-text">仪表盘</span>
                </router-link>
              </li>
              <li>
                <router-link 
                  to="/tasks"
                  class="sidebar__item"
                  :class="{ 'sidebar__item--active': $route.path === '/tasks' }"
                >
                  <ListTodo :size="18" />
                  <span v-if="!isSidebarCollapsed" class="sidebar__item-text">任务</span>
                </router-link>
              </li>
            </ul>
          </div>
        </nav>
      </aside>

      <!-- Main Content -->
      <main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>

      <!-- Chat Panel (Desktop) -->
      <aside 
        class="chat-aside"
        :class="{ 'chat-aside--visible': isChatPanelVisible }"
      >
        <div class="chat-aside__header">
          <MessageSquare :size="20" />
          <span>全局聊天</span>
          <button class="chat-aside__close" @click="isChatPanelVisible = false">
            <X :size="18" />
          </button>
        </div>
        <div class="chat-aside__body">
          <ChatPanel 
            :global-mode="true"
            height="100%"
            :show-header="true"
          />
        </div>
      </aside>

      <!-- Chat Panel Overlay (Tablet/Mobile) -->
      <div 
        v-if="isChatPanelVisible && !isDesktop"
        class="chat-overlay"
        @click="isChatPanelVisible = false"
      ></div>
    </div>

    <!-- Mobile Bottom Tab -->
    <nav class="mobile-tabs" v-if="isMobile">
      <router-link to="/" class="mobile-tabs__item" :class="{ 'mobile-tabs__item--active': $route.path === '/' }">
        <LayoutDashboard :size="20" />
        <span>仪表盘</span>
      </router-link>
      <button class="mobile-tabs__item" @click="showDepartmentSheet = true">
        <Building2 :size="20" />
        <span>部门</span>
      </button>
      <router-link to="/tasks" class="mobile-tabs__item" :class="{ 'mobile-tabs__item--active': $route.path === '/tasks' }">
        <ListTodo :size="20" />
        <span>任务</span>
      </router-link>
      <button class="mobile-tabs__item" @click="toggleChatPanel">
        <MessageSquare :size="20" />
        <span>聊天</span>
      </button>
      <router-link to="/settings" class="mobile-tabs__item" :class="{ 'mobile-tabs__item--active': $route.path === '/settings' }">
        <Settings :size="20" />
        <span>设置</span>
      </router-link>
    </nav>

    <!-- Toast Container -->
    <CyberToast />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { 
  Cpu, 
  Settings, 
  MessageSquare, 
  ListTodo, 
  LayoutDashboard,
  Building2,
  ChevronLeft,
  ChevronRight,
  X,
  Bot,
  Briefcase,
  Calculator,
  Code2
} from 'lucide-vue-next'
import { CyberBadge, CyberToast } from '@/components/cyber'
import ChatPanel from '@/components/ChatPanel.vue'
import { useDashboardStore } from '@/stores/dashboard'
import { useDepartmentStore } from '@/stores/departments'
import { useChatStore } from '@/stores/chat'

const route = useRoute()
const dashboardStore = useDashboardStore()
const departmentStore = useDepartmentStore()
const chatStore = useChatStore()

// Responsive state
const windowWidth = ref(window.innerWidth)
const isMobile = computed(() => windowWidth.value < 768)
const isTablet = computed(() => windowWidth.value >= 768 && windowWidth.value < 1280)
const isDesktop = computed(() => windowWidth.value >= 1280)

// Sidebar state
const isSidebarCollapsed = ref(false)

// Chat panel state
const isChatPanelVisible = ref(false)

// Department sheet (mobile)
const showDepartmentSheet = ref(false)

// Icon mapping for departments
const deptIcons = {
  ceo: Briefcase,
  finance: Calculator,
  rd: Code2
}

// Get departments from store with fallback
const departments = computed(() => {
  const depts = dashboardStore.departmentList
  if (depts.length === 0) {
    // Fallback while loading - use seed data UUIDs
    return [
      { 
        id: '00000000-0000-0000-0000-000000000010',
        name: 'CEO 办公室', 
        code: 'ceo', 
        stats: { status: 'normal' },
        agents: [{
          id: '00000000-0000-0000-0000-000000000100',
          name: 'CEO Assistant',
          codename: 'ATLAS',
          avatar_config: { color: '#00f0ff' }
        }]
      },
      { 
        id: '00000000-0000-0000-0000-000000000011',
        name: '财务部', 
        code: 'finance', 
        stats: { status: 'normal' },
        agents: [{
          id: '00000000-0000-0000-0000-000000000101',
          name: 'CFO Agent',
          codename: 'LEDGER',
          avatar_config: { color: '#ffd700' }
        }]
      },
      { 
        id: '00000000-0000-0000-0000-000000000012',
        name: '研发部', 
        code: 'rd', 
        stats: { status: 'normal' },
        agents: [{
          id: '00000000-0000-0000-0000-000000000102',
          name: 'CTO Agent',
          codename: 'NEXUS',
          avatar_config: { color: '#bc13fe' }
        }]
      }
    ]
  }
  return depts
})

// Get CEO department for global chat
const ceoDept = computed(() => {
  const depts = departments.value
  return depts.find(d => d.code === 'ceo' || d.name.includes('CEO')) || depts[0]
})

const ceoAgentId = computed(() => {
  return ceoDept.value?.agent?.id || ceoDept.value?.agents?.[0]?.id || null
})

const ceoAgentInfo = computed(() => {
  return ceoDept.value?.agent || ceoDept.value?.agents?.[0] || {
    name: 'CEO',
    codename: 'COMMANDER'
  }
})

// Task count for badge
const pendingTaskCount = computed(() => dashboardStore.summary.pending_tasks || 0)
const unreadMessageCount = computed(() => dashboardStore.summary.unread_messages || 0)

// Page title mapping
const pageTitles = {
  '/': '仪表盘',
  '/tasks': '任务管理',
  '/settings': '系统设置'
}

const currentPageTitle = computed(() => {
  if (route.path.startsWith('/departments/')) {
    const dept = departments.value.find(d => d.id === route.params.id)
    return dept ? dept.name : '部门详情'
  }
  return pageTitles[route.path] || '一人公司'
})

// Get icon for department
function getDeptIcon(dept) {
  return deptIcons[dept.code] || Building2
}

// Get status for department
function getDeptStatus(dept) {
  const statusMap = { normal: 'success', warning: 'warning', danger: 'danger' }
  return statusMap[dept.stats?.status] || 'info'
}

function toggleChatPanel() {
  isChatPanelVisible.value = !isChatPanelVisible.value
}

function handleResize() {
  windowWidth.value = window.innerWidth
  // Auto show/hide chat panel based on screen size
  if (isDesktop.value) {
    isChatPanelVisible.value = true
  }
}

// Initialize global chat when panel opens
watch(
  () => isChatPanelVisible.value,
  (visible) => {
    if (visible) {
      chatStore.setGlobalMode()
    }
  },
  { immediate: true }
)

// Auto collapse sidebar on tablet
watch(isTablet, (val) => {
  if (val) {
    isSidebarCollapsed.value = true
  }
}, { immediate: true })

// Auto show chat panel on desktop
watch(isDesktop, (val) => {
  if (val) {
    isChatPanelVisible.value = true
  } else {
    isChatPanelVisible.value = false
  }
}, { immediate: true })

onMounted(() => {
  window.addEventListener('resize', handleResize)
  handleResize()
  // Fetch dashboard data on mount
  dashboardStore.fetchOverview()
  departmentStore.fetchDepartments()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.main-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* ========== TopBar ========== */
.topbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--topbar-height);
  background: var(--bg-dark-secondary);
  border-bottom: 1px solid rgba(0, 240, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  z-index: 100;
}

.topbar__left {
  flex: 1;
}

.topbar__logo {
  display: flex;
  align-items: center;
  gap: 10px;
}

.topbar__logo-icon {
  color: var(--primary-neon-blue);
}

.topbar__logo-text {
  font-weight: 600;
  font-size: 16px;
  color: var(--text-primary);
  white-space: nowrap;
}

.topbar__center {
  flex: 2;
  text-align: center;
}

.topbar__title {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: var(--text-secondary);
}

.topbar__right {
  flex: 1;
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.topbar__icon-btn {
  position: relative;
  background: transparent;
  border: none;
  color: var(--text-muted);
  padding: 8px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: color var(--transition-fast), background var(--transition-fast);
  display: flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
}

.topbar__icon-btn:hover {
  color: var(--primary-neon-blue);
  background: rgba(0, 240, 255, 0.1);
}

.topbar__badge {
  position: absolute;
  top: 2px;
  right: 2px;
  min-width: 16px;
  height: 16px;
  background: var(--status-error);
  border-radius: 8px;
  font-size: 10px;
  font-weight: 600;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 4px;
}

/* ========== Main Body ========== */
.main-layout__body {
  display: flex;
  flex: 1;
  margin-top: var(--topbar-height);
}

/* ========== Sidebar ========== */
.sidebar {
  position: fixed;
  top: var(--topbar-height);
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  background: var(--bg-dark-secondary);
  border-right: 1px solid rgba(0, 240, 255, 0.1);
  display: flex;
  flex-direction: column;
  transition: width var(--transition-normal);
  z-index: 90;
  overflow-y: auto;
}

.sidebar--collapsed {
  width: 60px;
}

.sidebar__toggle {
  position: absolute;
  top: 12px;
  right: -12px;
  width: 24px;
  height: 24px;
  background: var(--bg-dark-secondary);
  border: 1px solid rgba(0, 240, 255, 0.2);
  border-radius: 50%;
  color: var(--text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  z-index: 10;
}

.sidebar__toggle:hover {
  color: var(--primary-neon-blue);
  border-color: var(--primary-neon-blue);
}

.sidebar__nav {
  padding: 16px 12px;
  flex: 1;
}

.sidebar__section {
  margin-bottom: 16px;
}

.sidebar__section-title {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--text-muted);
  padding: 8px 12px;
  letter-spacing: 0.5px;
}

.sidebar__list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.sidebar__item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  color: var(--text-secondary);
  text-decoration: none;
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
  margin-bottom: 4px;
}

.sidebar__item:hover {
  background: rgba(0, 240, 255, 0.05);
  color: var(--text-primary);
}

.sidebar__item--active {
  background: rgba(0, 240, 255, 0.1);
  color: var(--primary-neon-blue);
  border-left: 2px solid var(--primary-neon-blue);
}

.sidebar__item-text {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar__divider {
  height: 1px;
  background: rgba(255, 255, 255, 0.05);
  margin: 16px 0;
}

/* ========== Main Content ========== */
.main-content {
  flex: 1;
  margin-left: var(--sidebar-width);
  margin-right: var(--chat-panel-width);
  padding: 24px;
  min-height: calc(100vh - var(--topbar-height));
  transition: margin var(--transition-normal);
}

/* ========== Chat Aside (Layout-level chat panel) ========== */
.chat-aside {
  position: fixed;
  top: var(--topbar-height);
  right: 0;
  bottom: 0;
  width: var(--chat-panel-width);
  background: var(--bg-dark-secondary);
  border-left: 1px solid rgba(0, 240, 255, 0.1);
  display: flex;
  flex-direction: column;
  transform: translateX(100%);
  transition: transform var(--transition-normal);
  z-index: 90;
}

.chat-aside--visible {
  transform: translateX(0);
}

.chat-aside__header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  color: var(--primary-neon-blue);
  font-weight: 600;
}

.chat-aside__close {
  margin-left: auto;
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  display: none;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: color var(--transition-fast);
}

.chat-aside__close:hover {
  color: var(--primary-neon-blue);
}

.chat-aside__body {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-aside__placeholder {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--text-muted);
  padding: 20px;
}

.chat-aside__placeholder-icon {
  color: var(--primary-neon-purple);
  margin-bottom: 16px;
  opacity: 0.5;
}

.chat-aside__placeholder p {
  margin: 0;
}

.chat-aside__placeholder-sub {
  font-size: 12px;
  margin-top: 8px !important;
}

.chat-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 85;
}

/* ========== Mobile Tabs ========== */
.mobile-tabs {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 64px;
  background: var(--bg-dark-secondary);
  border-top: 1px solid rgba(0, 240, 255, 0.1);
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 100;
  padding-bottom: env(safe-area-inset-bottom, 0);
}

.mobile-tabs__item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  color: var(--text-muted);
  text-decoration: none;
  font-size: 11px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: color var(--transition-fast);
}

.mobile-tabs__item:hover,
.mobile-tabs__item--active {
  color: var(--primary-neon-blue);
}

/* ========== Responsive ========== */
/* Tablet */
@media (max-width: 1279px) {
  .main-content {
    margin-right: 0;
  }

  .chat-aside {
    box-shadow: -5px 0 30px rgba(0, 0, 0, 0.3);
  }

  .chat-aside__close {
    display: flex;
  }

  .sidebar--collapsed + .main-content {
    margin-left: 60px;
  }
}

/* Mobile */
@media (max-width: 767px) {
  .topbar__logo-text {
    display: none;
  }

  .topbar__center {
    flex: 3;
  }

  .sidebar {
    display: none;
  }

  .main-content {
    margin-left: 0;
    margin-right: 0;
    padding: 16px;
    padding-bottom: 80px;
  }

  .chat-aside {
    width: 100%;
    top: 0;
    border-left: none;
  }

  .chat-aside__close {
    display: flex;
  }
}

/* Fade transition */
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--transition-normal);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
