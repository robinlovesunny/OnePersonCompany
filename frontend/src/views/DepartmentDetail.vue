<template>
  <div class="department-page">
    <!-- Loading State -->
    <div v-if="departmentStore.loading && !department" class="department-page__loading">
      <Loader2 :size="32" class="animate-spin" />
      <p>加载中...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="departmentStore.error" class="department-page__error">
      <AlertCircle :size="32" />
      <p>{{ departmentStore.error }}</p>
      <CyberButton variant="primary" size="sm" @click="loadDepartment">
        重试
      </CyberButton>
    </div>

    <template v-else-if="department">
      <!-- Department Header -->
      <div class="department-page__header">
        <CyberAvatar 
          :name="agent?.name || department.name" 
          :codename="agent?.codename || 'AI'" 
          :color="agentColor"
          size="lg"
        />
        <div class="department-page__info">
          <h1 class="department-page__title" :style="{ color: agentColor }">
            {{ department.name }}
          </h1>
          <p class="department-page__codename">
            代号: {{ agent?.codename || '待配置' }}
          </p>
          <CyberBadge 
            :status="getStatusBadge(stats?.status)" 
            :label="getStatusLabel(stats?.status)" 
            pulse 
          />
        </div>
      </div>

      <!-- Stats Cards -->
      <div class="department-page__stats-grid">
        <CyberCard hoverable>
          <div class="stat-card">
            <ListTodo :size="24" class="stat-card__icon" />
            <div class="stat-card__content">
              <span class="stat-card__value">{{ stats?.total_tasks || 0 }}</span>
              <span class="stat-card__label">总任务</span>
            </div>
          </div>
        </CyberCard>

        <CyberCard hoverable variant="warning">
          <div class="stat-card">
            <Clock :size="24" class="stat-card__icon stat-card__icon--warning" />
            <div class="stat-card__content">
              <span class="stat-card__value stat-card__value--warning">{{ stats?.pending_tasks || 0 }}</span>
              <span class="stat-card__label">待处理</span>
            </div>
          </div>
        </CyberCard>

        <CyberCard hoverable>
          <div class="stat-card">
            <TrendingUp :size="24" class="stat-card__icon stat-card__icon--info" />
            <div class="stat-card__content">
              <span class="stat-card__value stat-card__value--info">{{ stats?.in_progress_tasks || 0 }}</span>
              <span class="stat-card__label">进行中</span>
            </div>
          </div>
        </CyberCard>

        <CyberCard hoverable variant="success">
          <div class="stat-card">
            <CheckCircle :size="24" class="stat-card__icon stat-card__icon--success" />
            <div class="stat-card__content">
              <span class="stat-card__value stat-card__value--success">{{ stats?.completed_tasks || 0 }}</span>
              <span class="stat-card__label">已完成</span>
            </div>
          </div>
        </CyberCard>
      </div>

      <!-- Chat Section -->
      <CyberCard class="department-page__chat-section">
        <template #header>
          <div class="section-header">
            <MessageSquare :size="20" />
            <span>与 {{ agent?.name || 'AI 代理' }} 对话</span>
          </div>
        </template>
        <ChatPanel 
          :department-id="departmentId"
          :agent-id="agent?.id"
          :agent-info="agent"
          height="400px"
          :show-header="false"
        />
      </CyberCard>

      <!-- Tasks Section -->
      <CyberCard class="department-page__tasks-section">
        <template #header>
          <div class="section-header">
            <ListTodo :size="20" />
            <span>部门任务</span>
            <CyberButton variant="primary" size="sm" @click="showCreateTaskModal = true">
              <Plus :size="16" />
              新建任务
            </CyberButton>
          </div>
        </template>
        
        <!-- Tasks Loading -->
        <div v-if="taskStore.loading" class="tasks-loading">
          <Loader2 :size="24" class="animate-spin" />
          <span>加载任务...</span>
        </div>

        <!-- Tasks Empty -->
        <div v-else-if="tasks.length === 0" class="tasks-empty">
          <FileText :size="32" />
          <p>暂无任务</p>
        </div>

        <!-- Tasks List -->
        <div v-else class="tasks-list">
          <div 
            v-for="task in tasks" 
            :key="task.id" 
            class="task-item"
            @click="openTaskDetail(task)"
          >
            <div class="task-item__main">
              <span class="task-item__title">{{ task.title }}</span>
              <div class="task-item__badges">
                <CyberBadge :status="getTaskStatusBadge(task.status)" :label="getTaskStatusLabel(task.status)" />
                <span :class="['task-item__priority', `task-item__priority--${task.priority}`]">
                  {{ task.priority.toUpperCase() }}
                </span>
              </div>
            </div>
            <div class="task-item__meta">
              <span v-if="task.due_date">
                <Calendar :size="14" />
                {{ formatDate(task.due_date) }}
              </span>
            </div>
          </div>
        </div>
      </CyberCard>
    </template>

    <!-- Create Task Modal -->
    <CyberModal 
      :visible="showCreateTaskModal" 
      title="新建任务"
      @close="showCreateTaskModal = false"
    >
      <div class="form-group">
        <label class="form-label">任务标题 *</label>
        <CyberInput v-model="newTask.title" placeholder="输入任务标题" />
      </div>
      <div class="form-group">
        <label class="form-label">任务描述</label>
        <CyberInput v-model="newTask.description" type="textarea" placeholder="输入任务描述" />
      </div>
      <div class="form-group">
        <label class="form-label">优先级</label>
        <select v-model="newTask.priority" class="form-select">
          <option value="p0">P0 - 紧急</option>
          <option value="p1">P1 - 高</option>
          <option value="p2">P2 - 中</option>
          <option value="p3">P3 - 低</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">截止日期</label>
        <input v-model="newTask.due_date" type="date" class="form-date" />
      </div>
      <template #footer>
        <CyberButton variant="ghost" @click="showCreateTaskModal = false">取消</CyberButton>
        <CyberButton variant="primary" :loading="creating" @click="createTask">创建任务</CyberButton>
      </template>
    </CyberModal>

    <!-- Task Detail Modal -->
    <CyberModal 
      :visible="showTaskDetailModal" 
      :title="selectedTask?.title || '任务详情'"
      width="700px"
      @close="closeTaskDetail"
    >
      <template v-if="selectedTask">
        <div class="task-detail">
          <!-- Task Info -->
          <div class="task-detail__section">
            <h4 class="task-detail__section-title">基本信息</h4>
            <div class="task-detail__info-grid">
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">状态</span>
                <CyberBadge :status="getTaskStatusBadge(selectedTask.status)" :label="getTaskStatusLabel(selectedTask.status)" />
              </div>
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">优先级</span>
                <span :class="['task-detail__priority', `task-detail__priority--${selectedTask.priority}`]">
                  {{ selectedTask.priority.toUpperCase() }}
                </span>
              </div>
              <div class="task-detail__info-item" v-if="selectedTask.due_date">
                <span class="task-detail__info-label">截止日期</span>
                <span>{{ formatDate(selectedTask.due_date) }}</span>
              </div>
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">创建时间</span>
                <span>{{ formatDateTime(selectedTask.created_at) }}</span>
              </div>
            </div>
            <div v-if="selectedTask.description" class="task-detail__description">
              <span class="task-detail__info-label">描述</span>
              <p>{{ selectedTask.description }}</p>
            </div>
          </div>

          <!-- Subtasks -->
          <div class="task-detail__section">
            <h4 class="task-detail__section-title">子任务</h4>
            <div class="subtasks-list">
              <div 
                v-for="subtask in selectedTask.subtasks" 
                :key="subtask.id" 
                class="subtask-item"
              >
                <label class="subtask-checkbox">
                  <input 
                    type="checkbox" 
                    :checked="subtask.status" 
                    @change="toggleSubtask(subtask)"
                  />
                  <span :class="{ 'subtask-done': subtask.status }">{{ subtask.title }}</span>
                </label>
              </div>
              <div v-if="!selectedTask.subtasks?.length" class="subtasks-empty">
                暂无子任务
              </div>
            </div>
            <div class="subtask-add">
              <CyberInput v-model="newSubtaskTitle" placeholder="添加子任务..." />
              <CyberButton variant="primary" size="sm" :disabled="!newSubtaskTitle.trim()" @click="addSubtask">
                添加
              </CyberButton>
            </div>
          </div>

          <!-- Comments -->
          <div class="task-detail__section">
            <h4 class="task-detail__section-title">评论</h4>
            <div class="comments-list">
              <div 
                v-for="comment in selectedTask.comments" 
                :key="comment.id" 
                class="comment-item"
              >
                <div class="comment-item__header">
                  <CyberBadge 
                    :status="comment.author_type === 'agent' ? 'info' : 'success'" 
                    :label="comment.author_type === 'agent' ? 'AI' : '用户'" 
                  />
                  <span class="comment-item__time">{{ formatDateTime(comment.created_at) }}</span>
                </div>
                <p class="comment-item__content">{{ comment.content }}</p>
              </div>
              <div v-if="!selectedTask.comments?.length" class="comments-empty">
                暂无评论
              </div>
            </div>
            <div class="comment-add">
              <CyberInput v-model="newCommentContent" type="textarea" placeholder="添加评论..." />
              <CyberButton variant="primary" size="sm" :disabled="!newCommentContent.trim()" @click="addComment">
                发送
              </CyberButton>
            </div>
          </div>
        </div>
      </template>
    </CyberModal>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { 
  Loader2, AlertCircle, ListTodo, Clock, TrendingUp, CheckCircle, 
  MessageSquare, Plus, Calendar, FileText 
} from 'lucide-vue-next'
import { CyberCard, CyberBadge, CyberAvatar, CyberButton, CyberInput, CyberModal } from '@/components/cyber'
import ChatPanel from '@/components/ChatPanel.vue'
import { useDepartmentStore } from '@/stores/departments'
import { useTaskStore } from '@/stores/tasks'
import { useToast } from '@/composables/useToast'

const route = useRoute()
const departmentStore = useDepartmentStore()
const taskStore = useTaskStore()
const toast = useToast()

// Computed
const departmentId = computed(() => route.params.id)
const department = computed(() => departmentStore.currentDepartment)
const stats = computed(() => departmentStore.stats)
const agent = computed(() => department.value?.agents?.[0] || null)
const tasks = computed(() => taskStore.tasks)

const agentColor = computed(() => {
  if (agent.value?.avatar_config?.color) {
    return agent.value.avatar_config.color
  }
  const colors = { ceo: '#00f0ff', finance: '#ffd700', rd: '#bc13fe' }
  return colors[department.value?.code] || '#00f0ff'
})

// State
const showCreateTaskModal = ref(false)
const showTaskDetailModal = ref(false)
const selectedTask = ref(null)
const creating = ref(false)
const newSubtaskTitle = ref('')
const newCommentContent = ref('')
const newTask = ref({
  title: '',
  description: '',
  priority: 'p2',
  due_date: ''
})

// Methods
function getStatusBadge(status) {
  return { normal: 'success', warning: 'warning', danger: 'danger' }[status] || 'info'
}

function getStatusLabel(status) {
  return { normal: '运行中', warning: '处理中', danger: '异常' }[status] || '待命'
}

function getTaskStatusBadge(status) {
  return {
    pending: 'info',
    in_progress: 'warning',
    review: 'info',
    completed: 'success',
    cancelled: 'danger'
  }[status] || 'info'
}

function getTaskStatusLabel(status) {
  return {
    pending: '待处理',
    in_progress: '进行中',
    review: '待审核',
    completed: '已完成',
    cancelled: '已取消'
  }[status] || status
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function formatDateTime(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

async function loadDepartment() {
  await departmentStore.fetchDepartmentDetail(departmentId.value)
  await departmentStore.fetchDepartmentStats(departmentId.value)
  // Load tasks for this department
  if (agent.value) {
    taskStore.setFilters({ assignee_id: agent.value.id, assignee_type: 'agent' })
  }
  await taskStore.fetchTasks()
}

async function createTask() {
  if (!newTask.value.title.trim()) {
    toast.warning('请输入任务标题')
    return
  }
  
  creating.value = true
  try {
    const data = {
      title: newTask.value.title,
      description: newTask.value.description || null,
      priority: newTask.value.priority,
      due_date: newTask.value.due_date || null,
      assignee_type: 'agent',
      assignee_id: agent.value?.id
    }
    
    const result = await taskStore.createTask(data)
    if (result) {
      toast.success('任务创建成功')
      showCreateTaskModal.value = false
      newTask.value = { title: '', description: '', priority: 'p2', due_date: '' }
    } else {
      toast.error(taskStore.error || '创建任务失败')
    }
  } finally {
    creating.value = false
  }
}

async function openTaskDetail(task) {
  const detail = await taskStore.fetchTask(task.id)
  if (detail) {
    selectedTask.value = detail
    showTaskDetailModal.value = true
  }
}

function closeTaskDetail() {
  showTaskDetailModal.value = false
  selectedTask.value = null
  newSubtaskTitle.value = ''
  newCommentContent.value = ''
}

async function toggleSubtask(subtask) {
  await taskStore.toggleSubtask(selectedTask.value.id, subtask.id, !subtask.status)
}

async function addSubtask() {
  if (!newSubtaskTitle.value.trim()) return
  await taskStore.createSubtask(selectedTask.value.id, { title: newSubtaskTitle.value })
  newSubtaskTitle.value = ''
}

async function addComment() {
  if (!newCommentContent.value.trim()) return
  await taskStore.addComment(selectedTask.value.id, { 
    content: newCommentContent.value, 
    author_type: 'user' 
  })
  newCommentContent.value = ''
}

// Watch route changes
watch(departmentId, () => {
  if (departmentId.value) {
    loadDepartment()
  }
}, { immediate: true })

onMounted(() => {
  if (departmentId.value) {
    loadDepartment()
  }
})
</script>

<style scoped>
.department-page {
  max-width: 1000px;
  margin: 0 auto;
}

/* Loading & Error States */
.department-page__loading,
.department-page__error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 16px;
  color: var(--text-muted);
}

.department-page__error {
  color: var(--status-error);
}

/* Header */
.department-page__header {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 24px;
  padding: 24px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.department-page__info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.department-page__title {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  text-shadow: 0 0 20px currentColor;
}

.department-page__codename {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--text-muted);
}

/* Stats Grid */
.department-page__stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

@media (max-width: 900px) {
  .department-page__stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-card__icon {
  color: var(--primary-neon-blue);
}

.stat-card__icon--warning { color: var(--status-warning); }
.stat-card__icon--info { color: var(--primary-neon-purple); }
.stat-card__icon--success { color: var(--status-success); }

.stat-card__content {
  display: flex;
  flex-direction: column;
}

.stat-card__value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.stat-card__value--warning { color: var(--status-warning); }
.stat-card__value--info { color: var(--primary-neon-purple); }
.stat-card__value--success { color: var(--status-success); }

.stat-card__label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* Sections */
.department-page__chat-section,
.department-page__tasks-section {
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-header .cyber-button {
  margin-left: auto;
}

/* Tasks */
.tasks-loading,
.tasks-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: var(--text-muted);
  gap: 12px;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background var(--transition-fast);
}

.task-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.task-item__main {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.task-item__title {
  font-size: 14px;
  color: var(--text-primary);
}

.task-item__badges {
  display: flex;
  align-items: center;
  gap: 8px;
}

.task-item__priority {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 6px;
  border-radius: 4px;
}

.task-item__priority--p0 { background: rgba(255, 0, 60, 0.2); color: var(--status-error); }
.task-item__priority--p1 { background: rgba(255, 165, 0, 0.2); color: #ffa500; }
.task-item__priority--p2 { background: rgba(0, 240, 255, 0.2); color: var(--primary-neon-blue); }
.task-item__priority--p3 { background: rgba(255, 255, 255, 0.1); color: var(--text-muted); }

.task-item__meta {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--text-muted);
}

/* Form Elements */
.form-group {
  margin-bottom: 16px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.form-select,
.form-date {
  width: 100%;
  padding: 10px 12px;
  background: var(--bg-dark-secondary);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
}

.form-select:focus,
.form-date:focus {
  outline: none;
  border-color: var(--primary-neon-blue);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
}

/* Task Detail Modal */
.task-detail__section {
  margin-bottom: 24px;
}

.task-detail__section:last-child {
  margin-bottom: 0;
}

.task-detail__section-title {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
}

.task-detail__info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.task-detail__info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.task-detail__info-label {
  font-size: 12px;
  color: var(--text-muted);
}

.task-detail__priority {
  display: inline-flex;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
  width: fit-content;
}

.task-detail__priority--p0 { background: rgba(255, 0, 60, 0.2); color: var(--status-error); }
.task-detail__priority--p1 { background: rgba(255, 165, 0, 0.2); color: #ffa500; }
.task-detail__priority--p2 { background: rgba(0, 240, 255, 0.2); color: var(--primary-neon-blue); }
.task-detail__priority--p3 { background: rgba(255, 255, 255, 0.1); color: var(--text-muted); }

.task-detail__description {
  margin-top: 12px;
}

.task-detail__description p {
  margin: 4px 0 0 0;
  color: var(--text-primary);
  font-size: 14px;
}

/* Subtasks */
.subtasks-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.subtask-item {
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: var(--radius-sm);
}

.subtask-checkbox {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  font-size: 14px;
  color: var(--text-primary);
}

.subtask-checkbox input {
  accent-color: var(--primary-neon-blue);
}

.subtask-done {
  text-decoration: line-through;
  color: var(--text-muted);
}

.subtasks-empty,
.comments-empty {
  padding: 20px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

.subtask-add,
.comment-add {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.subtask-add .cyber-input,
.comment-add .cyber-input {
  flex: 1;
}

/* Comments */
.comments-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 12px;
  max-height: 200px;
  overflow-y: auto;
}

.comment-item {
  padding: 12px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: var(--radius-sm);
}

.comment-item__header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.comment-item__time {
  font-size: 12px;
  color: var(--text-muted);
}

.comment-item__content {
  margin: 0;
  font-size: 14px;
  color: var(--text-primary);
}

/* Responsive */
@media (max-width: 767px) {
  .department-page__header {
    flex-direction: column;
    text-align: center;
  }

  .department-page__stats-grid {
    grid-template-columns: 1fr 1fr;
  }

  .task-detail__info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
