"""
API接口测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import json
from typing import Dict, Any

class APITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.token = None
        
    def test_health_check(self) -> bool:
        """测试健康检查接口"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✅ 健康检查接口正常")
                return True
            else:
                print(f"❌ 健康检查接口异常: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 健康检查接口连接失败: {e}")
            return False
    
    def test_user_register(self) -> bool:
        """测试用户注册"""
        try:
            data = {
                "username": "test_user_api",
                "password": "test_password_123"
            }
            response = self.session.post(f"{self.base_url}/api/users/register", json=data)
            
            if response.status_code == 200:
                user_data = response.json()
                print(f"✅ 用户注册成功: {user_data['username']}")
                return True
            else:
                print(f"❌ 用户注册失败: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ 用户注册接口连接失败: {e}")
            return False
    
    def test_user_login(self) -> bool:
        """测试用户登录"""
        try:
            data = {
                "username": "test_user_api",
                "password": "test_password_123"
            }
            response = self.session.post(f"{self.base_url}/api/users/login", json=data)
            
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data["access_token"]
                print("✅ 用户登录成功")
                return True
            else:
                print(f"❌ 用户登录失败: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ 用户登录接口连接失败: {e}")
            return False
    
    def test_get_user_info(self) -> bool:
        """测试获取用户信息"""
        if not self.token:
            print("❌ 未登录，无法测试获取用户信息")
            return False
            
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = self.session.get(f"{self.base_url}/api/users/me", headers=headers)
            
            if response.status_code == 200:
                user_data = response.json()
                print(f"✅ 获取用户信息成功: {user_data['username']}")
                return True
            else:
                print(f"❌ 获取用户信息失败: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ 获取用户信息接口连接失败: {e}")
            return False
    
    def test_create_conversation(self) -> bool:
        """测试创建会话"""
        if not self.token:
            print("❌ 未登录，无法测试创建会话")
            return False
            
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            data = {"title": "API测试会话"}
            response = self.session.post(f"{self.base_url}/api/conversations/", json=data, headers=headers)
            
            if response.status_code == 200:
                conv_data = response.json()
                print(f"✅ 创建会话成功: {conv_data['title']} (ID: {conv_data['id']})")
                return True
            else:
                print(f"❌ 创建会话失败: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ 创建会话接口连接失败: {e}")
            return False
    
    def test_get_conversations(self) -> bool:
        """测试获取会话列表"""
        if not self.token:
            print("❌ 未登录，无法测试获取会话列表")
            return False
            
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = self.session.get(f"{self.base_url}/api/conversations/", headers=headers)
            
            if response.status_code == 200:
                convs_data = response.json()
                print(f"✅ 获取会话列表成功: 共{len(convs_data['conversations'])}个会话")
                return True
            else:
                print(f"❌ 获取会话列表失败: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ 获取会话列表接口连接失败: {e}")
            return False
    
    def run_all_tests(self) -> bool:
        """运行所有API测试"""
        print("🧪 开始API接口测试...")
        print("=" * 50)
        
        tests = [
            ("健康检查", self.test_health_check),
            ("用户注册", self.test_user_register),
            ("用户登录", self.test_user_login),
            ("获取用户信息", self.test_get_user_info),
            ("创建会话", self.test_create_conversation),
            ("获取会话列表", self.test_get_conversations),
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
            print("🎉 所有API测试通过！")
        else:
            print("⚠️ 部分API测试失败，请检查服务状态")
        
        return passed == total

def main():
    """主函数"""
    print("🚀 启动API测试...")
    print("请确保后端服务已启动 (python start.py)")
    print("=" * 50)
    
    tester = APITester()
    success = tester.run_all_tests()
    
    if success:
        print("\n✅ API测试全部通过，后端服务运行正常！")
    else:
        print("\n❌ API测试失败，请检查后端服务配置")

if __name__ == "__main__":
    main()
