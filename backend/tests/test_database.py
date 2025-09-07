"""
数据库连接和模型测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import engine, SessionLocal, Base
from database.models import User, Conversation, Message, MessageRole, MessageStatus
from auth import get_password_hash

def test_database_connection():
    """测试数据库连接"""
    try:
        # 测试连接
        with engine.connect() as connection:
            from sqlalchemy import text
            result = connection.execute(text("SELECT 1"))
            print("✅ 数据库连接成功")
            return True
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_create_tables():
    """测试创建数据库表"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库表创建成功")
        return True
    except Exception as e:
        print(f"❌ 数据库表创建失败: {e}")
        return False

def test_user_crud():
    """测试用户CRUD操作"""
    try:
        db = SessionLocal()
        
        # 创建测试用户
        test_user = User(
            username="test_user",
            hashed_password=get_password_hash("test_password")
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        print(f"✅ 用户创建成功: {test_user.username} (ID: {test_user.id})")
        
        # 查询用户
        found_user = db.query(User).filter(User.username == "test_user").first()
        if found_user:
            print(f"✅ 用户查询成功: {found_user.username}")
        else:
            print("❌ 用户查询失败")
            return False
        
        # 创建会话
        conversation = Conversation(
            user_id=test_user.id,
            title="测试会话"
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        print(f"✅ 会话创建成功: {conversation.title} (ID: {conversation.id})")
        
        # 创建消息
        user_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.USER,
            content="这是一条测试消息",
            status=MessageStatus.COMPLETED
        )
        db.add(user_message)
        db.commit()
        db.refresh(user_message)
        print(f"✅ 消息创建成功: {user_message.content} (ID: {user_message.id})")
        
        # 清理测试数据
        db.delete(user_message)
        db.delete(conversation)
        db.delete(test_user)
        db.commit()
        print("✅ 测试数据清理完成")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ 用户CRUD测试失败: {e}")
        return False

def run_all_tests():
    """运行所有测试"""
    print("🧪 开始数据库测试...")
    print("=" * 50)
    
    tests = [
        ("数据库连接测试", test_database_connection),
        ("数据库表创建测试", test_create_tables),
        ("用户CRUD测试", test_user_crud),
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
        print("🎉 所有测试通过！")
    else:
        print("⚠️ 部分测试失败，请检查配置")
    
    return passed == total

if __name__ == "__main__":
    run_all_tests()
