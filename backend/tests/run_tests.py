"""
快速运行测试的脚本
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """主函数"""
    print("🧪 ChatBox 后端测试工具")
    print("=" * 40)
    print("1. 数据库测试")
    print("2. LLM服务测试") 
    print("3. API接口测试")
    print("4. 运行所有测试")
    print("5. 退出")
    print("=" * 40)
    
    while True:
        try:
            choice = input("\n请选择测试类型 (1-5): ").strip()
            
            if choice == "1":
                print("\n🔍 运行数据库测试...")
                from tests.test_database import run_all_tests
                run_all_tests()
                
            elif choice == "2":
                print("\n🔍 运行LLM服务测试...")
                from tests.test_llm import run_all_tests
                run_all_tests()
                
            elif choice == "3":
                print("\n🔍 运行API接口测试...")
                print("⚠️ 请确保后端服务已启动 (python start.py)")
                confirm = input("是否继续？(y/n): ").lower().strip()
                if confirm == 'y':
                    from tests.test_api import APITester
                    tester = APITester()
                    tester.run_all_tests()
                    
            elif choice == "4":
                print("\n🔍 运行所有测试...")
                from tests.run_all_tests import main as run_all
                run_all()
                
            elif choice == "5":
                print("👋 退出测试工具")
                break
                
            else:
                print("❌ 无效选择，请输入1-5")
                
        except KeyboardInterrupt:
            print("\n👋 退出测试工具")
            break
        except Exception as e:
            print(f"❌ 测试过程中发生错误: {e}")

if __name__ == "__main__":
    main()
