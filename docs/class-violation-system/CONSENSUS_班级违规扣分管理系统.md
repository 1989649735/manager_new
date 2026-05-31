# CONSENSUS — 班级违规扣分管理系统

> **阶段:** Align → 最终共识  
> **日期:** 2026-05-31  
> **版本:** 1.0.0  
> **状态:** 待确认

---

## 一、明确的需求描述

### 1.1 项目目标

构建一个基于 PyQt5 + PyQt-Fluent-Widgets 的桌面应用程序，用于管理单个班级的学生违规扣分信息。系统面向班委或班主任单一用户，提供违规扣分的登记、查询、统计、排名以及数据管理功能。

### 1.2 验收标准

| # | 验收项 | 标准 |
|---|--------|------|
| AC1 | 扣分记录 | 支持单个扣分（含备注选择、次数批量生成）和批量扣分 |
| AC2 | 记录查询 | 支持按学生、违规类型、时间段、备注组合条件查询，支持结果导出Excel |
| AC3 | 班级排名 | 按扣分降序排名，支持日期范围筛选，5秒自动刷新，支持导出Excel |
| AC4 | 统计分析 | 展示四项核心指标（总次数、总分、最高个人、最常见类型），支持手动刷新 |
| AC5 | 学生管理 | 单个/批量/Excel导入添加学生，列表展示，支持批量删除 |
| AC6 | 违规类型管理 | 单个/批量/Excel导入添加，批量修改分值，批量删除（关联检查） |
| AC7 | 备注管理 | 备注分类CRUD，备注内容CRUD，按分类筛选，扣分时支持多选/单选备注 |
| AC8 | 记录删除 | 勾选删除扣分记录，全选/取消全选，二次确认 |
| AC9 | 数据导出导入 | ZIP打包导出全部数据，从ZIP恢复导入 |
| AC10 | 系统设置 | 录入验证开关、窗口置顶开关、明亮/深色主题切换 |
| AC11 | 关于页面 | 系统信息、开发者信息、更新日志、声明 |
| AC12 | UI体验 | Fluent Design风格、侧边导航、双击联动查询、顶部滑入通知 |

---

## 二、技术实现方案

### 2.1 项目结构

```
g:\ppt\
├── main.py                      # 程序入口
├── requirements.txt             # 依赖清单
├── app/
│   ├── __init__.py
│   ├── config.py                # 全局配置（主题、路径等）
│   ├── database.py              # SQLite 数据库初始化与连接
│   ├── models.py                # 数据模型（DAO层）
│   ├── signals.py               # 全局信号（页面联动）
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py       # 主窗口（导航框架）
│   │   ├── navigation.py        # 侧边导航栏
│   │   ├── styles.py            # QSS样式表（明亮/深色）
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── deduction_page.py       # 2.1 扣分记录
│   │   │   ├── query_page.py           # 2.2 记录查询
│   │   │   ├── ranking_page.py         # 2.3 班级排名
│   │   │   ├── statistics_page.py      # 2.4 统计分析
│   │   │   ├── student_page.py         # 3.1 学生管理
│   │   │   ├── violation_type_page.py  # 3.2 违规类型管理
│   │   │   ├── record_delete_page.py   # 3.4 记录删除
│   │   │   ├── data_export_page.py     # 3.5 数据导出/导入
│   │   │   ├── settings_page.py        # 3.6 系统设置
│   │   │   └── about_page.py           # 3.7 关于
│   │   └── widgets/
│   │       ├── __init__.py
│   │       ├── note_selector.py         # 备注选择对话框
│   │       ├── note_manager.py          # 备注管理对话框
│   │       ├── batch_deduction.py       # 批量扣分对话框
│   │       ├── batch_add_student.py     # 批量添加学生对话框
│   │       ├── batch_add_violation.py   # 批量添加违规类型对话框
│   │       └── validation_dialog.py     # 录入验证对话框
│   └── utils/
│       ├── __init__.py
│       ├── excel_handler.py     # Excel读写工具
│       ├── zip_handler.py       # ZIP打包/解包
│       └── notifications.py     # 顶部滑入通知组件
└── docs/
    └── class-violation-system/
        ├── ALIGNMENT_班级违规扣分管理系统.md
        ├── CONSENSUS_班级违规扣分管理系统.md
        ├── DESIGN_班级违规扣分管理系统.md
        └── TASK_班级违规扣分管理系统.md
```

### 2.2 架构模式: MVC-Lite

```
┌────────────────────────────────────────────────────┐
│                   UI Layer (PyQt5)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │ Navigation│  │  Pages   │  │     Widgets       │ │
│  └─────┬────┘  └────┬─────┘  └───────┬──────────┘ │
│        │            │                │             │
├────────┼────────────┼────────────────┼─────────────┤
│        ▼            ▼                ▼             │
│              Signal Bus (PyQt signals)              │
│        │            │                │             │
├────────┼────────────┼────────────────┼─────────────┤
│        ▼            ▼                ▼             │
│              Models Layer (DAO)                     │
│  ┌────────────────────────────────────────────┐    │
│  │   StudentDAO  ViolationTypeDAO  RecordDAO  │    │
│  │   NoteDAO     NoteCategoryDAO              │    │
│  └───────────────────┬────────────────────────┘    │
│                      │                             │
├──────────────────────┼─────────────────────────────┤
│                      ▼                             │
│              SQLite Database                        │
└────────────────────────────────────────────────────┘
```

### 2.3 核心设计决策

| 决策点 | 选择 | 理由 |
|--------|------|------|
| 架构 | 三层架构（UI → Models → DB） | 简单清晰，适合单机应用 |
| 页面切换 | QStackedWidget | PyQt-Fluent-Widgets 的 NavigationInterface 原生支持 |
| 主题 | qfluentwidgets 内置主题引擎 | `setThemeColor()` 实时切换 |
| 通知 | 自定义 InfoBar 组件 | 顶部滑入，非阻塞 |
| 信号 | PyQt Signal/Slot | 页面间数据联动（如双击跳转） |
| 表格分页 | qfluentwidgets TableWidget | 高性能，支持排序和选择 |

---

## 三、数据库设计

### 3.1 ER图

```
┌──────────┐       ┌─────────────────┐       ┌──────────────┐
│  Student │       │ ViolationType   │       │ NoteCategory │
├──────────┤       ├─────────────────┤       ├──────────────┤
│ id (PK)  │       │ id (PK)         │◄──────│ id (PK)      │
│ name     │       │ name            │       │ name         │
│ created  │       │ points          │       │ violation_type│
└────┬─────┘       └───────┬─────────┘       └──────┬───────┘
     │                     │                        │
     │    ┌────────────────┼────────────────┐       │
     │    │                │                │       │
     ▼    │                ▼                │       ▼
┌──────────────┐                    ┌───────────┐
│   Record     │                    │   Note    │
├──────────────┤                    ├───────────┤
│ id (PK)      │                    │ id (PK)   │
│ student_id ──┼── FK               │ category  │
│ violation_id─┼── FK               │ content   │
│ points       │                    │ v_type_id─┼── FK
│ note (TEXT)  │                    └───────────┘
│ record_date  │
│ created_at   │
└──────────────┘
```

### 3.2 建表SQL

```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE violation_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    points INTEGER NOT NULL CHECK(points >= 1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE note_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    violation_type_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE CASCADE
);

CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    violation_type_id INTEGER NOT NULL,
    category_id INTEGER,
    content TEXT NOT NULL,
    FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES note_categories(id) ON DELETE SET NULL
);

CREATE TABLE records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    violation_type_id INTEGER NOT NULL,
    points INTEGER NOT NULL,
    note TEXT DEFAULT '',
    record_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE RESTRICT
);
```

---

## 四、任务边界限制

### 4.1 在范围内
- 所有需求文档 v4.1.0 中描述的11个功能模块
- 本地SQLite数据持久化
- Fluent Design UI（基于 qfluentwidgets）
- Excel导入导出、ZIP备份恢复
- PyInstaller打包分发

### 4.2 不在范围内
- 网络同步、云存储
- 多用户权限
- 移动端/Web端
- 数据加密
- 自动更新

### 4.3 约束条件
- Python 3.13+ 兼容
- 仅支持 Windows 平台打包（开发可在其他平台）
- 数据文件存储在 `%APPDATA%/ClassViolationSystem/`

---

## 五、确认清单

| # | 确认项 | 状态 |
|---|--------|------|
| 1 | 技术栈: PyQt5 + qfluentwidgets + SQLite | ✅ |
| 2 | 全功能开发（11个模块） | ✅ |
| 3 | Git分支策略（每模块独立分支） | ✅ |
| 4 | 项目结构（app/ui/models分层） | ✅ |
| 5 | 数据库设计（5张表） | ✅ |
| 6 | 无网络/多用户需求 | ✅ |

---

## 六、下一步

> ⏭️ 进入 **阶段2: Architect** — 详细系统架构设计
