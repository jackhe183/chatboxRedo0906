"""
LLM服务测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.llm_service import llm_service

def test_llm_basic_call():
    """测试基础LLM调用"""
    print("🔍 测试基础LLM调用...")
    try:
        prompt = "请用中文简短介绍一下Python是什么？"
        response_chunks = []
        
        for chunk in llm_service.call_llm(prompt, stream=True):
            response_chunks.append(chunk)
            print(chunk, end='', flush=True)
        
        print("\n✅ 基础LLM调用成功")
        return True
        
    except Exception as e:
        print(f"\n❌ 基础LLM调用失败: {e}")
        return False

def test_llm_thinking_mode():
    """测试深度思考模式"""
    print("\n🔍 测试深度思考模式...")
    try:
        prompt = "请分析一下人工智能的发展趋势"
        response_chunks = []
        
        for chunk in llm_service.call_llm(prompt, enable_thinking=True, stream=True):
            response_chunks.append(chunk)
            print(chunk, end='', flush=True)
        
        print("\n✅ 深度思考模式测试成功")
        return True
        
    except Exception as e:
        print(f"\n❌ 深度思考模式测试失败: {e}")
        return False

def test_llm_title_generation():
    """测试标题生成功能"""
    print("\n🔍 测试标题生成功能...")
    try:
        first_message = "你好，我想了解一下机器学习的基础知识"
        first_response = "你好！机器学习是人工智能的一个重要分支，它让计算机能够从数据中学习模式..."
        
        title = llm_service.generate_title(first_message, first_response)
        print(f"生成的标题: {title}")
        
        if title and len(title) > 0:
            print("✅ 标题生成功能测试成功")
            return True
        else:
            print("❌ 标题生成功能测试失败：生成了空标题")
            return False
            
    except Exception as e:
        print(f"❌ 标题生成功能测试失败: {e}")
        return False

def test_llm_non_stream():
    """测试非流式调用"""
    print("\n🔍 测试非流式调用...")
    try:
        prompt = "请说一个简短的笑话"
        
        for response in llm_service.call_llm(prompt, stream=False):
            print(f"非流式响应: {response}")
        
        print("✅ 非流式调用测试成功")
        return True
        
    except Exception as e:
        print(f"❌ 非流式调用测试失败: {e}")
        return False

def run_all_tests():
    """运行所有LLM测试"""
    print("🧪 开始LLM服务测试...")
    print("=" * 50)
    
    tests = [
        ("基础LLM调用", test_llm_basic_call),
        ("深度思考模式", test_llm_thinking_mode),
        ("标题生成功能", test_llm_title_generation),
        ("非流式调用", test_llm_non_stream),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}")
        if test_func():
            passed += 1
        print("-" * 30)
    
    print(f"\n📊 测试结果: {passed}/{total} 通过")
    if passed == total:
        print("🎉 所有LLM测试通过！")
    else:
        print("⚠️ 部分LLM测试失败，请检查API配置")
    
    return passed == total

if __name__ == "__main__":
    run_all_tests()
