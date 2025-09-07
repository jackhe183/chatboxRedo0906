#!/usr/bin/env python3
"""
测试增强的联网搜索功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.llm_service import llm_service
from services.web_search_service import web_search_service
import json

def test_web_search_service():
    """测试BochaAI搜索服务"""
    print("🔍 测试BochaAI搜索服务...")
    print("=" * 50)
    
    test_queries = [
        "今天北京的天气",
        "最新的AI技术发展",
        "ChatGPT最新功能更新"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 搜索测试 {i}: {query}")
        print("-" * 30)
        
        try:
            # 执行搜索
            search_data = web_search_service.search(query, count=3, summary=True)
            
            if "error" in search_data:
                print(f"❌ 搜索失败: {search_data['error']}")
                continue
                
            # 提取结果
            results = web_search_service.extract_search_results(search_data)
            
            print(f"✅ 搜索成功，获得 {len(results)} 个结果")
            
            # 显示搜索结果
            for j, result in enumerate(results[:2]):  # 只显示前2个结果
                print(f"\n结果 {j+1}:")
                print(f"  标题: {result['title']}")
                print(f"  摘要: {result['snippet'][:100]}...")
                if result['url']:
                    print(f"  来源: {result['url']}")
            
            # 测试上下文格式化
            context = web_search_service.format_search_context(results, max_length=1000)
            print(f"\n📄 格式化上下文长度: {len(context)} 字符")
            print(f"上下文预览: {context[:200]}...")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
        
        print("\n" + "=" * 50)

def test_enhanced_llm_with_search():
    """测试增强的LLM调用（带搜索）"""
    print("\n🤖 测试增强的LLM调用...")
    print("=" * 50)
    
    test_cases = [
        {
            "prompt": "今天北京的天气怎么样？",
            "enable_search": True,
            "enable_thinking": False,
            "description": "天气查询（联网搜索）"
        },
        {
            "prompt": "最新的AI技术发展动态有哪些？",
            "enable_search": True,
            "enable_thinking": False,
            "description": "技术动态查询（联网搜索）"
        },
        {
            "prompt": "什么是人工智能？",
            "enable_search": False,
            "enable_thinking": False,
            "description": "基础问答（无搜索）"
        },
        {
            "prompt": "请分析一下当前的经济形势",
            "enable_search": True,
            "enable_thinking": True,
            "description": "复杂分析（搜索+思考）"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 LLM测试 {i}: {test_case['description']}")
        print(f"问题: {test_case['prompt']}")
        print(f"联网搜索: {'开启' if test_case['enable_search'] else '关闭'}")
        print(f"深度思考: {'开启' if test_case['enable_thinking'] else '关闭'}")
        print("-" * 30)
        
        try:
            response_content = ""
            chunk_count = 0
            
            for chunk in llm_service.call_llm(
                prompt=test_case['prompt'],
                enable_search=test_case['enable_search'],
                enable_thinking=test_case['enable_thinking'],
                stream=True
            ):
                print(chunk, end='', flush=True)
                response_content += chunk
                chunk_count += 1
                
                # 限制输出长度，避免过长
                if len(response_content) > 1000:
                    print("\n... (响应过长，已截断)")
                    break
            
            print(f"\n✅ LLM测试 {i} 完成 (共 {chunk_count} 个响应块)")
            
        except Exception as e:
            print(f"\n❌ LLM测试 {i} 失败: {e}")
        
        print("\n" + "=" * 50)

def test_prompt_enhancement():
    """测试提示词增强功能"""
    print("\n📝 测试提示词增强功能...")
    print("=" * 50)
    
    original_prompt = "请介绍一下人工智能的最新发展"
    
    print(f"原始提示词: {original_prompt}")
    print("-" * 30)
    
    try:
        enhanced_prompt, search_context = web_search_service.enhance_prompt_with_search(original_prompt)
        
        print(f"✅ 提示词增强成功")
        print(f"搜索上下文长度: {len(search_context)} 字符")
        print(f"增强后提示词长度: {len(enhanced_prompt)} 字符")
        
        print(f"\n📄 搜索上下文:")
        print(search_context[:500] + "..." if len(search_context) > 500 else search_context)
        
        print(f"\n📝 增强后的提示词:")
        print(enhanced_prompt[:800] + "..." if len(enhanced_prompt) > 800 else enhanced_prompt)
        
    except Exception as e:
        print(f"❌ 提示词增强失败: {e}")
    
    print("\n" + "=" * 50)

def test_error_handling():
    """测试错误处理"""
    print("\n🛡️ 测试错误处理...")
    print("=" * 50)
    
    # 测试无效查询
    print("测试无效查询...")
    try:
        result = web_search_service.search("", count=1)
        if "error" in result:
            print(f"✅ 正确处理空查询: {result['error']}")
        else:
            print("⚠️ 空查询未返回错误")
    except Exception as e:
        print(f"❌ 空查询测试异常: {e}")
    
    # 测试网络错误处理
    print("\n测试网络错误处理...")
    try:
        # 临时修改API密钥为无效值
        original_key = web_search_service.api_key
        web_search_service.api_key = "invalid_key"
        
        result = web_search_service.search("测试查询")
        if "error" in result:
            print(f"✅ 正确处理API错误: {result['error']}")
        else:
            print("⚠️ API错误未正确处理")
            
        # 恢复原始API密钥
        web_search_service.api_key = original_key
        
    except Exception as e:
        print(f"❌ 网络错误测试异常: {e}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    print("🚀 开始增强联网搜索功能测试")
    print("=" * 60)
    
    # 测试搜索服务
    test_web_search_service()
    
    # 测试提示词增强
    test_prompt_enhancement()
    
    # 测试错误处理
    test_error_handling()
    
    # 测试增强的LLM调用
    test_enhanced_llm_with_search()
    
    print("\n🎉 所有测试完成！")
