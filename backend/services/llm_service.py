from typing import Generator
from .ai_core import llm_call

class LLMService:
    def __init__(self):
        # 默认系统提示词
        self.default_system_prompt = "You are a helpful AI assistant. Please provide clear, accurate, and helpful responses to user questions."
        
    def call_llm(
        self, 
        prompt: str, 
        model: str = "zai-org/GLM-4.5-Air",
        enable_search: bool = False,
        enable_thinking: bool = False,
        stream: bool = True
    ) -> Generator[str, None, None]:
        """
        调用AI核心服务，返回流式响应内容
        """
        # 调用ai_core的llm_call函数
        for chunk in llm_call(
            model=model,
            system_prompt=self.default_system_prompt,
            user_prompt=prompt,
            enable_web_search=enable_search,
            enable_deep_thinking=enable_thinking
        ):
            # 只返回content类型的内容，保持与原有API兼容
            if chunk.get('type') == 'content':
                yield chunk.get('content', '')
            elif chunk.get('type') == 'error':
                yield chunk.get('content', '')
    
    def generate_title(self, first_message: str, first_response: str) -> str:
        """
        根据首轮对话生成会话标题
        """
        prompt = f"""请根据以下对话内容生成一个简洁的标题（不超过20个字符）：

用户: {first_message}
AI: {first_response[:100]}...

请只返回标题，不要其他内容。"""
        
        try:
            # 使用非流式调用生成标题
            for content in self.call_llm(prompt, stream=False):
                title = content.strip()
                # 清理标题，移除引号等
                title = title.strip('"').strip("'").strip()
                if len(title) > 20:
                    title = title[:20] + "..."
                return title if title else "新对话"
        except:
            return "新对话"

# 创建全局实例
llm_service = LLMService()
