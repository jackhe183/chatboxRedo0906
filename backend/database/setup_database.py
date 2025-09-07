"""
数据库设置脚本
"""
import pymysql
from config import settings

def create_database():
    """创建数据库"""
    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = pymysql.connect(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # 创建数据库
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✅ 数据库 '{settings.db_name}' 创建成功")
            
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ 创建数据库失败: {e}")
        return False

def test_connection():
    """测试数据库连接"""
    try:
        connection = pymysql.connect(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            database=settings.db_name,
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result:
                print("✅ 数据库连接测试成功")
                return True
                
        connection.close()
        return False
        
    except Exception as e:
        print(f"❌ 数据库连接测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🔧 数据库设置工具")
    print("=" * 40)
    
    # 1. 创建数据库
    print("\n📊 创建数据库...")
    if not create_database():
        print("❌ 数据库创建失败，请检查MySQL服务是否启动")
        return False
    
    # 2. 测试连接
    print("\n🔍 测试数据库连接...")
    if not test_connection():
        print("❌ 数据库连接失败")
        return False
    
    # 3. 创建表
    print("\n📋 创建数据库表...")
    try:
        from database.init_db import init_database
        init_database()
        print("✅ 数据库表创建成功")
    except Exception as e:
        print(f"❌ 数据库表创建失败: {e}")
        return False
    
    print("\n🎉 数据库设置完成！")
    print("现在可以运行测试或启动服务了")
    return True

if __name__ == "__main__":
    main()
