# agent_types 包使用说明

## 📌 回答您的问题

> **问题：ChatMessage，Mention，ParameterSchema定义是否能直接用python包：agent_types里定义的格式？**

**答案：完全可以直接使用！** ✅

不仅可以，而且**强烈推荐**直接使用 `agent_types` 包中的类型定义。

---

## ✅ 为什么推荐使用 agent_types

1. **类型一致性**：与现有系统保持一致，避免类型不匹配
2. **减少维护成本**：不需要重复定义和维护相同的类型
3. **自动同步**：agent_types 更新时，项目自动获得最新的类型定义
4. **避免错误**：减少因类型定义不一致导致的bug

---

## 📋 需要导入的类型清单

```python
from agent_types.common import (
    # ========== 基础类型 ==========
    ChatMessage,      # 对话消息
    Mention,          # 关键信息提取（mentions）
    Property,         # 参数Schema定义（⚠️ 注意：不是ParameterSchema）
    
    # ========== 工具相关 ==========
    Tool,             # 工具定义
    ToolCalling,      # 工具调用记录（⚠️ 注意：不是ToolCall）
    
    # ========== 上下文相关 ==========
    Intent,           # 意图分类
    Observation,      # 观察结果
    SystemProfile,    # 系统配置
    SystemMemory,     # 系统记忆
    SessionMemory,    # 会话记忆
)
```

---

## ⚠️ 重要：类型名称映射

| 文档中原名称 | agent_types 中的实际名称 | 说明 |
|-------------|------------------------|------|
| ParameterSchema | **Property** | ⚠️ 参数Schema定义 |
| ToolCall | **ToolCalling** | ⚠️ 工具调用记录 |
| ChatMessage | ChatMessage | ✅ 名称一致 |
| Mention | Mention | ✅ 名称一致 |
| Tool | Tool | ✅ 名称一致 |

---

## 🔍 需要您确认的关键问题

为了确保集成顺利，请您确认以下几点：

### 1. Property 的字段定义

`agent_types.common.Property` 是否包含以下字段？

```python
class Property:
    type: Optional[str]  # "object", "array", "string", "integer", etc.
    description: Optional[str]
    anyOf: Optional[List[Property]]  # 联合类型
    properties: Optional[Dict[str, Property]]  # 对象属性
    items: Optional[Property]  # 数组元素
    enum: Optional[List[Any]]  # 枚举值
    required: Optional[List[str]]  # 必填字段
```

**如果字段名称不同**，请告诉我，我会调整代码中的字段访问方式。

### 2. ToolCalling 的字段定义

`agent_types.common.ToolCalling` 是否包含以下字段？

```python
class ToolCalling:
    tool_name: str  # 或者是 name？
    tool_args: Dict[str, Any]  # 或者是 arguments？
```

**请确认字段名称**，特别是：
- 工具名称字段是 `tool_name` 还是 `name`？
- 参数字段是 `tool_args` 还是 `arguments`？

### 3. Tool 的字段定义

`agent_types.common.Tool` 是否包含以下字段？

```python
class Tool:
    name: str
    description: str
    input_schema: Property  # 参数schema
    annotations: Optional[Any]
```

### 4. ChatMessage 的字段定义

```python
class ChatMessage:
    content: str
    role: str  # "user" 或 "assistant"
    turn_id: int
    session_id: str
```

### 5. Mention 的字段定义

```python
class Mention:
    type: str
    name: str
    content: Union[List[str], str]  # 可能是数组或单个值
    role: str
    turn_id: Optional[int]
```

---

## 🔧 如果字段不匹配怎么办？

如果 `agent_types` 中的字段名称与我们预期的不同，有两种解决方案：

### 方案1：调整代码适配 agent_types（推荐）

修改我们的代码，使用 agent_types 中的实际字段名。

**示例**：
```python
# 如果 ToolCalling 使用 name 而不是 tool_name
tool_call.name  # 而不是 tool_call.tool_name
```

### 方案2：创建适配层

如果差异较大，可以创建一个适配层进行转换。

**示例**：
```python
# models/adapters.py
from agent_types.common import ToolCalling as AgentToolCalling

class ToolCalling:
    """适配器：将 agent_types.ToolCalling 转换为我们需要的格式"""
    def __init__(self, agent_tool_calling: AgentToolCalling):
        self.tool_name = agent_tool_calling.name  # 字段名转换
        self.tool_args = agent_tool_calling.arguments
```

---

## 📝 修改后的代码示例

### 后端 models/data.py

```python
from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict, Union
from datetime import datetime
from bson import ObjectId

# ⭐ 直接从 agent_types 导入类型
from agent_types.common import (
    ChatMessage,
    Mention,
    Tool,
    Property,
    ToolCalling,
    Intent,
    Observation,
    SystemProfile,
    SystemMemory,
    SessionMemory
)

class PyObjectId(ObjectId):
    """自定义 ObjectId 类型"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

class InputData(BaseModel):
    """输入数据（待标注数据）"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    dataset_id: PyObjectId
    trace_id: str
    task: str
    
    # ⭐ 使用 agent_types 的类型
    tools: List[Tool]
    intent: Optional[List[Intent]] = []
    observations: Optional[List[Observation]] = []
    system_profile: Optional[SystemProfile] = None
    system_memory: Optional[SystemMemory] = None
    session_memory: Optional[SessionMemory] = None
    default_args: Optional[Dict[str, Any]] = {}
    chat_history: List[ChatMessage] = []
    mentions: List[Mention] = []
    ignore_results: Optional[Union[str, List[str]]] = []
    
    stream: bool = False
    enable_thinking: bool = False
    create_date: str
    create_weekday: str
    group_name: str
    
    # ⭐ reference_results 使用 ToolCalling
    reference_results: Optional[List[ToolCalling]] = None
    
    # 标注状态
    annotation_status: str = "unlabeled"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
```

### 后端 services/schema_service.py

```python
from typing import Dict, List, Any, Set
from agent_types.common import Property  # ⭐ 使用 Property 而不是 ParameterSchema

class SchemaService:
    """Schema解析和参数处理服务"""
    
    @staticmethod
    def filter_parameters_for_annotation(
        input_schema: Property,  # ⭐ 使用 Property
        default_args: Dict[str, Any]
    ) -> Dict[str, Any]:
        """过滤参数：移除default_args中存在的参数"""
        if input_schema.type != "object" or not input_schema.properties:
            return input_schema.dict()
        
        filtered_properties: Dict[str, Property] = {}
        for param_name, param_schema in input_schema.properties.items():
            if param_name not in default_args:
                filtered_properties[param_name] = param_schema
        
        # ... 其他逻辑
    
    @staticmethod
    def merge_with_default_args(
        user_args: Dict[str, Any],
        default_args: Dict[str, Any],
        tool_schema: Property  # ⭐ 使用 Property
    ) -> Dict[str, Any]:
        """合并参数，只合并工具定义中存在的参数"""
        if tool_schema.type != "object" or not tool_schema.properties:
            return user_args
        
        tool_param_names = set(tool_schema.properties.keys())
        merged = {}
        
        # 只复制工具定义中存在的参数
        for key, value in default_args.items():
            if key in tool_param_names:
                merged[key] = value
        
        # 添加用户参数
        for key, value in user_args.items():
            merged[key] = value
        
        return merged
```

---

## 🚀 接下来的步骤

1. **确认字段映射**：请您查看 agent_types 的源代码，确认上述字段定义是否正确

2. **如果字段匹配**：
   - ✅ 直接使用上述代码
   - ✅ 在 requirements.txt 添加 `agent_types`
   - ✅ 开始开发

3. **如果字段不匹配**：
   - 📝 告诉我具体的字段差异
   - 🔧 我会调整代码以适配实际的字段名称

4. **测试导入**：
   ```python
   # 测试脚本
   from agent_types.common import Property, ToolCalling, Tool
   
   # 打印字段
   print(Property.__fields__.keys())
   print(ToolCalling.__fields__.keys())
   print(Tool.__fields__.keys())
   ```

---

## ❓ 常见问题

### Q1: 如果 agent_types 更新了怎么办？

**A**: 这正是使用 agent_types 的优势！更新后：
1. 升级包：`pip install --upgrade agent_types`
2. 检查是否有breaking changes
3. 如有必要，调整代码适配新版本

### Q2: 如果字段定义不完全匹配怎么办？

**A**: 
- **字段名不同**：调整代码使用正确的字段名
- **缺少字段**：可能需要创建适配层或扩展类型
- **类型不同**：进行类型转换

### Q3: 能否部分使用 agent_types？

**A**: 可以！可以只导入部分类型，其他类型自己定义。但建议尽量全部使用以保持一致性。

---

## 📞 需要您的反馈

请告诉我：

1. ✅ 您确认 agent_types 中的字段定义与预期一致
2. 📝 或者，告诉我实际的字段名称差异
3. 🔍 是否还有其他类型需要从 agent_types 导入？

确认这些信息后，我可以：
- 更新技术实现方案文档
- 调整代码示例以完全适配 agent_types
- 确保前后端都正确使用这些类型

---

## 📚 参考资料

如果您有 agent_types 的文档或源代码链接，可以分享给我，这样我能更准确地调整实现方案。

