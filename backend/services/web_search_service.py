"""
BochaAI 联网搜索服务
实现检索增强生成(RAG)功能
"""

import requests
import json
import sys
from typing import List, Dict, Optional
from config import settings

class WebSearchService:
    def __init__(self):
        self.api_key = "sk-b57f9410d9424ede860fc2e408eadba0"  # BochaAI API Key
        self.base_url = "https://api.bochaai.com/v1/web-search"
        
    def search(self, query: str, count: int = 5, summary: bool = True) -> Dict:
        """
        执行联网搜索
        
        Args:
            query: 搜索查询
            count: 返回结果数量
            summary: 是否返回摘要
            
        Returns:
            搜索结果字典
        """
        try:
            payload = json.dumps({
                "query": query,
                "summary": summary,
                "count": count
            })
            
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(self.base_url, headers=headers, data=payload)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"搜索API请求失败: {e}", file=sys.stderr)
            return {"error": f"搜索失败: {e}"}
        except Exception as e:
            print(f"搜索过程中发生错误: {e}", file=sys.stderr)
            return {"error": f"搜索异常: {e}"}
    
    def extract_search_results(self, search_data: Dict) -> List[Dict]:
        """
        从搜索结果中提取有用信息
        
        Args:
            search_data: 搜索API返回的数据
            
        Returns:
            提取的结果列表
        """
        results = []
        
        if "error" in search_data:
            return results
            
        # 处理搜索结果
        if "results" in search_data:
            for item in search_data["results"]:
                result = {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("snippet", ""),
                    "content": item.get("content", "")
                }
                results.append(result)
        
        # 如果有摘要，也加入结果
        if "summary" in search_data and search_data["summary"]:
            results.insert(0, {
                "title": "搜索摘要",
                "url": "",
                "snippet": search_data["summary"],
                "content": search_data["summary"]
            })
            
        return results
    
    def format_search_context(self, results: List[Dict], max_length: int = 2000) -> str:
        """
        将搜索结果格式化为上下文文本
        
        Args:
            results: 搜索结果列表
            max_length: 最大长度限制
            
        Returns:
            格式化的上下文文本
        """
        if not results:
            return ""
            
        context_parts = []
        current_length = 0
        
        for i, result in enumerate(results):
            if current_length >= max_length:
                break
                
            # 构建单个结果的文本
            result_text = f"【搜索结果 {i+1}】\n"
            
            if result["title"]:
                result_text += f"标题: {result['title']}\n"
                
            if result["snippet"]:
                result_text += f"摘要: {result['snippet']}\n"
                
            if result["content"] and len(result["content"]) > len(result["snippet"]):
                # 如果内容比摘要长，使用内容
                content = result["content"][:500] + "..." if len(result["content"]) > 500 else result["content"]
                result_text += f"内容: {content}\n"
                
            if result["url"]:
                result_text += f"来源: {result['url']}\n"
                
            result_text += "\n"
            
            # 检查长度限制
            if current_length + len(result_text) > max_length:
                # 截断最后一个结果
                remaining_length = max_length - current_length
                result_text = result_text[:remaining_length] + "...\n"
                context_parts.append(result_text)
                break
                
            context_parts.append(result_text)
            current_length += len(result_text)
            
        return "".join(context_parts)
    
    def enhance_prompt_with_search(self, original_prompt: str, search_query: str = None) -> tuple:
        """
        使用搜索增强提示词
        
        Args:
            original_prompt: 原始提示词
            search_query: 搜索查询（如果为None，则使用原提示词）
            
        Returns:
            (增强后的提示词, 搜索上下文)
        """
        if not search_query:
            search_query = original_prompt
            
        # 执行搜索
        search_data = self.search(search_query, count=5, summary=True)
        results = self.extract_search_results(search_data)
        
        if not results:
            return original_prompt, ""
            
        # 格式化搜索上下文
        search_context = self.format_search_context(results)
        
        # 构建增强后的提示词
        enhanced_prompt = f"""基于以下实时搜索信息回答用户问题：

{search_context}

用户问题: {original_prompt}

请基于上述搜索结果回答用户问题。如果搜索结果中没有相关信息，请说明并基于你的知识回答。回答时请引用具体的搜索结果来源。"""

        return enhanced_prompt, search_context

# 创建全局实例
web_search_service = WebSearchService()
