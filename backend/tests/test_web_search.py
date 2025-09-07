#!/usr/bin/env python3
"""
测试联网搜索功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.llm_service import llm_service
import json

def test_web_search():
    """测试联网搜索功能"""
    print("🔍 测试联网搜索功能...")
    print("=" * 50)
    
    # 测试用例
    test_cases = [
        {
            "prompt": "今天北京的天气怎么样？",
            "enable_search": True,
            "enable_thinking": False,
            "description": "天气查询测试"
        },
        {
            "prompt": "最新的AI技术发展动态",
            "enable_search": True,
            "enable_thinking": False,
            "description": "技术动态查询测试"
        },
        {
            "prompt": "什么是ChatGPT？",
            "enable_search": False,
            "enable_thinking": False,
            "description": "基础问答测试（无搜索）"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试 {i}: {test_case['description']}")
        print(f"问题: {test_case['prompt']}")
        print(f"联网搜索: {'开启' if test_case['enable_search'] else '关闭'}")
        print("-" * 30)
        
        try:
            response_content = ""
            for chunk in llm_service.call_llm(
                prompt=test_case['prompt'],
                enable_search=test_case['enable_search'],
                enable_thinking=test_case['enable_thinking'],
                stream=True
            ):
                print(chunk, end='', flush=True)
                response_content += chunk
            
            print(f"\n✅ 测试 {i} 完成")
            
        except Exception as e:
            print(f"\n❌ 测试 {i} 失败: {e}")
        
        print("\n" + "=" * 50)

def test_api_parameters():
    """测试API参数配置"""
    print("\n🔧 测试API参数配置...")
    print("=" * 50)
    
    # 测试不同的参数组合
    test_params = [
        {
            "enable_search": True,
            "enable_thinking": False,
            "description": "仅联网搜索"
        },
        {
            "enable_search": True,
            "enable_thinking": True,
            "description": "联网搜索 + 深度思考"
        },
        {
            "enable_search": False,
            "enable_thinking": True,
            "description": "仅深度思考"
        }
    ]
    
    prompt = "请介绍一下人工智能的发展历史"
    
    for i, params in enumerate(test_params, 1):
        print(f"\n📝 参数测试 {i}: {params['description']}")
        print(f"联网搜索: {params['enable_search']}")
        print(f"深度思考: {params['enable_thinking']}")
        print("-" * 30)
        
        try:
            # 构建请求参数来测试
            url = f"{llm_service.base_url}/chat/completions"
            
            messages = [{"content": prompt, "role": "user"}]
            
            payload = {
                "model": "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B",
                "messages": messages,
                "stream": False,  # 非流式测试
                "top_p": 0.7,
            }
            
            # 添加可选功能
            if params['enable_thinking']:
                payload["thinking_budget"] = 4096
                
            if params['enable_search']:
                payload["tools"] = [{"type": "web_search"}]
            
            headers = {
                "Authorization": f"Bearer {llm_service.api_key}",
                "Content-Type": "application/json"
            }
            
            print(f"请求参数: {json.dumps(payload, indent=2, ensure_ascii=False)}")
            
            import requests
            response = requests.post(url, json=payload, headers=headers)
            
            print(f"响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                print(f"✅ 参数测试 {i} 成功")
                print(f"响应内容: {content[:200]}...")
            else:
                print(f"❌ 参数测试 {i} 失败")
                print(f"错误信息: {response.text}")
                
        except Exception as e:
            print(f"❌ 参数测试 {i} 异常: {e}")
        
        print("\n" + "=" * 50)

def test_siliconflow_models():
    """测试SiliconFlow支持的模型"""
    print("\n🤖 测试SiliconFlow模型支持...")
    print("=" * 50)
    
    # 测试不同的模型
    models_to_test = [
        "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B",
        "deepseek-ai/DeepSeek-R1-0528-Qwen3-32B", 
        "deepseek-ai/DeepSeek-R1-0528-Qwen3-128B",
        "deepseek-ai/DeepSeek-R1-0528-Qwen3-256B"
    ]
    
    prompt = "你好，请简单介绍一下自己"
    
    for model in models_to_test:
        print(f"\n📝 测试模型: {model}")
        print("-" * 30)
        
        try:
            response_content = ""
            for chunk in llm_service.call_llm(
                prompt=prompt,
                model=model,
                enable_search=False,
                enable_thinking=False,
                stream=True
            ):
                print(chunk, end='', flush=True)
                response_content += chunk
            
            print(f"\n✅ 模型 {model} 测试成功")
            
        except Exception as e:
            print(f"\n❌ 模型 {model} 测试失败: {e}")
        
        print("\n" + "=" * 50)

if __name__ == "__main__":
    print("🚀 开始联网搜索功能测试")
    print("=" * 60)
    
    # 测试API参数配置
    test_api_parameters()
    
    # 测试联网搜索功能
    test_web_search()
    
    # 测试模型支持
    test_siliconflow_models()
    
    print("\n🎉 所有测试完成！")
