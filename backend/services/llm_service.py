import requests
import json
import sys
from typing import Generator, Optional
from config import settings
from .web_search_service import web_search_service

class LLMService:
    def __init__(self):
        self.api_key = settings.siliconflow_api_key
        self.base_url = settings.siliconflow_base_url
        
    def call_llm(
        self, 
        prompt: str, 
        model: str = "zai-org/GLM-4.5-Air",
        enable_search: bool = False,
        enable_thinking: bool = False,
        stream: bool = True
    ) -> Generator[str, None, None]:
        """
        调用 SiliconFlow API，以生成器形式返回流式响应内容
        """
        url = f"{self.base_url}/chat/completions"
        
        # 处理联网搜索
        enhanced_prompt = prompt
        search_context = ""
        
        if enable_search:
            enhanced_prompt, search_context = web_search_service.enhance_prompt_with_search(prompt)
            # 如果搜索失败，回退到原始提示词
            if not search_context:
                print("⚠️ 联网搜索失败，使用原始提示词", file=sys.stderr)
                enhanced_prompt = prompt
        
        # 构建消息
        messages = [{"content": enhanced_prompt, "role": "user"}]
        
        # 构建请求参数
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "top_p": 0.7,
        }
        
        # 添加可选功能
        if enable_thinking:
            payload["thinking_budget"] = 4096
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, stream=stream)
            response.raise_for_status()
            
            if stream:
                # 处理流式响应
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        
                        if decoded_line.startswith('data: '):
                            json_str = decoded_line[6:].strip()
                            
                            if json_str == '[DONE]':
                                break
                                
                            try:
                                data = json.loads(json_str)
                                content = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                                
                                if content:
                                    yield content
                                    
                            except json.JSONDecodeError:
                                continue
            else:
                # 处理非流式响应
                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                yield content
                
        except requests.exceptions.RequestException as e:
            error_message = f"API请求失败: {e}"
            print(error_message, file=sys.stderr)
            yield error_message
        except Exception as e:
            error_message = f"发生未知错误: {e}"
            print(error_message, file=sys.stderr)
            yield error_message
    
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
