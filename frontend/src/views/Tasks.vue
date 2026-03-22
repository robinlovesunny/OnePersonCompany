<template>
  <div class="tasks-page">
    <!-- Header -->
    <div class="tasks-page__header">
      <div class="tasks-page__header-left">
        <h1 class="tasks-page__title text-glow-green">任务管理</h1>
        <p class="tasks-page__subtitle">管理和跟踪所有 AI 代理任务</p>
      </div>
      <CyberButton variant="primary" @click="showCreateModal = true">
        <Plus :size="18" />
        新建任务
      </CyberButton>
    </div>

    <!-- Filters -->
    <div class="tasks-page__filters">
      <div class="filter-group">
        <label class="filter-label">状态</label>
        <select v-model="currentFilters.status" class="filter-select" @change="applyFilters">
          <option value="">全部</option>
          <option value="pending">待处理</option>
          <option value="in_progress">进行中</option>
          <option value="review">待审核</option>
          <option value="completed">已完成</option>
          <option value="cancelled">已取消</option>
        </select>
      </div>
      <div class="filter-group">
        <label class="filter-label">优先级</label>
        <select v-model="currentFilters.priority" class="filter-select" @change="applyFilters">
          <option value="">全部</option>
          <option value="p0">P0 - 紧急</option>
          <option value="p1">P1 - 高</option>
          <option value="p2">P2 - 中</option>
          <option value="p3">P3 - 低</option>
        </select>
      </div>
      <div class="filter-group">
        <label class="filter-label">分配部门</label>
        <select v-model="currentFilters.assignee_id" class="filter-select" @change="applyFilters">
          <option value="">全部</option>
          <option v-for="dept in departments" :key="dept.id" :value="dept.agents?.[0]?.id">
            {{ dept.name }}
          </option>
        </select>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="taskStore.loading && tasks.length === 0" class="tasks-page__loading">
      <Loader2 :size="32" class="animate-spin" />
      <p>加载任务中...</p>
    </div>

    <!-- Empty State -->
    <div v-else-if="tasks.length === 0" class="tasks-page__empty">
      <CyberCard>
        <div class="empty-content">
          <ListTodo :size="48" class="empty-content__icon" />
          <h2 class="empty-content__title">暂无任务</h2>
          <p class="empty-content__text">点击"新建任务"创建第一个任务</p>
        </div>
      </CyberCard>
    </div>

    <!-- Tasks List -->
    <div v-else class="tasks-page__list">
      <CyberCard 
        v-for="task in tasks" 
        :key="task.id"
        :variant="getCardVariant(task.status)"
        hoverable
        class="task-card"
        @click="openTaskDetail(task)"
      >
        <div class="task-card__content">
          <div class="task-card__main">
            <h3 class="task-card__title">{{ task.title }}</h3>
            <p v-if="task.description" class="task-card__description">
              {{ truncateText(task.description, 100) }}
            </p>
          </div>
          
          <div class="task-card__meta">
            <div class="task-card__badges">
              <CyberBadge 
                :status="getStatusBadge(task.status)" 
                :label="getStatusLabel(task.status)" 
              />
              <span :class="['task-card__priority', `task-card__priority--${task.priority}`]">
                {{ task.priority.toUpperCase() }}
              </span>
            </div>
            
            <div class="task-card__info">
              <span v-if="task.assignee_id" class="task-card__assignee">
                <User :size="14" />
                {{ getAssigneeName(task.assignee_id) }}
              </span>
              <span v-if="task.due_date" class="task-card__due">
                <Calendar :size="14" />
                {{ formatDate(task.due_date) }}
              </span>
              <span class="task-card__created">
                <Clock :size="14" />
                {{ formatDate(task.created_at) }}
              </span>
            </div>
          </div>
        </div>
      </CyberCard>
    </div>

    <!-- Pagination -->
    <div v-if="tasks.length > 0" class="tasks-page__pagination">
      <CyberButton 
        variant="ghost" 
        size="sm"
        :disabled="taskStore.pagination.page <= 1"
        @click="changePage(taskStore.pagination.page - 1)"
      >
        <ChevronLeft :size="16" />
        上一页
      </CyberButton>
      
      <span class="pagination-info">
        第 {{ taskStore.pagination.page }} / {{ totalPages }} 页
        （共 {{ taskStore.pagination.total }} 条）
      </span>
      
      <CyberButton 
        variant="ghost" 
        size="sm"
        :disabled="taskStore.pagination.page >= totalPages"
        @click="changePage(taskStore.pagination.page + 1)"
      >
        下一页
        <ChevronRight :size="16" />
      </CyberButton>
    </div>

    <!-- Create Task Modal -->
    <CyberModal 
      :visible="showCreateModal" 
      title="新建任务"
      @close="showCreateModal = false"
    >
      <div class="form-group">
        <label class="form-label">任务标题 *</label>
        <CyberInput v-model="newTask.title" placeholder="输入任务标题" />
      </div>
      <div class="form-group">
        <label class="form-label">任务描述</label>
        <CyberInput v-model="newTask.description" type="textarea" placeholder="输入任务描述" />
      </div>
      <div class="form-row">
        <div class="form-group form-group--half">
          <label class="form-label">优先级</label>
          <select v-model="newTask.priority" class="form-select">
            <option value="p0">P0 - 紧急</option>
            <option value="p1">P1 - 高</option>
            <option value="p2">P2 - 中</option>
            <option value="p3">P3 - 低</option>
          </select>
        </div>
        <div class="form-group form-group--half">
          <label class="form-label">分配部门</label>
          <select v-model="newTask.assignee_id" class="form-select">
            <option value="">不分配</option>
            <option v-for="dept in departments" :key="dept.id" :value="dept.agents?.[0]?.id">
              {{ dept.name }}
            </option>
          </select>
        </div>
      </div>
      <div class="form-group">
        <label class="form-label">截止日期</label>
        <input v-model="newTask.due_date" type="date" class="form-date" />
      </div>
      <template #footer>
        <CyberButton variant="ghost" @click="showCreateModal = false">取消</CyberButton>
        <CyberButton variant="primary" :loading="creating" @click="createTask">创建任务</CyberButton>
      </template>
    </CyberModal>

    <!-- Task Detail Modal -->
    <CyberModal 
      :visible="showDetailModal" 
      :title="selectedTask?.title || '任务详情'"
      width="700px"
      @close="closeTaskDetail"
    >
      <template v-if="selectedTask">
        <div class="task-detail">
          <!-- Status Actions -->
          <div class="task-detail__actions">
            <CyberButton 
              v-if="selectedTask.status === 'pending'" 
              variant="primary" 
              size="sm"
              @click="updateTaskStatus('in_progress')"
            >
              开始处理
            </CyberButton>
            <CyberButton 
              v-if="selectedTask.status === 'in_progress'" 
              variant="secondary" 
              size="sm"
              @click="updateTaskStatus('review')"
            >
              提交审核
            </CyberButton>
            <CyberButton 
              v-if="['review', 'in_progress'].includes(selectedTask.status)" 
              variant="primary" 
              size="sm"
              @click="completeTask"
            >
              完成任务
            </CyberButton>
            <CyberButton 
              v-if="!['completed', 'cancelled'].includes(selectedTask.status)" 
              variant="danger" 
              size="sm"
              @click="updateTaskStatus('cancelled')"
            >
              取消任务
            </CyberButton>
          </div>

          <!-- Task Info -->
          <div class="task-detail__section">
            <h4 class="task-detail__section-title">基本信息</h4>
            <div class="task-detail__info-grid">
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">状态</span>
                <CyberBadge :status="getStatusBadge(selectedTask.status)" :label="getStatusLabel(selectedTask.status)" />
              </div>
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">优先级</span>
                <span :class="['task-detail__priority', `task-detail__priority--${selectedTask.priority}`]">
                  {{ selectedTask.priority.toUpperCase() }}
                </span>
              </div>
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">分配给</span>
                <span>{{ getAssigneeName(selectedTask.assignee_id) || '未分配' }}</span>
              </div>
              <div class="task-detail__info-item" v-if="selectedTask.due_date">
                <span class="task-detail__info-label">截止日期</span>
                <span>{{ formatDate(selectedTask.due_date) }}</span>
              </div>
              <div class="task-detail__info-item">
                <span class="task-detail__info-label">创建时间</span>
                <span>{{ formatDateTime(selectedTask.created_at) }}</span>
              </div>
              <div class="task-detail__info-item" v-if="selectedTask.completed_at">
                <span class="task-detail__info-label">完成时间</span>
                <span>{{ formatDateTime(selectedTask.completed_at) }}</span>
              </div>
            </div>
            <div v-if="selectedTask.description" class="task-detail__description">
              <span class="task-detail__info-label">描述</span>
              <p>{{ selectedTask.description }}</p>
            </div>
          </div>

          <!-- Subtasks -->
          <div class="task-detail__section">
            <h4 class="task-detail__section-title">
              子任务 
              <span class="task-detail__count">
                {{ completedSubtasks }}/{{ selectedTask.subtasks?.length || 0 }}
              </span>
            </h4>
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
            <h4 class="task-detail__section-title">评论 ({{ selectedTask.comments?.length || 0 }})</h4>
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
import { ref, computed, onMounted, reactive } from 'vue'
import { 
  Plus, Loader2, ListTodo, User, Calendar, Clock, 
  ChevronLeft, ChevronRight 
} from 'lucide-vue-next'
import { CyberCard, CyberBadge, CyberButton, CyberInput, CyberModal } from '@/components/cyber'
import { useTaskStore } from '@/stores/tasks'
import { useDepartmentStore } from '@/stores/departments'
import { useToast } from '@/composables/useToast'

const taskStore = useTaskStore()
const departmentStore = useDepartmentStore()
const toast = useToast()

// Computed
const tasks = computed(() => taskStore.tasks)
const departments = computed(() => departmentStore.departments)
const totalPages = computed(() => taskStore.totalPages)
const completedSubtasks = computed(() => {
  return selectedTask.value?.subtasks?.filter(s => s.status).length || 0
})

// State
const showCreateModal = ref(false)
const showDetailModal = ref(false)
const selectedTask = ref(null)
const creating = ref(false)
const newSubtaskTitle = ref('')
const newCommentContent = ref('')

const currentFilters = reactive({
  status: '',
  priority: '',
  assignee_id: ''
})

const newTask = ref({
  title: '',
  description: '',
  priority: 'p2',
  assignee_id: '',
  due_date: ''
})

// Methods
function getCardVariant(status) {
  return {
    pending: 'default',
    in_progress: 'warning',
    review: 'default',
    completed: 'success',
    cancelled: 'danger'
  }[status] || 'default'
}

function getStatusBadge(status) {
  return {
    pending: 'info',
    in_progress: 'warning',
    review: 'info',
    completed: 'success',
    cancelled: 'danger'
  }[status] || 'info'
}

function getStatusLabel(status) {
  return {
    pending: '待处理',
    in_progress: '进行中',
    review: '待审核',
    completed: '已完成',
    cancelled: '已取消'
  }[status] || status
}

function truncateText(text, maxLength) {
  if (!text) return ''
  return text.length > maxLength ? text.slice(0, maxLength) + '...' : text
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function formatDateTime(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

function getAssigneeName(agentId) {
  if (!agentId) return ''
  for (const dept of departments.value) {
    const agent = dept.agents?.find(a => a.id === agentId)
    if (agent) return `${dept.name} - ${agent.name}`
  }
  return ''
}

function applyFilters() {
  taskStore.setFilters({
    status: currentFilters.status || null,
    priority: currentFilters.priority || null,
    assignee_id: currentFilters.assignee_id || null,
    assignee_type: currentFilters.assignee_id ? 'agent' : null
  })
  taskStore.fetchTasks()
}

function changePage(page) {
  taskStore.setPage(page)
  taskStore.fetchTasks()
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
      assignee_type: newTask.value.assignee_id ? 'agent' : null,
      assignee_id: newTask.value.assignee_id || null
    }
    
    const result = await taskStore.createTask(data)
    if (result) {
      toast.success('任务创建成功')
      showCreateModal.value = false
      newTask.value = { title: '', description: '', priority: 'p2', assignee_id: '', due_date: '' }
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
    showDetailModal.value = true
  }
}

function closeTaskDetail() {
  showDetailModal.value = false
  selectedTask.value = null
  newSubtaskTitle.value = ''
  newCommentContent.value = ''
}

async function updateTaskStatus(status) {
  const result = await taskStore.updateTask(selectedTask.value.id, { status })
  if (result) {
    selectedTask.value = { ...selectedTask.value, status }
    toast.success('状态更新成功')
  }
}

async function completeTask() {
  const result = await taskStore.completeTask(selectedTask.value.id)
  if (result) {
    selectedTask.value = { ...selectedTask.value, ...result }
    toast.success('任务已完成')
  }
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

// Lifecycle
onMounted(async () => {
  await departmentStore.fetchDepartments()
  await taskStore.fetchTasks()
})
</script>

<style scoped>
.tasks-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* Header */
.tasks-page__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.tasks-page__title {
  margin: 0 0 8px 0;
  font-size: 32px;
  font-weight: 700;
  color: var(--primary-fluorescent-green);
}

.tasks-page__subtitle {
  margin: 0;
  color: var(--text-muted);
  font-size: 14px;
}

/* Filters */
.tasks-page__filters {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 24px;
  padding: 16px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 150px;
}

.filter-label {
  font-size: 12px;
  color: var(--text-muted);
}

.filter-select {
  padding: 8px 12px;
  background: var(--bg-dark-secondary);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  cursor: pointer;
}

.filter-select:focus {
  outline: none;
  border-color: var(--primary-neon-blue);
}

/* Loading & Empty States */
.tasks-page__loading,
.tasks-page__empty {
  padding: 40px 0;
}

.tasks-page__loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: var(--text-muted);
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

/* Tasks List */
.tasks-page__list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* Task Card */
.task-card {
  cursor: pointer;
}

.task-card__content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.task-card__main {
  flex: 1;
}

.task-card__title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.task-card__description {
  margin: 0;
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.task-card__meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.task-card__badges {
  display: flex;
  align-items: center;
  gap: 8px;
}

.task-card__priority {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.task-card__priority--p0 { background: rgba(255, 0, 60, 0.2); color: var(--status-error); }
.task-card__priority--p1 { background: rgba(255, 165, 0, 0.2); color: #ffa500; }
.task-card__priority--p2 { background: rgba(0, 240, 255, 0.2); color: var(--primary-neon-blue); }
.task-card__priority--p3 { background: rgba(255, 255, 255, 0.1); color: var(--text-muted); }

.task-card__info {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 12px;
  color: var(--text-muted);
}

.task-card__assignee,
.task-card__due,
.task-card__created {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* Pagination */
.tasks-page__pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  padding: 16px;
}

.pagination-info {
  font-size: 14px;
  color: var(--text-muted);
}

/* Form Styles */
.form-group {
  margin-bottom: 16px;
}

.form-group--half {
  flex: 1;
}

.form-row {
  display: flex;
  gap: 16px;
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

/* Task Detail */
.task-detail__actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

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
  display: flex;
  align-items: center;
  gap: 8px;
}

.task-detail__count {
  font-size: 12px;
  color: var(--text-muted);
  font-weight: normal;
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
  line-height: 1.6;
}

/* Subtasks */
.subtasks-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.subtask-item {
  padding: 10px 12px;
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
  width: 16px;
  height: 16px;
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
  max-height: 250px;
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
  line-height: 1.5;
}

/* Responsive */
@media (max-width: 767px) {
  .tasks-page__header {
    flex-direction: column;
    gap: 16px;
  }

  .tasks-page__filters {
    flex-direction: column;
  }

  .filter-group {
    width: 100%;
  }

  .form-row {
    flex-direction: column;
  }

  .task-detail__info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
