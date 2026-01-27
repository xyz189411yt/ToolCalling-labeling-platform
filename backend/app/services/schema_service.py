from typing import Dict, Any

from agent_types.common import Property


class SchemaService:
    """Schema解析和参数处理服务"""
    
    @staticmethod
    def merge_with_default_args(
        user_args: Dict[str, Any],
        default_args: Dict[str, Any],
        tool_schema: Property
    ) -> Dict[str, Any]:
        """
        合并用户标注的参数和default_args
        
        核心逻辑：只合并当前工具定义中存在的参数
        （不是default_args中所有参数都要合并，只合并当前工具需要的）
        
        注意：
        - tool_schema 应该是工具的顶层参数定义（type="object"）
        - 如果 type != "object"，说明这不是标准的工具参数定义，直接返回用户参数
        - anyOf 类型的参数在前端已经被用户选择并转换为具体类型
        
        Args:
            user_args: 用户标注的参数
            default_args: 默认参数
            tool_schema: 当前工具的参数schema定义
            
        Returns:
            合并后的完整参数
        """
        if tool_schema.type != "object" or not tool_schema.properties:
            return user_args
        
        # 获取工具定义的所有参数名
        tool_param_names = set(tool_schema.properties.keys())
        
        merged = {}
        
        # 1. 从default_args中只复制当前工具定义中存在的参数
        for key, value in default_args.items():
            if key in tool_param_names:
                merged[key] = value
        
        # 2. 添加用户标注的参数（只添加工具定义中存在的参数，过滤掉幻觉参数）
        for key, value in user_args.items():
            if key in tool_param_names:
                merged[key] = value
        
        return merged
    