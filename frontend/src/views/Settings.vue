<template>
  <div class="settings-page">
    <!-- Header -->
    <div class="settings-page__header">
      <h1 class="settings-page__title" style="color: var(--status-warning); text-shadow: 0 0 20px var(--status-warning);">
        LLM 设置
      </h1>
      <p class="settings-page__subtitle">配置 AI 模型连接参数</p>
    </div>

    <!-- Loading State -->
    <div v-if="settingsStore.loading && !settingsStore.globalConfig" class="settings-page__loading">
      <Loader2 :size="32" class="animate-spin" />
      <p>加载配置中...</p>
    </div>

    <template v-else>
      <!-- Global LLM Config -->
      <CyberCard class="settings-page__section" glowing>
        <template #header>
          <div class="section-header">
            <Cpu :size="20" />
            <span>全局 LLM 配置</span>
          </div>
        </template>
        
        <div class="config-form">
          <div class="form-group">
            <label class="form-label">API Base URL</label>
            <CyberInput 
              v-model="globalForm.api_base" 
              placeholder="https://api.openai.com/v1"
            />
            <p class="form-hint">OpenAI 兼容的 API 端点地址</p>
          </div>

          <div class="form-group">
            <label class="form-label">API Key</label>
            <CyberInput 
              v-model="globalForm.api_key" 
              type="password"
              placeholder="sk-..."
            />
            <p class="form-hint">API 密钥（保存后将被加密存储）</p>
          </div>

          <div class="form-group">
            <label class="form-label">模型名称</label>
            <select v-model="globalForm.model" class="cyber-select">
              <option value="" disabled>请选择模型</option>
              <optgroup v-for="group in modelGroups" :key="group.brand" :label="group.brand">
                <option v-for="m in group.models" :key="m.name" :value="m.name">
                  {{ m.name }}
                </option>
              </optgroup>
            </select>
            <p class="form-hint">使用的模型标识符</p>
          </div>

          <div class="form-row">
            <div class="form-group form-group--half">
              <label class="form-label">Temperature ({{ globalForm.temperature }})</label>
              <div class="slider-wrapper">
                <input 
                  type="range" 
                  v-model.number="globalForm.temperature" 
                  min="0" 
                  max="2" 
                  step="0.1"
                  class="form-slider"
                />
                <div class="slider-labels">
                  <span>0</span>
                  <span>1</span>
                  <span>2</span>
                </div>
              </div>
              <p class="form-hint">控制输出的随机性，0 更确定，2 更随机</p>
            </div>

            <div class="form-group form-group--half">
              <label class="form-label">Max Tokens</label>
              <CyberInput 
                v-model.number="globalForm.max_tokens" 
                type="number"
                placeholder="2048"
              />
              <p class="form-hint">单次回复的最大 token 数</p>
            </div>
          </div>

          <div class="form-actions">
            <CyberButton 
              variant="ghost" 
              @click="testConnection(globalForm)"
              :loading="testing"
            >
              <Zap :size="16" />
              测试连接
            </CyberButton>
            <CyberButton 
              variant="primary" 
              @click="saveGlobalConfig"
              :loading="settingsStore.saving"
            >
              <Save :size="16" />
              保存配置
            </CyberButton>
          </div>
        </div>
      </CyberCard>

      <!-- Department Configs -->
      <div class="settings-page__departments">
        <h2 class="settings-page__section-title">
          <Building2 :size="20" />
          部门独立配置
        </h2>
        <p class="settings-page__section-desc">
          每个部门可以使用独立的 LLM 配置，未启用时将使用全局配置
        </p>

        <!-- Loading departments -->
        <div v-if="departmentStore.loading" class="settings-page__loading-small">
          <Loader2 :size="20" class="animate-spin" />
          <span>加载部门...</span>
        </div>

        <div v-else class="departments-grid">
          <CyberCard 
            v-for="dept in departments" 
            :key="dept.id"
            :variant="getDeptConfigEnabled(dept.id) ? 'default' : 'default'"
            :glowing="getDeptConfigEnabled(dept.id)"
            class="department-config-card"
          >
            <template #header>
              <div class="dept-config-header">
                <div class="dept-config-header__info">
                  <CyberAvatar 
                    :name="dept.agents?.[0]?.name || dept.name"
                    :codename="dept.agents?.[0]?.codename || 'AI'"
                    :color="getAgentColor(dept)"
                    size="sm"
                  />
                  <span class="dept-config-header__name">{{ dept.name }}</span>
                </div>
                <label class="custom-toggle">
                  <input 
                    type="checkbox" 
                    :checked="getDeptConfigEnabled(dept.id)"
                    @change="toggleDeptConfig(dept.id, $event)"
                  />
                  <span class="custom-toggle__slider"></span>
                  <span class="custom-toggle__label">
                    {{ getDeptConfigEnabled(dept.id) ? '自定义' : '全局' }}
                  </span>
                </label>
              </div>
            </template>

            <!-- Custom Config Form -->
            <div v-if="getDeptConfigEnabled(dept.id)" class="config-form config-form--compact">
              <div class="form-group">
                <label class="form-label">API Base URL</label>
                <CyberInput 
                  v-model="deptForms[dept.id].api_base" 
                  placeholder="使用全局配置"
                />
              </div>

              <div class="form-group">
                <label class="form-label">API Key</label>
                <CyberInput 
                  v-model="deptForms[dept.id].api_key" 
                  type="password"
                  placeholder="使用全局配置"
                />
              </div>

              <div class="form-group">
                <label class="form-label">模型名称</label>
                <select v-model="deptForms[dept.id].model" class="cyber-select">
                  <option value="">使用全局配置</option>
                  <optgroup v-for="group in modelGroups" :key="group.brand" :label="group.brand">
                    <option v-for="m in group.models" :key="m.name" :value="m.name">
                      {{ m.name }}
                    </option>
                  </optgroup>
                </select>
              </div>

              <div class="form-row">
                <div class="form-group form-group--half">
                  <label class="form-label">Temperature</label>
                  <input 
                    type="range" 
                    v-model.number="deptForms[dept.id].temperature" 
                    min="0" 
                    max="2" 
                    step="0.1"
                    class="form-slider"
                  />
                  <span class="slider-value">{{ deptForms[dept.id].temperature }}</span>
                </div>

                <div class="form-group form-group--half">
                  <label class="form-label">Max Tokens</label>
                  <CyberInput 
                    v-model.number="deptForms[dept.id].max_tokens" 
                    type="number"
                    placeholder="2048"
                  />
                </div>
              </div>

              <div class="form-actions">
                <CyberButton 
                  variant="ghost" 
                  size="sm"
                  @click="testConnection(deptForms[dept.id])"
                  :loading="testing"
                >
                  测试
                </CyberButton>
                <CyberButton 
                  variant="primary" 
                  size="sm"
                  @click="saveDeptConfig(dept.id)"
                  :loading="settingsStore.saving"
                >
                  保存
                </CyberButton>
              </div>
            </div>

            <!-- Using Global Config Notice -->
            <div v-else class="using-global">
              <Settings :size="20" />
              <span>使用全局配置</span>
            </div>
          </CyberCard>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { Loader2, Cpu, Zap, Save, Building2, Settings } from 'lucide-vue-next'
import { CyberCard, CyberInput, CyberButton, CyberAvatar } from '@/components/cyber'
import { useSettingsStore } from '@/stores/settings'
import { useDepartmentStore } from '@/stores/departments'
import { chatWithAgent } from '@/api/agents'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const departmentStore = useDepartmentStore()
const toast = useToast()

// Get modelGroups from store
const modelGroups = computed(() => settingsStore.modelGroups)

// State
const testing = ref(false)

const globalForm = reactive({
  api_base: '',
  api_key: '',
  model: '',
  temperature: 0.7,
  max_tokens: 2048
})

const deptForms = reactive({})
const deptConfigEnabled = reactive({})

// Computed
const departments = computed(() => departmentStore.departments)

// Methods
function getAgentColor(dept) {
  if (dept.agents?.[0]?.avatar_config?.color) {
    return dept.agents[0].avatar_config.color
  }
  const colors = { ceo: '#00f0ff', finance: '#ffd700', rd: '#bc13fe' }
  return colors[dept.code] || '#00f0ff'
}

function getDeptConfigEnabled(deptId) {
  return deptConfigEnabled[deptId] === true
}

async function toggleDeptConfig(deptId, event) {
  const enabled = event.target.checked
  deptConfigEnabled[deptId] = enabled
  
  if (enabled) {
    // Initialize form with existing config or defaults
    await settingsStore.fetchDepartmentConfig(deptId)
    const config = settingsStore.getDepartmentConfig(deptId)
    
    if (!deptForms[deptId]) {
      deptForms[deptId] = {}
    }
    
    if (config?.is_custom && config?.config) {
      Object.assign(deptForms[deptId], {
        api_base: config.config.api_base || '',
        api_key: '',
        model: config.config.model || '',
        temperature: config.config.temperature || 0.7,
        max_tokens: config.config.max_tokens || 2048
      })
    } else {
      // Copy from global
      Object.assign(deptForms[deptId], {
        api_base: globalForm.api_base,
        api_key: '',
        model: globalForm.model,
        temperature: globalForm.temperature,
        max_tokens: globalForm.max_tokens
      })
    }
  }
}

function initGlobalForm() {
  const config = settingsStore.globalConfig
  if (config) {
    globalForm.api_base = config.api_base || ''
    globalForm.api_key = ''  // Don't show existing key
    globalForm.model = config.model || ''
    globalForm.temperature = config.temperature ?? 0.7
    globalForm.max_tokens = config.max_tokens || 2048
  }
}

async function saveGlobalConfig() {
  // Only send non-empty fields
  const data = {}
  if (globalForm.api_base) data.api_base = globalForm.api_base
  if (globalForm.api_key) data.api_key = globalForm.api_key
  if (globalForm.model) data.model = globalForm.model
  data.temperature = parseFloat(globalForm.temperature)
  data.max_tokens = parseInt(globalForm.max_tokens)
  
  const success = await settingsStore.updateGlobalConfig(data)
  if (success) {
    toast.success('全局配置已保存')
    globalForm.api_key = ''  // Clear after save
  } else {
    toast.error(settingsStore.error || '保存失败')
  }
}

async function saveDeptConfig(deptId) {
  const form = deptForms[deptId]
  if (!form) return
  
  const data = {}
  if (form.api_base) data.api_base = form.api_base
  if (form.api_key) data.api_key = form.api_key
  if (form.model) data.model = form.model
  data.temperature = parseFloat(form.temperature)
  data.max_tokens = parseInt(form.max_tokens)
  
  const success = await settingsStore.updateDepartmentConfig(deptId, data)
  if (success) {
    toast.success('部门配置已保存')
    form.api_key = ''  // Clear after save
  } else {
    toast.error(settingsStore.error || '保存失败')
  }
}

async function testConnection(config) {
  if (!config.api_base || !config.model) {
    toast.warning('请先填写 API Base URL 和模型名称')
    return
  }
  
  testing.value = true
  try {
    // Find an agent to test with
    const dept = departments.value[0]
    const agentId = dept?.agents?.[0]?.id
    
    if (!agentId) {
      toast.warning('暂无可用的 Agent 进行测试')
      return
    }
    
    const result = await chatWithAgent(agentId, {
      content: '你好，这是一条测试消息。请简短回复确认连接正常。',
      context: { test: true }
    })
    
    if (result.success) {
      toast.success('连接测试成功！')
    } else {
      toast.error('连接测试失败：' + (result.error || '未知错误'))
    }
  } catch (e) {
    toast.error('连接测试失败：' + (e.message || '网络错误'))
  } finally {
    testing.value = false
  }
}

// Watch for config changes
watch(() => settingsStore.globalConfig, initGlobalForm, { immediate: true })

// Initialize department configs
watch(departments, async (deps) => {
  for (const dept of deps) {
    await settingsStore.fetchDepartmentConfig(dept.id)
    const config = settingsStore.getDepartmentConfig(dept.id)
    deptConfigEnabled[dept.id] = config?.is_custom === true
    
    if (config?.is_custom && config?.config) {
      deptForms[dept.id] = {
        api_base: config.config.api_base || '',
        api_key: '',
        model: config.config.model || '',
        temperature: config.config.temperature ?? 0.7,
        max_tokens: config.config.max_tokens || 2048
      }
    }
  }
}, { immediate: true })

// Lifecycle
onMounted(async () => {
  await settingsStore.fetchGlobalConfig()
  await settingsStore.fetchAvailableModels()
  await departmentStore.fetchDepartments()
})
</script>

<style scoped>
.settings-page {
  max-width: 900px;
  margin: 0 auto;
}

/* Header */
.settings-page__header {
  margin-bottom: 32px;
}

.settings-page__title {
  margin: 0 0 8px 0;
  font-size: 32px;
  font-weight: 700;
}

.settings-page__subtitle {
  margin: 0;
  color: var(--text-muted);
  font-size: 14px;
}

/* Loading */
.settings-page__loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 16px;
  color: var(--text-muted);
}

.settings-page__loading-small {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px;
  color: var(--text-muted);
  font-size: 14px;
}

/* Sections */
.settings-page__section {
  margin-bottom: 32px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.settings-page__section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.settings-page__section-desc {
  margin: 0 0 20px 0;
  font-size: 14px;
  color: var(--text-muted);
}

/* Config Form */
.config-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.config-form--compact {
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group--half {
  flex: 1;
}

.form-row {
  display: flex;
  gap: 20px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
}

.form-hint {
  margin: 4px 0 0 0;
  font-size: 12px;
  color: var(--text-muted);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  margin-top: 8px;
}

/* Slider */
.slider-wrapper {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.form-slider {
  width: 100%;
  height: 6px;
  background: var(--bg-dark-secondary);
  border-radius: 3px;
  appearance: none;
  outline: none;
}

.form-slider::-webkit-slider-thumb {
  appearance: none;
  width: 16px;
  height: 16px;
  background: var(--primary-neon-blue);
  border-radius: 50%;
  cursor: pointer;
  box-shadow: 0 0 10px var(--primary-neon-blue);
}

.form-slider::-moz-range-thumb {
  width: 16px;
  height: 16px;
  background: var(--primary-neon-blue);
  border-radius: 50%;
  cursor: pointer;
  border: none;
  box-shadow: 0 0 10px var(--primary-neon-blue);
}

.slider-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-muted);
}

.slider-value {
  font-size: 12px;
  color: var(--primary-neon-blue);
  font-weight: 600;
  margin-top: 4px;
}

/* Departments Grid */
.departments-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

@media (max-width: 500px) {
  .departments-grid {
    grid-template-columns: 1fr;
  }
}

/* Department Config Card */
.department-config-card {
  overflow: hidden;
}

.dept-config-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dept-config-header__info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.dept-config-header__name {
  font-size: 15px;
  font-weight: 600;
}

/* Custom Toggle */
.custom-toggle {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.custom-toggle input {
  display: none;
}

.custom-toggle__slider {
  position: relative;
  width: 44px;
  height: 24px;
  background: var(--bg-dark-primary);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  transition: all var(--transition-fast);
}

.custom-toggle__slider::before {
  content: '';
  position: absolute;
  top: 3px;
  left: 3px;
  width: 16px;
  height: 16px;
  background: var(--text-muted);
  border-radius: 50%;
  transition: all var(--transition-fast);
}

.custom-toggle input:checked + .custom-toggle__slider {
  background: rgba(0, 240, 255, 0.2);
  border-color: var(--primary-neon-blue);
}

.custom-toggle input:checked + .custom-toggle__slider::before {
  transform: translateX(20px);
  background: var(--primary-neon-blue);
  box-shadow: 0 0 10px var(--primary-neon-blue);
}

.custom-toggle__label {
  font-size: 12px;
  color: var(--text-muted);
}

.custom-toggle input:checked ~ .custom-toggle__label {
  color: var(--primary-neon-blue);
}

/* Using Global Notice */
.using-global {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 24px;
  color: var(--text-muted);
  font-size: 14px;
}

/* Responsive */
@media (max-width: 767px) {
  .form-row {
    flex-direction: column;
  }
}

/* Cyber Select */
.cyber-select {
  width: 100%;
  padding: 10px 12px;
  background: var(--bg-dark, #0a0e17);
  border: 1px solid rgba(0, 240, 255, 0.2);
  border-radius: 4px;
  color: var(--text-primary, #e0e0e0);
  font-size: 14px;
  outline: none;
  transition: border-color 0.3s;
  appearance: none;
  -webkit-appearance: none;
  cursor: pointer;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%2300f0ff' d='M6 8L1 3h10z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
}

.cyber-select:focus {
  border-color: var(--primary-neon-blue, #00f0ff);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.15);
}

.cyber-select:hover {
  border-color: rgba(0, 240, 255, 0.4);
}

.cyber-select option {
  background: var(--bg-card, #141925);
  color: var(--text-primary, #e0e0e0);
  padding: 8px;
}

.cyber-select optgroup {
  background: var(--bg-dark, #0a0e17);
  color: var(--primary-neon-blue, #00f0ff);
  font-weight: bold;
}
</style>
