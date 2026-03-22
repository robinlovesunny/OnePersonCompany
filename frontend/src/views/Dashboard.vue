<template>
  <div class="dashboard-page">
    <!-- Welcome Section -->
    <div class="dashboard-page__welcome">
      <div class="dashboard-page__welcome-text">
        <h1 class="dashboard-page__title text-glow-blue">欢迎回来，老板</h1>
        <p class="dashboard-page__date">{{ currentDateTime }}</p>
      </div>
      <div class="dashboard-page__summary">
        <div class="summary-stat">
          <span class="summary-stat__number">{{ summary.total_tasks }}</span>
          <span class="summary-stat__label">总任务</span>
        </div>
        <div class="summary-stat">
          <span class="summary-stat__number summary-stat__number--warning">{{ summary.pending_tasks }}</span>
          <span class="summary-stat__label">待办</span>
        </div>
        <div class="summary-stat">
          <span class="summary-stat__number summary-stat__number--info">{{ summary.today_tasks }}</span>
          <span class="summary-stat__label">今日任务</span>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="dashboardStore.loading && !dashboardStore.overview" class="dashboard-page__loading">
      <Loader2 :size="32" class="animate-spin" />
      <p>加载中...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="dashboardStore.error" class="dashboard-page__error">
      <AlertCircle :size="32" />
      <p>{{ dashboardStore.error }}</p>
      <CyberButton variant="primary" size="sm" @click="dashboardStore.fetchOverview()">
        重试
      </CyberButton>
    </div>

    <!-- Department Cards Grid -->
    <div v-else class="dashboard-page__grid">
      <CyberCard 
        v-for="dept in departmentList" 
        :key="dept.id"
        :variant="getDeptVariant(dept.stats.status)"
        hoverable
        glowing
        class="department-card"
        @click="goToDepartment(dept.id)"
      >
        <template #header>
          <div class="department-card__header">
            <span class="department-card__name">{{ dept.name }}</span>
            <CyberBadge 
              :status="getStatusBadge(dept.stats.status)" 
              :pulse="dept.stats.status === 'normal'"
            />
          </div>
        </template>

        <div class="department-card__content">
          <!-- Agent Info -->
          <div class="department-card__agent">
            <CyberAvatar 
              :name="dept.agent?.name || dept.name"
              :codename="dept.agent?.codename || 'AI'"
              :color="getAgentColor(dept)"
              size="md"
            />
            <div class="department-card__agent-info">
              <span class="department-card__agent-name">{{ dept.agent?.name || 'AI 代理' }}</span>
              <span class="department-card__agent-codename">{{ dept.agent?.codename || '待配置' }}</span>
            </div>
          </div>

          <!-- Stats -->
          <div class="department-card__stats">
            <div class="department-card__stat">
              <span class="department-card__stat-value">{{ dept.stats.total_tasks }}</span>
              <span class="department-card__stat-label">总任务</span>
            </div>
            <div class="department-card__stat">
              <span class="department-card__stat-value department-card__stat-value--warning">
                {{ dept.stats.pending_tasks }}
              </span>
              <span class="department-card__stat-label">待办</span>
            </div>
            <div class="department-card__stat">
              <span class="department-card__stat-value department-card__stat-value--success">
                {{ dept.stats.completed_tasks }}
              </span>
              <span class="department-card__stat-label">已完成</span>
            </div>
          </div>
        </div>

        <template #footer>
          <div class="department-card__footer">
            <Clock :size="14" />
            <span>{{ dept.stats.recent_activity || '暂无最近活动' }}</span>
          </div>
        </template>
      </CyberCard>
    </div>

    <!-- Empty State -->
    <div v-if="!dashboardStore.loading && departmentList.length === 0 && !dashboardStore.error" class="dashboard-page__empty">
      <CyberCard>
        <div class="empty-content">
          <Building2 :size="48" class="empty-content__icon" />
          <h2 class="empty-content__title">尚未设置部门</h2>
          <p class="empty-content__text">请联系管理员配置公司部门和 AI 代理</p>
        </div>
      </CyberCard>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { Loader2, AlertCircle, Clock, Building2 } from 'lucide-vue-next'
import { CyberCard, CyberBadge, CyberAvatar, CyberButton } from '@/components/cyber'
import { useDashboardStore } from '@/stores/dashboard'

const router = useRouter()
const dashboardStore = useDashboardStore()

// Computed
const departmentList = computed(() => dashboardStore.departmentList)
const summary = computed(() => dashboardStore.summary)

const currentDateTime = computed(() => {
  const now = new Date()
  const options = { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric',
    weekday: 'long'
  }
  return now.toLocaleDateString('zh-CN', options)
})

// Methods
function getDeptVariant(status) {
  const map = {
    normal: 'default',
    warning: 'warning',
    danger: 'danger'
  }
  return map[status] || 'default'
}

function getStatusBadge(status) {
  const map = {
    normal: 'success',
    warning: 'warning',
    danger: 'danger'
  }
  return map[status] || 'info'
}

function getAgentColor(dept) {
  // Use agent's avatar config color if available
  if (dept.agent?.avatar_config?.color) {
    return dept.agent.avatar_config.color
  }
  // Fallback colors based on department code
  const colors = {
    ceo: '#00f0ff',
    finance: '#ffd700',
    rd: '#bc13fe',
    hr: '#0aff0a',
    marketing: '#ff6b6b'
  }
  return colors[dept.code] || '#00f0ff'
}

function goToDepartment(id) {
  router.push(`/departments/${id}`)
}

// Lifecycle
onMounted(() => {
  dashboardStore.startPolling(30000)
})

onUnmounted(() => {
  dashboardStore.stopPolling()
})
</script>

<style scoped>
.dashboard-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* Welcome Section */
.dashboard-page__welcome {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 24px;
  margin-bottom: 32px;
  padding: 24px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid rgba(0, 240, 255, 0.1);
}

.dashboard-page__welcome-text {
  flex: 1;
  min-width: 200px;
}

.dashboard-page__title {
  margin: 0 0 8px 0;
  font-size: 32px;
  font-weight: 700;
  color: var(--primary-neon-blue);
}

.dashboard-page__date {
  margin: 0;
  font-size: 14px;
  color: var(--text-muted);
}

.dashboard-page__summary {
  display: flex;
  gap: 32px;
}

.summary-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.summary-stat__number {
  font-size: 36px;
  font-weight: 700;
  color: var(--primary-neon-blue);
  line-height: 1;
  text-shadow: 0 0 20px currentColor;
}

.summary-stat__number--warning {
  color: var(--status-warning);
}

.summary-stat__number--info {
  color: var(--primary-neon-purple);
}

.summary-stat__label {
  margin-top: 4px;
  font-size: 12px;
  color: var(--text-muted);
}

/* Loading State */
.dashboard-page__loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: var(--text-muted);
  gap: 16px;
}

/* Error State */
.dashboard-page__error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: var(--status-error);
  gap: 16px;
  text-align: center;
}

/* Department Cards Grid */
.dashboard-page__grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

@media (max-width: 900px) {
  .dashboard-page__grid {
    grid-template-columns: 1fr;
  }
}

/* Department Card */
.department-card {
  cursor: pointer;
}

.department-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.department-card__name {
  font-size: 16px;
  font-weight: 600;
}

.department-card__content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.department-card__agent {
  display: flex;
  align-items: center;
  gap: 16px;
}

.department-card__agent-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.department-card__agent-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.department-card__agent-codename {
  font-size: 13px;
  font-family: var(--font-mono);
  color: var(--text-muted);
}

.department-card__stats {
  display: flex;
  justify-content: space-around;
  padding: 12px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: var(--radius-sm);
}

.department-card__stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.department-card__stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.department-card__stat-value--warning {
  color: var(--status-warning);
}

.department-card__stat-value--success {
  color: var(--status-success);
}

.department-card__stat-label {
  font-size: 12px;
  color: var(--text-muted);
}

.department-card__footer {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-muted);
}

/* Empty State */
.dashboard-page__empty {
  margin-top: 24px;
}

.empty-content {
  text-align: center;
  padding: 60px 20px;
}

.empty-content__icon {
  color: var(--primary-neon-purple);
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-content__title {
  margin: 0 0 8px 0;
  font-size: 20px;
  color: var(--text-primary);
}

.empty-content__text {
  margin: 0;
  color: var(--text-muted);
  font-size: 14px;
}

/* Mobile Responsive */
@media (max-width: 767px) {
  .dashboard-page__welcome {
    flex-direction: column;
    align-items: stretch;
  }

  .dashboard-page__summary {
    justify-content: space-around;
  }

  .dashboard-page__title {
    font-size: 24px;
  }

  .summary-stat__number {
    font-size: 28px;
  }
}
</style>
