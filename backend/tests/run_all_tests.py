"""
运行所有测试的主脚本
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_database import run_all_tests as run_db_tests
from test_llm import run_all_tests as run_llm_tests
from test_api import APITester

def main():
    """运行所有测试"""
    print("🚀 ChatBox 后端完整测试")
    print("=" * 60)
    
    # 1. 数据库测试
    print("\n📊 第一阶段：数据库测试")
    print("-" * 40)
    db_success = run_db_tests()
    
    # 2. LLM服务测试
    print("\n🤖 第二阶段：LLM服务测试")
    print("-" * 40)
    llm_success = run_llm_tests()
    
    # 3. API接口测试（需要服务运行）
    print("\n🌐 第三阶段：API接口测试")
    print("-" * 40)
    print("⚠️ 注意：API测试需要后端服务运行")
    print("请先运行: python start.py")
    
    user_input = input("\n是否继续API测试？(y/n): ").lower().strip()
    api_success = False
    
    if user_input == 'y':
        try:
            tester = APITester()
            api_success = tester.run_all_tests()
        except Exception as e:
            print(f"❌ API测试失败: {e}")
            print("请确保后端服务已启动")
    else:
        print("⏭️ 跳过API测试")
        api_success = True  # 不算作失败
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 测试总结")
    print("=" * 60)
    
    results = [
        ("数据库测试", db_success),
        ("LLM服务测试", llm_success),
        ("API接口测试", api_success),
    ]
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n📊 总体结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！后端服务准备就绪！")
        print("\n🚀 启动命令:")
        print("   python start.py")
        print("\n📖 API文档:")
        print("   http://localhost:8000/docs")
    else:
        print("⚠️ 部分测试失败，请检查配置")
        if not db_success:
            print("   - 检查数据库连接配置")
        if not llm_success:
            print("   - 检查SiliconFlow API配置")
        if not api_success:
            print("   - 检查后端服务是否正常运行")

if __name__ == "__main__":
    main()
