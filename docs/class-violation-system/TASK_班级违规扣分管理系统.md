# TASK — 班级违规扣分管理系统

> **阶段:** Atomize (原子化任务拆分)  
> **日期:** 2026-05-31  
> **版本:** 1.0.0

---

## 一、任务依赖图

```mermaid
graph TD
    T0["T0: feat/ui-framework<br/>基础UI框架 + 数据库"]
    T1["T1: feat/violation-type<br/>违规类型 + 备注管理"]
    T2["T2: feat/student-management<br/>学生管理"]
    T3["T3: feat/deduction-record<br/>扣分记录"]
    T4["T4: feat/record-query<br/>记录查询"]
    T5["T5: feat/class-ranking<br/>班级排名"]
    T6["T6: feat/statistics<br/>统计分析"]
    T7["T7: feat/record-deletion<br/>记录删除"]
    T8["T8: feat/data-export-import<br/>数据导出导入"]
    T9["T9: feat/system-settings<br/>系统设置 + 关于"]
    
    T0 --> T1
    T0 --> T2
    T1 --> T3
    T2 --> T3
    T3 --> T4
    T3 --> T5
    T3 --> T6
    T3 --> T7
    T0 --> T8
    T3 --> T8
    T0 --> T9
```

---

## 二、原子任务清单

### T0: 基础UI框架 + 数据库层

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/ui-framework` |
| **优先级** | ⭐ 最高（所有任务的前置依赖） |
| **预估复杂度** | 中等 |

**输入契约:**
- Python 3.13 + PyQt5 + qfluentwidgets 已安装
- Git 仓库已初始化
- 工作目录: `g:\ppt`

**输出契约:**
- `main.py` — 程序入口
- `requirements.txt` — 依赖清单
- `app/__init__.py`
- `app/config.py` — Config 单例（主题、验证开关、置顶、数据路径）
- `app/database.py` — Database 单例（建表、连接管理）
- `app/signals.py` — SignalBus 单例（navigate_to_query, data_changed）
- `app/ui/__init__.py`
- `app/ui/main_window.py` — 主窗口（FluentWindow + 10个导航项 + 主题切换按钮）
- `app/utils/__init__.py`

**验收标准:**
- 程序启动后显示 FluentWindow 主窗口
- 侧边导航栏显示10个功能入口（上方4个常用 + 下方6个管理）
- 导航栏底部有主题切换按钮，点击可在明亮/深色之间切换
- 点击导航项可切换空白占位页面
- 数据库文件自动创建在 `data/` 目录
- 5张表正确创建
- 窗口标题: "班级违规扣分管理系统"

**依赖关系:** 无前置依赖，T1-T9 均依赖此任务

---

### T1: 违规类型管理 + 备注管理

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/violation-type` |
| **优先级** | ⭐ 高（扣分记录的前置依赖） |
| **预估复杂度** | 高 |

**输入契约:**
- T0 已完成（数据库、Config、SignalBus 可用）
- ViolationTypeDAO、NoteCategoryDAO、NoteDAO 需在本分支新增

**实现文件:**
- `app/models.py` — 新增 ViolationTypeDAO, NoteCategoryDAO, NoteDAO
- `app/ui/pages/violation_type_page.py` — 违规类型管理页面
- `app/ui/widgets/note_manager.py` — 备注管理对话框
- `app/ui/widgets/note_selector.py` — 备注选择对话框（供 扣分记录 使用）

**具体子任务:**

1. **ViolationTypeDAO 实现:**
   - `get_all()`, `get_by_id()`, `add(name, points)`, `update_points(id, points)`, `delete(id)`, `batch_delete(ids)`, `has_records(id)`

2. **NoteCategoryDAO 实现:**
   - `get_by_violation_type(vt_id)`, `add(vt_id, name)`, `delete(id)`

3. **NoteDAO 实现:**
   - `get_by_violation_type(vt_id)`, `get_by_category(cat_id)`, `add(vt_id, cat_id, content)`, `delete(id)`, `batch_add(vt_id, cat_id, contents)`

4. **违规类型管理页面:**
   - 单个添加：输入名称 + 扣分值 → 添加
   - 批量添加：文本框（名称,分值 每行一个）
   - Excel导入 + 模板导出
   - 表格列表（选择框、名称、扣分值、操作按钮）
   - 批量修改分值
   - 批量删除（关联检查 + 二次确认）
   - "备注管理"按钮 → 打开备注管理对话框

5. **备注管理对话框:**
   - 左侧分类列表（显示该违规类型的所有分类 + 添加/删除分类）
   - 右侧备注列表（按分类筛选 + 多行批量添加 + 删除）
   - 分类筛选交互

6. **备注选择对话框:**
   - 按分类展示备注
   - 有分类备注：单选
   - 无分类备注：多选
   - 确定后返回选中的备注文本

**验收标准:**
- AC6: 违规类型管理全部功能可用
- AC7: 备注管理全部功能可用
- 备注选择对话框可供 扣分记录 模块直接调用

**依赖关系:** 依赖 T0；被 T3 依赖

---

### T2: 学生管理

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/student-management` |
| **优先级** | ⭐ 高（扣分记录的前置依赖） |
| **预估复杂度** | 中等 |

**输入契约:**
- T0 已完成

**实现文件:**
- `app/models.py` — 新增 StudentDAO
- `app/ui/pages/student_page.py` — 学生管理页面
- `app/ui/widgets/batch_add_student.py` — 批量添加对话框（复用批量添加模式）
- `app/utils/excel_handler.py` — ExcelHandler.import_students / export_students_template

**具体子任务:**

1. **StudentDAO 实现:**
   - `get_all()`, `get_by_id()`, `add(name)`, `batch_add(names)`, `delete(id)`, `batch_delete(ids)`, `get_total_points(student_id, start_date, end_date)`

2. **学生管理页面:**
   - 单个添加：输入姓名 → 添加
   - 批量添加：文本框（每行一个姓名）
   - Excel导入 + 模板导出
   - 表格列表（选择框、姓名、总扣分）
   - 全选/取消全选
   - 批量删除（二次确认）

3. **ExcelHandler 基础:**
   - `export_students_template()` — 生成模板
   - `import_students()` — 解析导入

**验收标准:**
- AC5: 学生管理全部功能可用
- Excel模板格式正确
- Excel导入能正确识别学生姓名

**依赖关系:** 依赖 T0；被 T3 依赖

---

### T3: 扣分记录

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/deduction-record` |
| **优先级** | ⭐ 最高（核心功能） |
| **预估复杂度** | 高 |

**输入契约:**
- T0、T1、T2 已完成（学生列表、违规类型列表、备注选择器 可用）

**实现文件:**
- `app/models.py` — 新增 RecordDAO
- `app/ui/pages/deduction_page.py` — 扣分记录页面
- `app/ui/widgets/batch_deduction.py` — 批量扣分对话框
- `app/ui/widgets/validation_dialog.py` — 录入验证对话框
- `app/utils/notifications.py` — InfoBar 通知封装

**具体子任务:**

1. **RecordDAO 实现:**
   - `get_all()`, `get_by_id()`, `add(student_id, vt_id, points, note, date)`, `batch_add(records)`, `delete(id)`, `batch_delete(ids)`, `query(**filters)`, `get_ranking(start, end)`, `get_statistics(start, end)`

2. **扣分记录页面 (单个扣分):**
   - 学生下拉选择
   - 违规类型下拉（选择后自动显示扣分值）
   - 次数设置（1-100）
   - 日期选择（日历弹窗，默认当天，未来日期警告）
   - 备注输入（必填，多行支持）
   - "选择备注"按钮 → 调用 NoteSelector
   - 录入验证（可选，表格形式确认 + 确认按钮）
   - "添加扣分"按钮（批量生成含次数）
   - 底部记录列表表格（ID、学生、违规类型、扣分值、备注）
   - 双击学生姓名 → 跳转查询页面

3. **批量扣分对话框:**
   - 违规类型选择
   - 学生多选列表（全选/取消全选）
   - 日期选择
   - 统一备注输入 + 备注选择
   - 确认批量生成

4. **录入验证对话框:**
   - 表格展示：学生、违规类型、扣分值、次数、日期、备注
   - 确认/取消按钮
   - 仅在 Config.enable_validation=True 时触发

5. **通知工具:**
   - `show_success(message)` — 顶部滑入绿色通知
   - `show_error(message)` — 顶部滑入红色通知
   - `show_warning(message)` — 顶部滑入黄色通知

**验收标准:**
- AC1: 单个扣分全流程可用
- 批量扣分可用
- 录入验证按配置生效
- 扣分记录列表正确显示
- 双击学生姓名能跳转到查询页面
- 添加成功后 data_changed 信号发出

**依赖关系:** 依赖 T0, T1, T2；被 T4, T5, T6, T7, T8 依赖

---

### T4: 记录查询

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/record-query` |
| **优先级** | 高 |
| **预估复杂度** | 中等 |

**输入契约:**
- T3 已完成（RecordDAO 可用，SignalBus 可用）

**实现文件:**
- `app/ui/pages/query_page.py` — 记录查询页面
- `app/utils/excel_handler.py` — 补充 ExcelHandler.export_records

**具体子任务:**

1. **查询页面:**
   - 按学生查询（下拉框）
   - 按违规类型查询（下拉框 + 可选备注子筛选）
   - 按时间段查询（起止日期日历选择）
   - 多条件联合查询
   - 查询结果表格（时间、学生、违规类型、扣分值、备注）
   - "导出查询结果"按钮 → Excel 导出
   - 双击学生姓名 → 自动搜索该学生（已在查询页则直接查询）

2. **跨页面联动:**
   - 监听 `SignalBus.navigate_to_query` 信号
   - 收到信号时自动选中学生并执行查询

**验收标准:**
- AC2: 单条件及多条件组合查询可用
- 查询结果可导出 Excel
- 跨页面联动跳转正常
- 切换违规类型时备注筛选自动更新

**依赖关系:** 依赖 T0, T3；无后续依赖

---

### T5: 班级排名

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/class-ranking` |
| **优先级** | 中等 |
| **预估复杂度** | 低 |

**输入契约:**
- T3 已完成（RecordDAO 可用）

**实现文件:**
- `app/ui/pages/ranking_page.py` — 班级排名页面
- `app/utils/excel_handler.py` — 补充 ExcelHandler.export_ranking

**具体子任务:**

1. **排名页面:**
   - 日期范围筛选（开始默认30天前，结束默认当天）
   - "查询"按钮
   - 排名表格（ID/名次、姓名、总扣分）降序排列
   - 每5秒自动刷新（QTimer）
   - 切换页面时启动定时器，离开时停止
   - "导出排名表"按钮 → Excel 导出
   - 双击学生姓名 → 跳转查询页面

2. **接收 data_changed 信号:**
   - 标记脏数据，下次定时刷新时更新

**验收标准:**
- AC3: 排名正确显示
- 日期范围筛选有效
- 5秒自动刷新正常
- Excel导出正常
- 双击跳转正常

**依赖关系:** 依赖 T0, T3；无后续依赖

---

### T6: 统计分析

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/statistics` |
| **优先级** | 中等 |
| **预估复杂度** | 低 |

**输入契约:**
- T3 已完成（RecordDAO 可用）

**实现文件:**
- `app/ui/pages/statistics_page.py` — 统计分析页面

**具体子任务:**

1. **统计页面:**
   - 四个 CardWidget 卡片展示：
     - 全班总违规次数
     - 全班总扣分值
     - 扣分最多的学生（姓名 + 分值）
     - 最常见的违规类型（名称 + 次数）
   - "刷新统计数据"按钮
   - 页面切换时自动刷新数据
   - 初次加载显示占位数据

2. **数据获取:**
   - `RecordDAO.get_statistics()` 返回四项指标

**验收标准:**
- AC4: 四项指标正确计算和显示
- 手动刷新按钮有效
- 卡片布局美观

**依赖关系:** 依赖 T0, T3；无后续依赖

---

### T7: 记录删除

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/record-deletion` |
| **优先级** | 中等 |
| **预估复杂度** | 低 |

**输入契约:**
- T3 已完成（RecordDAO 可用）

**实现文件:**
- `app/ui/pages/record_delete_page.py` — 记录删除页面

**具体子任务:**

1. **删除页面:**
   - 扣分记录全量列表表格（选择框、ID、学生、违规类型、扣分值、备注）
   - 全选/取消全选
   - "删除选中记录"按钮
   - 二次确认对话框（明确告知删除数量和不可恢复）
   - 删除后刷新列表 + 发出 data_changed 信号
   - 页面切换时自动刷新

**验收标准:**
- AC8: 选择删除功能可用
- 全选/取消全选正常
- 二次确认内容准确
- 删除后列表即时刷新

**依赖关系:** 依赖 T0, T3；无后续依赖

---

### T8: 数据导出与导入

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/data-export-import` |
| **优先级** | 中等 |
| **预估复杂度** | 中高 |

**输入契约:**
- T0, T3 已完成
- openpyxl 已安装

**实现文件:**
- `app/utils/excel_handler.py` — 完善 ExcelHandler（导出全部数据、导入全部数据）
- `app/utils/zip_handler.py` — ZIP打包/解包
- `app/ui/pages/data_export_page.py` — 数据导出导入页面

**具体子任务:**

1. **ExcelHandler 完善:**
   - `export_all_data(db, dirpath)` — 导出5个Sheet到一个Excel
   - `import_all_data(db, filepath)` — 从Excel导入全部数据

2. **ZipHandler:**
   - `export_to_zip(db, filepath)` — Excel → ZIP 打包
   - `import_from_zip(db, filepath)` — ZIP 解包 → Excel → 导入

3. **数据导出导入页面:**
   - "导出为压缩包"按钮 → 选择保存路径 → ZIP导出
   - "从压缩包导入"按钮 → 选择ZIP文件 → 导入 + 显示统计
   - "删除所有数据"按钮 → 二次确认 → 清空所有表 → 刷新
   - 操作结果显示通知

**验收标准:**
- AC9: ZIP导出正确，内含Excel文件数据结构完整
- ZIP导入后数据完整恢复
- 删除所有数据功能正常
- 导入后显示各类数据数量统计

**依赖关系:** 依赖 T0, T3；无后续依赖

---

### T9: 系统设置 + 关于

| 属性 | 内容 |
|------|------|
| **Git分支** | `feat/system-settings` |
| **优先级** | 低 |
| **预估复杂度** | 低 |

**输入契约:**
- T0 已完成（Config 可用）

**实现文件:**
- `app/ui/pages/settings_page.py` — 系统设置页面
- `app/ui/pages/about_page.py` — 关于页面

**具体子任务:**

1. **系统设置页面:**
   - "录入验证" SwitchButton（绑定 Config.enable_validation）
   - "窗口置顶" SwitchButton（绑定 Config.enable_topmost，即时生效）
   - 设置变更自动保存

2. **关于页面:**
   - 系统名称、版本号 v4.1.0
   - 适用范围
   - 开发者/维护人
   - 开发工具
   - 最后更新日期
   - 源码仓库链接
   - 更新日志
   - 备注/声明

**验收标准:**
- AC10: 录入验证和窗口置顶开关功能正常
- AC11: 关于页面信息完整
- 设置即时生效

**依赖关系:** 依赖 T0；无后续依赖

---

## 三、原子任务汇总

| 编号 | 分支名称 | 功能模块 | 复杂度 | 依赖 | 文件数 |
|------|---------|---------|--------|------|--------|
| T0 | feat/ui-framework | 基础框架 + DB | 中 | — | 7 |
| T1 | feat/violation-type | 违规类型 + 备注 | 高 | T0 | 5 |
| T2 | feat/student-management | 学生管理 | 中 | T0 | 4 |
| T3 | feat/deduction-record | 扣分记录 | 高 | T0,T1,T2 | 5 |
| T4 | feat/record-query | 记录查询 | 中 | T0,T3 | 2 |
| T5 | feat/class-ranking | 班级排名 | 低 | T0,T3 | 2 |
| T6 | feat/statistics | 统计分析 | 低 | T0,T3 | 1 |
| T7 | feat/record-deletion | 记录删除 | 低 | T0,T3 | 1 |
| T8 | feat/data-export-import | 数据导出导入 | 中高 | T0,T3 | 3 |
| T9 | feat/system-settings | 系统设置+关于 | 低 | T0 | 2 |

**总计: 10个分支，约32个文件**

---

## 四、执行顺序

```
第1轮 (并行): T0
第2轮 (并行): T1, T2
第3轮 (串行): T3 (依赖T1,T2)
第4轮 (并行): T4, T5, T6, T7, T8  (都依赖T3)
第5轮 (并行): T9
最后: main ← 合并所有分支
```

---

## 五、下一步

> ⏭️ 进入 **阶段4: Approve** — 审批确认
