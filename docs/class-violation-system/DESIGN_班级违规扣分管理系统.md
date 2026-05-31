# DESIGN — 班级违规扣分管理系统

> **阶段:** Architect (架构设计)  
> **日期:** 2026-05-31  
> **版本:** 1.0.0

---

## 一、整体架构图

```mermaid
graph TB
    subgraph 入口层
        MAIN[main.py<br/>程序入口/系统初始化]
    end

    subgraph UI层
        MW[MainWindow<br/>FluentWindow 主窗口]
        NAV[NavigationBar<br/>侧边导航栏]
        STACK[QStackedWidget<br/>页面容器]
        
        subgraph 页面模块
            P1[DeductionPage<br/>扣分记录]
            P2[QueryPage<br/>记录查询]
            P3[RankingPage<br/>班级排名]
            P4[StatisticsPage<br/>统计分析]
            P5[StudentPage<br/>学生管理]
            P6[ViolationTypePage<br/>违规类型]
            P7[RecordDeletePage<br/>记录删除]
            P8[DataExportPage<br/>数据导出]
            P9[SettingsPage<br/>系统设置]
            P10[AboutPage<br/>关于]
        end
        
        subgraph 弹窗组件
            W1[NoteSelector<br/>备注选择]
            W2[NoteManager<br/>备注管理]
            W3[BatchDeduction<br/>批量扣分]
            W4[ValidationDialog<br/>录入验证]
            W5[BatchAddDialog<br/>批量添加]
        end
    end

    subgraph 信号层
        SIG[SignalBus<br/>全局信号总线]
    end

    subgraph 数据层
        DB[(SQLite<br/>Database)]
        subgraph DAO
            D1[StudentDAO]
            D2[ViolationTypeDAO]
            D3[RecordDAO]
            D4[NoteDAO]
            D5[NoteCategoryDAO]
        end
    end

    subgraph 工具层
        U1[ExcelHandler<br/>Excel 读写]
        U2[ZipHandler<br/>ZIP 打包]
        U3[Config<br/>全局配置]
    end

    MAIN --> MW
    MW --> NAV
    MW --> STACK
    STACK --> P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 & P9 & P10
    P1 --> W1 & W3 & W4
    P5 --> W5
    P6 --> W2
    
    P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 & P9 --> SIG
    SIG --> P2
    
    P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 --> D1 & D2 & D3 & D4 & D5
    D1 & D2 & D3 & D4 & D5 --> DB
    
    P5 & P8 --> U1
    P8 --> U2
    MW & P9 --> U3
```

---

## 二、分层设计

### 2.1 入口层 (main.py)

```
职责: 初始化 QApplication、数据库、主窗口，启动事件循环
流程:
  1. 创建 QApplication
  2. 调用 Config.init() 初始化配置
  3. 调用 Database.init() 初始化数据库
  4. 创建 MainWindow 并显示
  5. 进入 app.exec_()
```

### 2.2 UI层 (app/ui/)

**MainWindow 设计:**
- 继承 `FluentWindow`（来自 qfluentwidgets）
- 内置侧边导航栏 `NavigationInterface`
- 两个导航分组：
  - `TOP`: 扣分记录、记录查询、班级排名、统计分析
  - `BOTTOM`: 学生管理、违规类型、记录删除、数据导出、系统设置、关于
- 底部：主题切换按钮
- 页面容器使用 `QStackedWidget`

**页面接口契约 (每个Page必须实现):**
```python
class BasePage(QWidget):
    """所有页面的基类"""
    def refresh_data(self):
        """页面切换时自动调用，刷新页面数据"""
        raise NotImplementedError
    
    def on_navigate_to_student(self, student_name: str):
        """响应双击学生姓名的跳转（仅查询页面需要重写）"""
        pass
```

### 2.3 信号层 (app/signals.py)

```python
class SignalBus(QObject):
    """全局单例信号总线"""
    navigate_to_query = Signal(str)  # 参数: student_name
    data_changed = Signal()           # 数据变更通知
```

**信号流向:**
```
扣分页面 (双击学生) ──→ navigate_to_query("张三") ──→ 查询页面 (自动搜索)
扣分页面 (添加记录) ──→ data_changed() ──→ 排名/统计页面 (标记脏数据)
```

### 2.4 数据层 (app/models.py)

每个DAO类实现统一接口:
```python
class BaseDAO:
    @staticmethod
    def get_all() -> list
    @staticmethod  
    def get_by_id(id: int) -> dict | None
    @staticmethod
    def add(**kwargs) -> int        # 返回新ID
    @staticmethod
    def update(id: int, **kwargs) -> bool
    @staticmethod
    def delete(id: int) -> bool
    @staticmethod
    def count() -> int
```

---

## 三、模块依赖关系图

```mermaid
graph LR
    subgraph 基础设施
        DB[(database.py)]
        MOD[models.py]
        SIG[signals.py]
        CFG[config.py]
    end

    subgraph 工具
        EXCEL[excel_handler.py]
        ZIP[zip_handler.py]
    end

    subgraph 页面
        direction LR
        PAGE1[deduction_page] --> |依赖| MOD & SIG & EXCEL
        PAGE2[query_page] --> |依赖| MOD & SIG & EXCEL
        PAGE3[ranking_page] --> |依赖| MOD & SIG & EXCEL
        PAGE4[statistics_page] --> |依赖| MOD & SIG
        PAGE5[student_page] --> |依赖| MOD & SIG & EXCEL
        PAGE6[violation_type_page] --> |依赖| MOD & SIG
        PAGE7[record_delete_page] --> |依赖| MOD & SIG
        PAGE8[data_export_page] --> |依赖| MOD & EXCEL & ZIP
        PAGE9[settings_page] --> |依赖| CFG
        PAGE10[about_page] --> |无依赖|
    end

    MOD --> DB
    CFG --> DB
```

---

## 四、接口契约定义

### 4.1 Database (database.py)

```python
class Database:
    _instance = None  # 单例
    
    @classmethod
    def get_instance(cls) -> 'Database':
        """获取单例实例"""
    
    @property
    def connection(self) -> sqlite3.Connection:
        """获取数据库连接（自动创建）"""
    
    def init_tables(self):
        """首次运行时创建所有表"""
    
    def close(self):
        """关闭数据库连接"""
```

**数据存储路径:**
- 开发模式: `g:\ppt\data\class_violation.db`
- 发布模式: `%APPDATA%\ClassViolationSystem\class_violation.db`

### 4.2 ExcelHandler (excel_handler.py)

```python
class ExcelHandler:
    @staticmethod
    def export_students_template(filepath: str):
        """导出学生导入模板"""
    
    @staticmethod
    def import_students(filepath: str) -> list[str]:
        """从Excel导入学生名单，返回姓名列表"""
    
    @staticmethod
    def export_violation_template(filepath: str):
        """导出违规类型导入模板"""
    
    @staticmethod
    def import_violation_types(filepath: str) -> list[tuple]:
        """从Excel导入违规类型，返回[(name, points), ...]"""
    
    @staticmethod
    def export_records(records: list[dict], filepath: str):
        """导出查询结果为Excel"""
    
    @staticmethod
    def export_ranking(ranking: list[dict], filepath: str):
        """导出排名为Excel"""
    
    @staticmethod
    def export_all_data(db: Database, filepath: str):
        """导出全部数据为Excel文件（多Sheet）"""
    
    @staticmethod
    def import_all_data(db: Database, filepath: str) -> dict:
        """从Excel导入全部数据，返回统计信息"""
```

### 4.3 ZipHandler (zip_handler.py)

```python
class ZipHandler:
    @staticmethod
    def export_to_zip(db: Database, filepath: str):
        """将所有数据导出为ZIP文件"""
    
    @staticmethod
    def import_from_zip(db: Database, filepath: str) -> dict:
        """从ZIP文件导入数据，返回 {table: count}"""
```

### 4.4 Config (config.py)

```python
class Config:
    # 持久化配置
    enable_validation: bool = False    # 录入验证开关
    enable_topmost: bool = False       # 窗口置顶
    theme: str = "light"              # light / dark
    
    @classmethod
    def load(cls):
        """从文件加载配置"""
    
    @classmethod
    def save(cls):
        """保存配置到文件"""
    
    @classmethod
    def get_db_path(cls) -> str:
        """获取数据库文件路径"""
    
    @classmethod
    def get_appdata_dir(cls) -> str:
        """获取AppData目录"""
```

---

## 五、数据流向图

### 5.1 扣分记录数据流

```mermaid
sequenceDiagram
    participant U as 用户
    participant DP as DeductionPage
    participant SD as StudentDAO
    participant VD as ViolationTypeDAO
    participant RD as RecordDAO
    participant S as SignalBus

    U->>DP: 打开页面
    DP->>SD: get_all()
    SD-->>DP: 学生列表
    DP->>VD: get_all()
    VD-->>DP: 违规类型列表
    
    U->>DP: 选择学生 + 违规类型 + 填写备注
    U->>DP: 点击"添加扣分"
    
    alt 启用验证
        DP->>U: 弹出确认对话框
        U->>DP: 确认
    end
    
    DP->>RD: add(student_id, violation_type_id, points, note, date)
    RD-->>DP: 成功
    DP->>S: emit data_changed()
    DP->>DP: 刷新记录列表
    DP->>U: InfoBar通知"添加成功"
```

### 5.2 跨页面联动数据流

```mermaid
sequenceDiagram
    participant P1 as 扣分页面
    participant S as SignalBus
    participant MW as MainWindow
    participant P2 as 查询页面

    P1->>S: navigate_to_query.emit("张三")
    S->>MW: 接收信号
    MW->>MW: 切换到查询页面
    MW->>P2: on_navigate_to_student("张三")
    P2->>P2: 选中"张三"+执行查询
    P2->>P2: 显示查询结果
```

---

## 六、异常处理策略

| 异常类型 | 处理方式 | 用户提示 |
|---------|---------|---------|
| 数据库连接失败 | 重试3次，失败则退出 | "数据库初始化失败，请检查磁盘空间和权限" |
| SQL执行错误 | 回滚事务，记录日志 | "操作失败，请重试" |
| Excel文件格式错误 | 解析前验证表头 | "文件格式不正确，请使用模板文件" |
| 文件读写权限不足 | 提示用户更换路径 | "无法访问指定路径，请选择其他位置" |
| 删除被关联记录 | 阻止删除，提示原因 | "该违规类型已被扣分记录引用，无法删除" |
| 输入验证失败 | 字段标红 + 禁用提交 | "请输入有效的[字段名]" |

**全局异常处理:**
```python
# main.py 顶层异常捕获
try:
    app.exec_()
except Exception as e:
    logging.critical(f"Unhandled exception: {e}", exc_info=True)
    QMessageBox.critical(None, "系统错误", f"发生未知错误:\n{str(e)}")
```

---

## 七、UI组件映射（需求 → qfluentwidgets组件）

| 需求中的UI元素 | qfluentwidgets 组件 |
|---------------|-------------------|
| 侧边导航栏 | `NavigationInterface` + `NavigationItemPosition` |
| 主窗口 | `FluentWindow` |
| 表格 | `TableView` / `TableWidget` |
| 下拉选择 | `ComboBox` |
| 文本输入 | `LineEdit` / `TextEdit` |
| 开关按钮 | `SwitchButton` |
| 普通按钮 | `PrimaryPushButton` / `PushButton` |
| 日期选择 | `CalendarPicker` / `DatePicker` |
| 确认对话框 | `MessageBox` / `Dialog` |
| 通知提示 | `InfoBar` |
| 多选框 | `CheckBox` |
| 信息卡片 | `CardWidget` |
| 分组框 | `GroupBox` / `SimpleCardWidget` |
| 主题切换 | `setTheme(Theme.DARK)` / `setTheme(Theme.LIGHT)` |
| 图标 | `FluentIcon` |

---

## 八、界面布局设计

### 8.1 主窗口布局

```
┌──────────────────────────────────────────────────────────┐
│  [FluentTitleBar]                                ─ □ ✕  │
├──────────┬───────────────────────────────────────────────┤
│          │                                               │
│  ⚡ 扣分记录 │         ┌─────────────────────────────┐    │
│  🔍 记录查询 │         │                             │    │
│  🏆 班级排名 │         │     当前页面内容区域           │    │
│  📊 统计分析 │         │     (QStackedWidget)         │    │
│          │         │                             │    │
│ ─────────│         └─────────────────────────────┘    │
│          │                                               │
│  👥 学生管理 │                                               │
│  ⚠ 违规类型 │                                               │
│  🗑 记录删除 │                                               │
│  📦 数据导出 │                                               │
│  ⚙ 系统设置 │                                               │
│  ℹ 关于   │                                               │
│          │                                               │
│  [☀/🌙]   │                                               │
├──────────┴───────────────────────────────────────────────┤
│  [状态栏: 就绪]                                           │
└──────────────────────────────────────────────────────────┘
```

### 8.2 扣分记录页面布局

```
┌─────────────────────────────────────────────────────────┐
│  扣分记录                                    [批量扣分]  │
├─────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌────┐ ┌──────────┐        │
│  │ 选择学生  │ │ 违规类型  │ │次数│ │ 记录日期  │        │
│  │ [下拉框]  │ │ [下拉框]  │ │[1] │ │[日历选择] │        │
│  └──────────┘ └──────────┘ └────┘ └──────────┘        │
│  扣分值: [自动显示]                                      │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 备注 (必填):                                       │  │
│  │ [多行文本框                          ] [选择备注] │  │
│  └──────────────────────────────────────────────────┘  │
│                          [添加扣分]                      │
├─────────────────────────────────────────────────────────┤
│  扣分记录列表:                                           │
│  ┌────┬────────┬──────────┬──────┬──────────────────┐  │
│  │ ID │ 学生   │ 违规类型  │ 扣分 │ 备注             │  │
│  ├────┼────────┼──────────┼──────┼──────────────────┤  │
│  │ 1  │ 张三   │ 迟到     │ 1   │ 上午第一节课     │  │
│  │ 2  │ 李四   │ 未交作业  │ 2   │                  │  │
│  └────┴────────┴──────────┴──────┴──────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 九、状态管理设计

```
┌──────────────────────────────────────────┐
│              Config (文件持久化)           │
│  theme, enable_validation, enable_topmost │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│           SignalBus (运行时)              │
│  navigate_to_query(student_name)          │
│  data_changed()                           │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│         Page State (各页面内部)            │
│  当前选中项、查询条件、排序状态               │
└──────────────────────────────────────────┘
```

---

## 十、下一步

> ⏭️ 进入 **阶段3: Atomize** — 原子化任务拆分
