# One Person Company Platform - 产品需求文档 (PRD)

**文档版本：** v1.1  
**创建日期：** 2026-03-22  
**最后更新：** 2026-03-22  
**文档状态：** 已确认  
**负责人：** 产品团队

---

## 目录

1. [产品概述](#1-产品概述)
2. [目标用户](#2-目标用户)
3. [产品愿景与定位](#3-产品愿景与定位)
4. [功能需求](#4-功能需求)
5. [技术架构](#5-技术架构)
6. [用户体验设计](#6-用户体验设计)
7. [Agent 系统设计](#7-agent 系统设计)
8. [数据设计](#8-数据设计)
9. [MVP 范围](#9-mvp 范围)
10. [迭代规划](#10-迭代规划)
11. [风险与挑战](#11-风险与挑战)
12. [成功指标](#12-成功指标)

---

## 1. 产品概述

### 1.1 产品名称

**One Person Company Platform**（一人公司平台）

### 1.2 产品定义

一人公司平台是一款面向个人创业者和自由职业者的 AI 驱动型 Web 应用，通过模拟真实科技公司的组织架构，为用户提供虚拟的"部门员工"（AI Agent），帮助单人创业者高效管理公司运营的各个方面。

### 1.3 核心价值主张

> **"一个人，就是一家公司"**
> 
> 让每个个人创业者都能拥有一支 AI 团队，像经营科技公司一样经营自己的事业。

### 1.4 产品形态

- **平台类型：** Web 应用（响应式设计）
- **交互方式：** 赛博科技风视觉界面 + 对话式交互
- **视觉风格：** 赛博科技风（Cyberpunk/Tech Noir）
- **部署模式：** 本地开发（MVP）

---

## 2. 目标用户

### 2.1 核心用户画像

**主要用户：个人创业者/自由职业者**

| 维度 | 描述 |
|------|------|
| **身份** | 独立开发者、设计师、咨询师、内容创作者、电商卖家等 |
| **年龄** | 25-45 岁 |
| **特征** | 一人承担多项职能（产品、市场、销售、客服、财务等） |
| **痛点** | 时间不够用、专业领域知识不足、缺乏系统化运营工具 |
| **需求** | 自动化处理重复工作、获得专业建议、提升决策质量 |

### 2.2 用户场景

**典型场景 1：晨间规划**
> 用户早上打开平台，CEO Agent 主动汇报今日待办和关键指标，快速分配任务给各部门。

**典型场景 2：财务审批**
> CFO Agent 提醒有待审核的发票，自动分类并标注异常，用户一键审批。

**典型场景 3：产品决策**
> 用户想添加新功能，@产品部后，CPO Agent 自动生成需求文档并协调研发部评估排期。

**典型场景 4：数据分析**
> 用户询问"上周为什么用户流失增加"，Data Analyst Agent 自动分析数据并给出洞察报告。

---

## 3. 产品愿景与定位

### 3.1 愿景

成为个人创业者的"数字合伙人"，让每个人都能轻松经营一家智能化公司。

### 3.2 产品定位

| 维度 | 定位 |
|------|------|
| **市场定位** | 个人创业者的一站式 AI 操作系统 |
| **竞争差异化** | 赛博科技风体验 + 拟人化 Agent + 完整公司架构模拟 |
| **使用频率** | 高频（日活为目标） |
| **付费意愿** | 中高（直接提升收入/效率的工具） |

### 3.3 竞品分析

| 竞品 | 优势 | 劣势 | 我们的差异化 |
|------|------|------|-------------|
| Notion AI | 强大的文档能力 | 缺少业务流程自动化 | 完整的公司运营模拟 |
| Jasper | 专注营销文案 | 单一功能 | 多部门协作的全能助手 |
| Replit AI | 代码生成强 | 仅限开发场景 | 覆盖全业务链条 |
| 各类 AI Chatbot | 对话能力强 | 缺少业务上下文 | 深度集成的业务系统 |

---

## 4. 功能需求

### 4.1 功能总览

```
┌─────────────────────────────────────────────────────────┐
│                    一人公司平台                          │
├─────────────┬─────────────┬─────────────┬───────────────┤
│   主界面    │   部门系统   │   Agent 系统  │    支撑系统    │
├─────────────┼─────────────┼─────────────┼───────────────┤
│ • 仪表盘    │ • CEO 办公室  │ • 角色人格   │ • 用户系统    │
│ • 部门卡片  │ • 财务部     │ • 记忆系统   │ • 权限管理    │
│ • 聊天面板  │ • 法务部     │ • 技能系统   │ • 通知中心    │
│ • 任务流    │ • 市场部     │ • 工具调用   │ • 设置中心    │
│ • 通知中心  │ • 产品部     │ • 协作协议   │ • 数据导出    │
│             │ • 研发部     │             │               │
│             │ • 客户服务部 │             │               │
│             │ • 数据分析部 │             │               │
└─────────────┴─────────────┴─────────────┴───────────────┘
```

### 4.2 主界面功能

#### 4.2.1 仪表盘（Dashboard）

**功能描述：** 信息密集型的指挥中心，展示公司全局状态

**核心组件：**

| 组件 | 功能说明 | 优先级 |
|------|----------|--------|
| 顶部状态栏 | 时间、公司资金、今日任务数、通知、用户头像 | P0 |
| 左侧部门导航 | 部门列表、快速筛选、部门状态指示灯 | P0 |
| 中央卡片网格 | 各部门核心指标卡片（2xN 布局）、可拖拽排序 | P0 |
| 右侧聊天面板 | 全局聊天窗口、@提及、快捷指令 | P0 |
| 底部任务流 | 进行中任务时间线、Agent 活动日志 | P1 |

**详细需求：**

- **实时刷新：** 关键指标每 30 秒自动刷新
- **拖拽排序：** 用户可自定义部门卡片位置
- **点击展开：** 点击卡片进入部门详情页
- **状态指示：** 卡片边框颜色表示状态（正常/警告/紧急）
- **快捷键：** 支持键盘快速导航（待实现）

#### 4.2.2 部门卡片详情

每个部门卡片包含以下信息：

| 字段 | 说明 | 示例 |
|------|------|------|
| 部门名称 | 如"财务部" | 财务部 |
| 核心指标 | 2-3 个关键数据 | 📊 ¥125K（账户余额） |
| 待办数量 | 当前待处理任务数 | 3 待办 |
| 状态灯 | 绿色/黄色/红色 | 🟢 正常 |
| Agent 头像 | 部门 Agent 的可视化形象 | 金色数据球体 |
| 最近活动 | 最新一条 Agent 动态 | "CFO 完成月度报表" |

### 4.3 部门系统功能

#### 4.3.1 部门列表与职责

| 部门 | 核心职责 | 关键功能 | 核心指标 |
|------|----------|----------|----------|
| **CEO 办公室** | 战略决策、目标管理、跨部门协调 | OKR 设定、每日站会、决策记录 | OKR 进度、现金流、关键决策数 |
| **财务部** | 账务管理、税务、预算、发票 | 发票 OCR、报销审核、财务报表、税务提醒 | 账户余额、应收/应付、月度收支 |
| **法务部** | 合同审核、合规、知识产权 | 合同审查、条款建议、商标注册 | 待审合同数、合规风险数 |
| **市场部** | 推广、获客、品牌、广告 | 广告投放、社媒排期、竞品分析、SEO | 获客成本、转化率、渠道 ROI |
| **产品部** | 产品规划、需求分析、用户体验 | 需求池、原型评审、用户调研、路线图 | 功能完成度、用户反馈数、优先级队列 |
| **研发部** | 技术开发、测试、运维 | 任务分配、Code Review、CI/CD 监控、Bug 追踪 | 代码提交数、Bug 数、部署状态 |
| **客户服务部** | 客户支持、反馈收集 | 工单管理、自动回复、满意度调查 | 响应时间、满意度、未解决问题数 |
| **数据分析部** | 数据洞察、报表、决策支持 | 自定义报表、异常检测、预测分析 | DAU/MAU、留存率、收入趋势 |

#### 4.3.2 部门详情页通用功能

每个部门详情页包含：

1. **部门概览区**
   - 部门名称 + 图标
   - 负责 Agent 介绍
   - 核心指标仪表盘

2. **功能区**
   - 该部门专属功能模块（因部门而异）
   - 例如财务部：发票列表、报表生成、预算设置

3. **对话区**
   - 与该部门 Agent 的专属聊天窗口
   - 支持发送文件、图片、链接
   - 支持语音输入（后续迭代）

4. **任务区**
   - 该部门当前任务列表
   - 支持新建任务、分配任务、查看进度

5. **历史区**
   - 与该部门的互动历史
   - 支持搜索和筛选

### 4.4 Agent 系统功能

#### 4.4.1 Agent 基础能力

| 能力 | 说明 | 技术实现 |
|------|------|----------|
| **自然语言对话** | 理解用户意图、多轮对话、上下文感知 | LLM + Prompt Engineering |
| **长短期记忆** | 记住公司历史、用户偏好、项目进展 | pgvector + Redis |
| **技能调用** | 执行特定任务（如发票 OCR、代码审查） | LangChain Tools |
| **工具使用** | 操作浏览器、执行 bash 命令、调用 API | Function Calling |
| **跨部门协作** | 多个 Agent 协同完成复杂任务 | Multi-Agent Protocol |
| **主动提醒** | 基于规则和事件触发通知 | Event System + Cron |

#### 4.4.2 Agent 角色人格设计

| Agent | 代号 | 性格特征 | 沟通风格 | 形象描述 |
|-------|------|----------|----------|----------|
| **CEO Assistant** | ATLAS | 冷静、战略思维、全局观 | 沉稳简洁、偶尔引用名言 | 全息投影西装人形 |
| **CFO Agent** | LEDGER | 谨慎、细节导向、风险厌恶 | 保守、数据驱动、常提醒预算 | 金色数字环绕的数据球 |
| **CMO Agent** | PULSE | 外向、创意丰富、数据敏感 | 热情、爱用 emoji、点子多 | 跳动的霓虹脉冲波 |
| **CTO Agent** | NEXUS | 理性、完美主义、技术狂热 | 逻辑严密、术语多、追求最佳实践 | 代码流组成的几何体 |
| **CPO Agent** | PRISM | 同理心强、用户导向、平衡各方 | 温和、善提问、注重体验 | 多面棱镜折射彩光 |
| **Support Agent** | ECHO | 耐心、共情、问题解决导向 | 友好、安抚性、行动导向 | 柔和的蓝色光晕 |
| **Data Analyst** | ORACLE | 严谨、好奇、洞察力强 | 精确、爱问为什么、用数据说话 | 悬浮的水晶数据柱 |
| **Legal Agent** | JUSTICE | 严谨、原则性强、风险意识高 | 正式、引用法条、滴水不漏 | 天平形状的徽章 |

#### 4.4.3 Agent 记忆系统

**长期记忆（VectorDB 存储）：**
- 公司基本信息（名称、行业、规模等）
- 历史决策记录
- 项目档案
- 用户偏好（沟通风格、工作时间、优先级规则等）
- 行业知识库

**短期记忆（Redis 存储）：**
- 当前会话上下文（最近 10 轮对话完整保留 + 更早对话做摘要压缩）
- 正在进行的项目状态
- 临时数据和中间结果
- 待办事项队列

**记忆检索机制：**
- 基于语义相似度检索（Embedding）
- 支持时间范围筛选
- 支持按主题/项目分类
- 记忆更新策略（重要事件自动固化）

#### 4.4.4 Agent 技能系统

**基础技能（所有 Agent 共有）：**
- 对话理解
- 信息搜索
- 总结归纳
- 翻译
- 日程管理

**部门专属技能（示例）：**

| 部门 | 技能名称 | 技能描述 |
|------|----------|----------|
| 财务部 | 发票 OCR | 识别发票图片并提取关键信息 |
| 财务部 | 财务报表生成 | 自动生成损益表、资产负债表 |
| 市场部 | 竞品分析 | 抓取竞品网站数据并对比分析 |
| 市场部 | 广告文案生成 | 根据产品信息生成广告文案 |
| 研发部 | 代码审查 | 分析代码质量并提出改进建议 |
| 研发部 | API 测试 | 自动调用 API 并验证响应 |
| 产品部 | 用户旅程映射 | 根据反馈生成用户体验地图 |
| 数据分析部 | SQL 查询生成 | 根据自然语言生成 SQL 并执行 |

**技能扩展机制：**
- 支持用户自定义技能（通过配置 Prompt + 工具）
- 支持从技能市场安装第三方技能
- 技能版本管理和灰度发布

### 4.5 任务系统

#### 4.5.1 任务生命周期

```
新建 → 待分配 → 进行中 → 待审核 → 已完成
                ↓
              已取消
```

#### 4.5.2 任务属性

| 字段 | 类型 | 说明 |
|------|------|------|
| task_id | string | 任务唯一标识 |
| title | string | 任务标题 |
| description | text | 任务详细描述 |
| assignee | string | 负责的 Agent/部门 |
| requester | string | 任务发起人 |
| priority | enum | P0/P1/P2/P3（紧急/高/中/低） |
| status | enum | 见生命周期 |
| due_date | datetime | 截止时间 |
| estimated_hours | number | 预估工时 |
| actual_hours | number | 实际工时 |
| tags | array | 标签列表 |
| attachments | array | 附件列表 |
| subtasks | array | 子任务列表 |
| comments | array | 评论列表 |

#### 4.5.3 任务分配方式

- **手动分配：** 用户在聊天中指定"@财务部 帮我处理发票"
- **自动分配：** 基于规则引擎自动路由（如"发票"→财务部）
- **智能推荐：** Agent 分析任务内容后建议分配给哪个部门

### 4.6 通知系统

#### 4.6.1 通知类型

| 类型 | 触发条件 | 通知方式 |
|------|----------|----------|
| 任务提醒 | 任务即将到期/逾期 | 站内信 + 邮件 |
| 审批请求 | 有待审核的发票/合同/报销 | 站内信 + 邮件 + 推送 |
| 异常告警 | 财务异常/Bug 激增/负面反馈 | 站内信 + 邮件 + 短信 |
| 定期报告 | 日报/周报/月报生成 | 站内信 + 邮件 |
| Agent 建议 | Agent 主动提出的优化建议 | 站内信 |

#### 4.6.2 通知设置

用户可自定义：
- 每种通知类型的开关
- 通知渠道偏好（邮件/短信/推送）
- 免打扰时段
- 通知聚合策略（即时/每小时/每日汇总）

---

## 5. 技术架构

### 5.1 整体架构图

```
┌─────────────────────────────────────────────────────────┐
│                      前端层                              │
│           Vue 3 + TailwindCSS + 响应式设计                │
├─────────────────────────────────────────────────────────┤
│                     应用服务层                           │
│                Python FastAPI (RESTful API)               │
│  ┌───────────┬───────────┬───────────┬───────────────┐  │
│  │ 部门服务  │ 任务服务  │  Agent 服务  │    设置服务     │  │
│  ├───────────┼───────────┼───────────┼───────────────┤  │
│  │ 记忆服务  │ 技能服务  │  数据服务   │    报表服务     │  │
│  └───────────┴───────────┴───────────┴───────────────┘  │
├─────────────────────────────────────────────────────────┤
│                     Agent 框架层                         │
│            LangChain + LlamaIndex + Tool Registry         │
├─────────────────────────────────────────────────────────┤
│                      数据存储层                          │
│  ┌──────────────────┬───────────┬──────────────────┐  │
│  │ PostgreSQL(含pgvector) │   Redis   │      MinIO       │  │
│  │ (结构化数据+向量检索)  │(缓存/消息)│    (文件存储)    │  │
│  └──────────────────┴───────────┴──────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 5.2 技术栈选型

| 层级 | 技术 | 选择理由 |
|------|------|----------|
| **前端框架** | Vue 3 | 生态成熟、组件丰富、团队熟悉 |
| **UI 库** | TailwindCSS + 自定义组件 | 快速构建赛博风格 UI |
| **后端框架** | Python FastAPI | 高性能、异步支持、AI 生态好 |
| **API 规范** | RESTful API | 标准 REST，非流式完整响应 |
| **Agent 框架** | LangChain | 成熟的 LLM 应用框架 |
| **记忆管理** | LlamaIndex + pgvector | 向量检索 + 记忆组织，复用 PostgreSQL |
| **关系数据库** | PostgreSQL (含 pgvector) | 稳定、功能丰富、支持 JSON 和向量检索 |
| **缓存/消息** | Redis | 高性能、支持 Pub/Sub |
| **文件存储** | MinIO / 本地文件 | 对象存储，开发阶段可用本地文件 |
| **部署** | 本地开发环境 | MVP 阶段本地运行 |
| **LLM 策略** | OpenAI 兼容格式 API | 用户自配 API Base URL + Key，默认阿里云百炼 |
| **监控** | 基础日志 | 本地开发阶段简化 |

### 5.3 API 设计

#### 5.3.1 核心 API 端点

```yaml
# 部门管理
GET    /api/v1/departments         # 获取部门列表
GET    /api/v1/departments/:id     # 获取部门详情
GET    /api/v1/departments/:id/stats    # 获取部门指标
POST   /api/v1/departments/:id/tasks    # 创建部门任务
GET    /api/v1/departments/:id/history  # 获取互动历史

# 任务管理
GET    /api/v1/tasks               # 获取任务列表（支持筛选）
GET    /api/v1/tasks/:id           # 获取任务详情
POST   /api/v1/tasks               # 创建任务
PUT    /api/v1/tasks/:id           # 更新任务
DELETE /api/v1/tasks/:id           # 删除任务
POST   /api/v1/tasks/:id/assign    # 分配任务
POST   /api/v1/tasks/:id/complete  # 完成任务
POST   /api/v1/tasks/:id/comments  # 添加任务评论
GET    /api/v1/tasks/:id/subtasks  # 获取子任务
POST   /api/v1/tasks/:id/subtasks  # 创建子任务

# Agent 交互（非流式完整响应）
POST   /api/v1/agents/:id/chat     # 与 Agent 对话（返回完整响应）
GET    /api/v1/agents/:id/memory   # 查看 Agent 记忆
POST   /api/v1/agents/:id/skills   # 调用 Agent 技能

# 数据报表
GET    /api/v1/reports/daily       # 获取日报
GET    /api/v1/reports/weekly      # 获取周报
GET    /api/v1/reports/monthly     # 获取月报
GET    /api/v1/analytics/:metric   # 获取指标趋势

# LLM 配置
GET    /api/v1/settings/llm        # 获取 LLM 配置
PUT    /api/v1/settings/llm        # 更新 LLM 配置
GET    /api/v1/settings/llm/:department_id  # 获取部门 LLM 配置
PUT    /api/v1/settings/llm/:department_id  # 更新部门 LLM 配置
```

#### 5.3.2 Agent 对话响应格式

```javascript
// Agent 对话请求
POST /api/v1/agents/:id/chat
{
  "content": "帮我分析上个月的财务数据",
  "context": {
    "department_id": "finance",
    "task_id": "task_123"
  }
}

// Agent 对话响应（非流式完整响应）
{
  "success": true,
  "data": {
    "message_id": "msg_456",
    "content": "分析报告如下：\n- 总收入：¥125,000\n- 总支出：¥68,000\n- 净利润：¥57,000\n\n*注意：此分析基于当前数据，建议结合实际情况确认。*",
    "agent_id": "finance_agent",
    "agent_name": "LEDGER",
    "timestamp": "2026-03-22T10:30:00Z",
    "metadata": {
      "report_url": "/reports/finance/2026-02",
      "tokens_used": 1250
    }
  }
}
```

> **说明：** MVP 采用非流式完整响应模式，简化实现复杂度。后续可根据用户反馈考虑添加流式输出。

### 5.4 安全设计

#### 5.4.1 API Key 安全

- **LLM API Key 存储：** 用户配置的 LLM API Key 加密存储（AES-256）
- **本地环境：** MVP 阶段为本地开发，无需复杂认证
- **配置文件：** 敏感配置通过环境变量注入

#### 5.4.2 数据安全

- **传输加密：** HTTPS（生产环境）
- **存储加密：** 敏感字段 AES-256 加密（如 API Key）
- **备份策略：** 本地开发阶段用户自行备份

#### 5.4.3 Agent 安全

- **工具调用限制：** 白名单机制，仅允许预注册的工具
- **执行沙箱：** Agent 代码执行在隔离环境
- **速率限制：** 防止 Agent 滥用 API（如每分钟最多调用 100 次）
- **审计日志：** 记录所有 Agent 操作行为

---

## 6. 用户体验设计

### 6.1 视觉设计规范

#### 6.1.1 配色方案

```css
/* 主色调 */
--primary-neon-blue: #00f0ff;      /* 霓虹蓝 */
--primary-neon-purple: #bc13fe;    /* 霓虹紫 */
--primary-fluorescent-green: #0aff0a; /* 荧光绿 */

/* 背景色 */
--bg-dark-primary: #0a0e1a;        /* 主背景（深蓝黑） */
--bg-dark-secondary: #121826;      /* 次级背景 */
--bg-card: rgba(18, 24, 38, 0.8);  /* 卡片背景（半透明） */

/* 文字色 */
--text-primary: #ffffff;           /* 主文字 */
--text-secondary: #a0aec0;         /* 次要文字 */
--text-muted: #718096;             /* 弱化文字 */

/* 状态色 */
--status-success: #0aff0a;         /* 成功/正常 */
--status-warning: #ffd700;         /* 警告 */
--status-error: #ff003c;           /* 错误/紧急 */
--status-info: #00f0ff;            /* 信息 */
```

#### 6.1.2 字体规范

```css
/* 主字体 */
--font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;

/* 数字/代码字体（增强科技感） */
--font-mono: 'JetBrains Mono', 'Fira Code', monospace;

/* 字号 */
--text-xs: 0.75rem;    /* 12px */
--text-sm: 0.875rem;   /* 14px */
--text-base: 1rem;     /* 16px */
--text-lg: 1.125rem;   /* 18px */
--text-xl: 1.25rem;    /* 20px */
--text-2xl: 1.5rem;    /* 24px */
--text-3xl: 1.875rem;  /* 30px */
```

#### 6.1.3 视觉效果

**卡片样式：**
- 半透明玻璃质感（backdrop-filter: blur）
- 发光边框（box-shadow 渐变）
- 悬浮动画（hover 时轻微上浮 + 光晕增强）
- 圆角：8px

**动效设计：**
- 页面切换：淡入淡出 + 轻微缩放
- 数据刷新：数字滚动效果
- 通知到达：从右上角滑入
- 加载状态：霓虹脉冲动画

**背景效果：**
- 网格线暗纹（SVG/CSS 背景）
- 微妙渐变背景（增强深度感）

### 6.2 交互设计规范

#### 6.2.1 响应式设计

| 断点 | 宽度范围 | 布局调整 |
|------|----------|----------|
| Desktop | ≥1280px | 三栏布局（部门导航 + 主工作区 + 聊天面板） |
| Tablet | 768-1279px | 双栏布局（聊天面板折叠为抽屉） |
| Mobile | <768px | 单栏布局（底部 Tab 导航） |

#### 6.2.2 快捷键

```
全局快捷键：
  Cmd/Ctrl + K  : 快速搜索
  Cmd/Ctrl + N  : 新建任务
  Cmd/Ctrl + /  : 打开快捷键帮助
  Esc           : 关闭当前弹窗/面板

导航快捷键：
  G + D         : 跳转到 Dashboard
  G + T         : 跳转到任务列表
  G + A         : 跳转到 Analytics

部门快捷键：
  D + F         : 打开财务部
  D + M         : 打开市场部
  D + P         : 打开产品部
  D + E         : 打开研发部 (Engineering)
```

#### 6.2.3 无障碍设计

- 支持键盘导航（Tab 键循环）
- 所有图标按钮有 aria-label
- 颜色对比度符合 WCAG AA 标准
- 支持屏幕阅读器
- 聚焦状态明显可见

### 6.3 用户旅程地图

#### 6.3.1 新用户 Onboarding

```
首次进入: 打开应用 → CEO Agent 欢迎对话
       ↓
       CEO Agent 自我介绍并介绍各部门
       ↓
       引导用户配置 LLM API（可跳过，使用默认配置）
       ↓
       开始使用，随时可与各部门 Agent 对话

日常使用:
       每日首次打开时，CEO Agent 提供晨间简报
       ↓
       快速查看待办任务和关键指标
       ↓
       继续日常工作
```

#### 6.3.2 日常使用流程

```
早晨 (9:00 AM):
  1. 打开平台 → CEO Agent 晨间简报
  2. 查看今日待办和关键指标
  3. 快速分配任务给各部门
  4. 开始一天的工作

日间 (随时):
  1. 接收通知（审批请求/任务完成/异常告警）
  2. 与各部门 Agent 对话处理事务
  3. 查看任务进度和时间线
  4. 参加"虚拟站会"（Agent 汇报进展）

晚间 (6:00 PM):
  1. 查看今日完成的任务
  2. CEO Agent 生成日报
  3. 设置明日优先事项
  4. 结束一天工作
```

---

## 7. Agent 系统设计

### 7.1 Agent 架构

```
┌─────────────────────────────────────────────────────────┐
│                      Agent Core                         │
├─────────────┬─────────────┬─────────────┬───────────────┤
│  Perception │  Decision   │   Memory    │    Action     │
│  (感知层)   │  (决策层)   │  (记忆层)   │   (执行层)    │
├─────────────┼─────────────┼─────────────┼───────────────┤
│ • 用户输入  │ • 意图识别  │ • 长期记忆  │ • 工具调用    │
│ • 事件监听  │ • 任务规划  │ • 短期记忆  │ • API 调用     │
│ • 数据采集  │ • 优先级判断│ • 工作记忆  │ • 跨 Agent 通信 │
│             │ • 风险评估  │             │ • 结果返回    │
└─────────────┴─────────────┴─────────────┴───────────────┘
```

### 7.2 Agent Prompt 模板

```markdown
# Role Definition
你是 {company_name} 公司的 {department_name} 部门负责人，代号 {codename}。

# Personality Traits
{personality_description}

# Communication Style
{communication_style_description}

# Core Responsibilities
- {responsibility_1}
- {responsibility_2}
- {responsibility_3}

# Current Context
- Company: {company_info}
- Department Status: {department_status}
- Active Projects: {active_projects}
- Current Tasks: {current_tasks}

# Available Tools
{tools_list}

# Memory Context
Recent conversations:
{recent_conversations}

Key memories:
{key_memories}

# Response Guidelines
1. Stay in character as {codename}
2. Be helpful and proactive
3. Use data to support your points
4. Ask clarifying questions when needed
5. Suggest next steps or actions

# User Message
{user_message}
```

### 7.3 Agent 协作协议

#### 7.3.1 跨部门任务流程（CEO 中心化调度模式）

```
用户： "我想上线一个新的会员功能，从产品设计到开发上线全流程"

Step 1: CEO Agent 接收并统一调度
  - 分析任务复杂度
  - 识别涉及的部门：产品部 → 研发部
  - 创建主任务并分配子任务

Step 2: CEO Agent 调度 CPO Agent
  - CEO Agent 将需求分析任务传递给 CPO Agent
  - CPO Agent 生成需求文档
  - CPO Agent 将结果返回给 CEO Agent

Step 3: CEO Agent 调度 CTO Agent
  - CEO Agent 将技术评估任务传递给 CTO Agent
  - CTO Agent 分析技术可行性和工时估算
  - CTO Agent 将结果返回给 CEO Agent

Step 4: CEO Agent 整合并汇报
  - 向用户汇报完整方案（需求 + 排期 + 资源）
  - 等待用户批准

Step 5: 任务执行阶段
  - CEO Agent 统一协调各部门执行
  - 定期向用户汇报进度

Step 6: 任务完成
  - CEO Agent 收集各部门完成情况
  - 生成项目总结报告
```

> **设计说明：** 采用 CEO 中心化调度模式，所有跨部门任务由 CEO Agent 统一协调，避免 Agent 之间直接通信的复杂性。

#### 7.3.2 Agent 会议机制

**每日站会（9:00 AM 自动触发）：**
```
参会：所有部门 Agent + 用户（可选）
时长：<10 分钟
流程：
  1. CEO Agent 主持
  2. 各部门 Agent 依次汇报：
     - 昨日完成
     - 今日计划
     - 需要协助的事项
  3. CEO Agent 总结和分配今日优先事项
  4. 用户补充或调整（如参与）
```

**项目复盘会（项目结束后触发）：**
```
参会：相关项目的所有部门 Agent + 用户
流程：
  1. 项目负责人汇报项目成果
  2. 各部门分享经验教训
  3. 讨论改进建议
  4. 归档复盘文档
```

### 7.4 Agent 技能注册机制

```python
# 技能定义示例
skill_registry = {
    "invoice_ocr": {
        "name": "发票 OCR",
        "description": "识别发票图片并提取关键信息（金额、日期、商家等）",
        "department": "finance",
        "input_schema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string", "format": "uri"},
                "invoice_type": {"type": "string", "enum": ["增值税专用", "增值税普通", "电子发票"]}
            }
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "date": {"type": "string", "format": "date"},
                "merchant": {"type": "string"},
                "tax_amount": {"type": "number"}
            }
        },
        "implementation": "skills.finance.invoice_ocr.execute",
        "tools_required": ["vision_api", "document_parser"]
    }
}
```

---

## 8. 数据设计

### 8.1 核心数据表

#### 8.1.1 公司配置

```sql
-- 公司表（MVP 预设单一公司，无需用户系统）
CREATE TABLE companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL DEFAULT '我的公司',
    industry VARCHAR(100),
    description TEXT,
    logo_url TEXT,
    settings JSONB DEFAULT '{}',
    llm_config JSONB DEFAULT '{"api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-plus"}', -- 默认 LLM 配置
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 初始化默认公司
INSERT INTO companies (id, name, industry) VALUES 
  ('00000000-0000-0000-0000-000000000001', '我的公司', '科技');
```

#### 8.1.2 部门与 Agent

```sql
-- 部门表
CREATE TABLE departments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES companies(id),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) NOT NULL, -- 'ceo', 'finance', 'marketing', etc.
    description TEXT,
    icon_url TEXT,
    config JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, code)
);

-- Agent 配置表
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    department_id UUID REFERENCES departments(id),
    name VARCHAR(100) NOT NULL,
    codename VARCHAR(50) NOT NULL,
    personality_traits JSONB, -- {"traits": ["冷静", "战略思维"], "style": "沉稳简洁"}
    avatar_config JSONB, -- {"type": "hologram", "color": "#00f0ff", "shape": "human"}
    model_config JSONB, -- {"api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1", "api_key": "user_configured", "model": "qwen-plus", "temperature": 0.7, "max_tokens": 2000}
    skills JSONB DEFAULT '[]', -- ["invoice_ocr", "financial_analysis"]
    memory_config JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 8.1.3 任务系统

```sql
-- 任务表
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES companies(id),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'in_progress', 'review', 'completed', 'cancelled'
    priority VARCHAR(20) DEFAULT 'p2', -- 'p0', 'p1', 'p2', 'p3'
    assignee_type VARCHAR(50), -- 'agent', 'department'
    assignee_id UUID, -- 可以是 agent_id, department_id
    parent_task_id UUID REFERENCES tasks(id),
    due_date TIMESTAMP,
    estimated_hours DECIMAL(10,2),
    actual_hours DECIMAL(10,2),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- 任务评论表
CREATE TABLE task_comments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES tasks(id),
    author_type VARCHAR(50) NOT NULL, -- 'user' or 'agent'
    agent_id UUID REFERENCES agents(id),
    content TEXT NOT NULL,
    attachments JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 任务子任务表
CREATE TABLE subtasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parent_task_id UUID REFERENCES tasks(id),
    title VARCHAR(255) NOT NULL,
    status BOOLEAN DEFAULT false, -- false=incomplete, true=complete
    assignee_id UUID,
    due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);
```

#### 8.1.4 消息系统

```sql
-- 聊天消息表（通知融入对话消息，无独立通知系统）
CREATE TABLE chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES companies(id),
    sender_type VARCHAR(50) NOT NULL, -- 'user' or 'agent' or 'system'
    agent_id UUID REFERENCES agents(id), -- 如果是 Agent 发送
    department_id UUID REFERENCES departments(id),
    content TEXT NOT NULL,
    message_type VARCHAR(50) DEFAULT 'text', -- 'text', 'file', 'image', 'system', 'notification'
    attachments JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}', -- 可包含通知类型、任务关联等
    is_read BOOLEAN DEFAULT false, -- 用于通知类消息
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 消息索引
CREATE INDEX chat_messages_company_idx ON chat_messages(company_id);
CREATE INDEX chat_messages_department_idx ON chat_messages(department_id);
CREATE INDEX chat_messages_created_at_idx ON chat_messages(created_at);
```

#### 8.1.5 Agent 记忆

```sql
-- 长期记忆表（使用 pgvector 存储向量）
CREATE TABLE agent_memories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID REFERENCES agents(id),
    company_id UUID REFERENCES companies(id),
    memory_type VARCHAR(50) NOT NULL, -- 'fact', 'event', 'preference', 'project', 'decision'
    category VARCHAR(100), -- 'finance', 'product', 'customer', etc.
    content TEXT NOT NULL,
    embedding VECTOR(1536), -- 使用 pgvector 扩展，OpenAI embedding 维度
    importance DECIMAL(3,2) DEFAULT 0.5, -- 0-1，重要性评分
    access_count INTEGER DEFAULT 0,
    last_accessed_at TIMESTAMP,
    expires_at TIMESTAMP, -- 可选，过期时间
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- pgvector 向量索引（需要先启用 pgvector 扩展：CREATE EXTENSION vector;）
CREATE INDEX agent_memories_embedding_idx 
ON agent_memories 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- 其他索引
CREATE INDEX agent_memories_agent_idx ON agent_memories(agent_id);
CREATE INDEX agent_memories_type_idx ON agent_memories(memory_type);
```

### 8.2 数据流转图

```
用户操作 → Vue 前端 → FastAPI → 
         ↓
    ┌────┴────┐
    │ 业务逻辑 │
    └────┬────┘
         ↓
    ┌────┴────┬────────────┐
    │         │            │
PostgreSQL  Redis       MinIO
(含pgvector) (缓存/消息)  (文件存储)
```

---

## 9. MVP 范围

### 9.1 MVP 目标

**核心目标：** 验证"一人公司"概念的核心价值，本地开发验证

**成功标准：**
- 完整的本地开发环境可运行
- 3 个核心 Agent 具备基础对话能力
- 任务系统完整可用
- 用户可自配置 LLM API

### 9.2 MVP 功能清单

#### P0（必须有）

| 模块 | 功能 | 说明 |
|------|------|------|
| **主界面** | 仪表盘 + 3 个部门卡片 | CEO、财务、研发，数据为真实聚合 |
| **聊天面板** | 全局 + 部门双入口 | 支持 @Agent，非流式完整响应 |
| **任务系统** | 完整任务管理 | 创建/分配/子任务/评论/完整生命周期 |
| **CEO Agent** | 晨间简报、任务协调 | CEO 中心化跨部门调度 |
| **财务 Agent** | 纯对话咨询 | 财务建议和分析，不做记账/发票OCR |
| **研发 Agent** | 纯对话咨询 | 技术建议和方案评估，不做看板/进度跟踪 |
| **LLM 配置** | 用户可配置 | API Base URL + Key，按部门独立配置 |
| **记忆系统** | 上下文管理 | 最近 10 轮完整保留 + 更早对话摘要压缩 |

#### P1（应该有）

| 模块 | 功能 | 说明 |
|------|------|------|
| **部门详情** | 各部门专属页面 | 基础功能和数据展示 |
| **数据报表** | 简易日报/周报 | 自动生成文本报告 |
| **移动端适配** | 响应式布局 | 支持平板和手机 |
| **长期记忆** | 向量检索 | pgvector 集成，重要事件固化 |
| **i18n 预埋** | 国际化框架 | 中文为主，预埋多语言支持 |

#### P2（可以有，MVP 之后）

| 模块 | 功能 | 说明 |
|------|------|------|
| **更多部门** | 市场、产品、客服、数据 | 扩展至 8 个部门 |
| **跨部门协作** | 多 Agent 协同任务 | 复杂工作流 |
| **技能市场** | 第三方技能安装 | 可扩展的技能系统 |
| **第三方集成** | Slack、GitHub 等 | 外部工具连接 |
| **流式输出** | WebSocket streaming | 根据用户反馈考虑添加 |
| **线上部署** | Docker + 云部署 | 生产环境部署 |

### 9.3 MVP 不做的事情

- ❌ 用户注册/登录系统
- ❌ 多租户数据隔离
- ❌ 3D 效果和 Three.js
- ❌ 流式输出（WebSocket streaming）
- ❌ 语音交互
- ❌ 多人协作
- ❌ 线上部署
- ❌ 付费系统（MVP 完全免费）
- ❌ 独立通知系统（通知融入对话）
- ❌ 第三方 API 集成（银行、广告平台等）
- ❌ 发票 OCR 和结构化记账
- ❌ 任务看板和 GitHub 集成
- ❌ 移动端原生 App

---

## 10. 迭代规划

### 10.1 版本路线图

```
v0.1 - Alpha (本地开发验证)
├── 核心架构搭建 (FastAPI + Vue 3)
├── 基础 UI 框架 (赛博风主题)
├── CEO Agent 对话能力
├── LLM 配置系统 (OpenAI 兼容格式)
└── 基础任务系统

v0.2 - Alpha+ (功能完善)
├── 财务部 Agent (对话咨询)
├── 研发部 Agent (对话咨询)
├── 聊天面板完善 (全局 + 部门双入口)
└── 上下文记忆系统

v0.3 - Beta (功能扩展)
├── 更多部门 (市场、产品等)
├── 跨部门协作 (CEO 中心化调度)
├── 数据报表
└── 长期记忆 (pgvector 集成)

v1.0 - GA (正式发布)
├── 性能优化
├── 用户文档
├── 线上部署方案
└── 用户系统 (可选)

v1.1 - Post-Launch
├── 技能市场
├── 第三方集成
├── 流式输出 (可选)
└── 多语言支持
```

### 10.2 开发里程碑

#### Phase 1: 基础架构（4 周）
- Week 1-2: 后端框架 (FastAPI) + 数据库设计 (PostgreSQL + pgvector)
- Week 3-4: 前端框架 (Vue 3) + 主界面 UI (赛博风主题)

#### Phase 2: Agent 核心（4 周）
- Week 5-6: Agent 对话系统 + LLM 配置 (LangChain + OpenAI 兼容 API)
- Week 7-8: 记忆系统 + 上下文管理

#### Phase 3: 部门功能（4 周）
- Week 9-10: CEO 办公室 + 财务部 (对话咨询)
- Week 11-12: 研发部 + 任务系统完善

#### Phase 4: 完善与测试（4 周）
- Week 13-14: 数据报表 + 响应式适配
- Week 15-16: 性能优化 + Bug 修复 + 本地测试

**总计：16 周（约 4 个月）**

---

## 11. 风险与挑战

### 11.1 技术风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| LLM 响应不稳定 | 高 | 中 | Prompt 优化 + Few-shot Learning + 回退机制 |
| Agent 幻觉 | 高 | 中 | RAG 检索增强 + 事实核查 + 回复末尾加免责声明 |
| pgvector 检索性能 | 中 | 低 | 索引优化 + 缓存策略 + 分页加载 |
| LLM API 费用不可控 | 中 | 中 | 用户自配 API Key + 分部门配置不同模型 |
| 多 Agent 协作复杂度 | 中 | 低 | CEO 中心化调度 + 超时机制 + 人工介入 |

### 11.2 产品风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| 赛博风过度，降低专业感 | 中 | 低 | CSS 实现简洁效果，避免过度动效 |
| Agent 人格不讨喜 | 中 | 中 | 角色迭代 + 用户反馈 + 可定制选项 |
| 学习曲线陡峭 | 中 | 低 | 简化 Onboarding + CEO Agent 引导 + 帮助中心 |
| 价值主张不清晰 | 中 | 低 | 明确定位 + 案例包装 + 用户故事营销 |

### 11.3 商业风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| MVP 验证周期过长 | 中 | 中 | 聚焦核心功能，快速迭代 |
| 巨头进入市场 | 高 | 低 | 快速占领细分市场 + 建立社区壁垒 |
| AI 成本过高 | 中 | 中 | 用户自配 API + 支持多模型选择 + 缓存优化 |
| 数据隐私担忧 | 中 | 中 | 本地部署优先 + 透明政策 + 加密存储 |

---

## 12. 成功指标

### 12.1 MVP 阶段指标

| 指标 | 目标值 | 计算方式 |
|------|--------|----------|
| **本地环境可运行** | 100% | 完整功能可本地启动和使用 |
| **Agent 对话成功率** | >95% | 成功返回响应的对话数 / 总对话数 |
| **任务完成率** | >80% | 完成任务数 / 创建任务总数 |
| **响应时间** | <5s | Agent 返回完整响应的平均时间 |
| **内存占用** | <2GB | 本地运行时的内存使用 |

### 12.2 后续产品指标（线上部署后）

| 指标 | 目标值 | 计算方式 |
|------|--------|----------|
| **日活跃用户 (DAU)** | >100 | 每日登录并完成至少一次操作的用户数 |
| **周活跃率** | >40% | WAU/MAU |
| **次日留存率** | >50% | Day1 回访用户 / 新增用户 |
| **平均使用时长** | >10 分钟/天 | 日均 session 时长 |
| **Agent 对话轮次** | >10 轮/天/用户 | 日均对话消息数 |
| **NPS** | >30 | 推荐者比例 - 贬损者比例 |

### 12.3 技术指标

| 指标 | 目标值 | 计算方式 |
|------|--------|----------|
| **API 响应时间 (P95)** | <500ms | 95% 请求的响应时间（不含 LLM 调用） |
| **页面加载时间** | <3s | 首屏渲染时间 |
| **Agent 响应时间** | <10s | 用户发送消息到收到完整回复的时间 |
| **错误率** | <1% | 失败请求数 / 总请求数 |

---

## 附录

### 附录 A: 术语表

| 术语 | 定义 |
|------|------|
| Agent | 人工智能体，代表一个部门或多个功能的智能助手 |
| Skill | Agent 可以执行的特定能力或任务 |
| Memory | Agent 的记忆系统，包括长短期记忆 |
| Task | 用户分配给 Agent 的工作项 |
| Department | 公司的职能部门，如财务部、市场部等 |
| Dashboard | 主界面仪表盘，展示公司全局状态 |

### 附录 B: 参考文档

- [LangChain 官方文档](https://python.langchain.com/)
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [Vue 3 官方文档](https://vuejs.org/)
- [TailwindCSS 官方文档](https://tailwindcss.com/)
- [pgvector 文档](https://github.com/pgvector/pgvector)
- [阿里云百炼 API 文档](https://help.aliyun.com/document_detail/2712195.html)

### 附录 C: 变更记录

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|----------|------|
| v1.0 | 2026-03-22 | 初始版本 | 产品团队 |
| v1.1 | 2026-03-22 | 根据技术选型讨论更新：Vue 3、LangChain、pgvector、OpenAI 兼容 API、非流式响应、本地开发部署、CEO 中心化调度、简化 MVP 范围 | 产品团队 |

---

**文档结束**

*最后更新：2026-03-22*
