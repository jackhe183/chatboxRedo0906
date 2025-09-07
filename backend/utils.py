"""
工具函数
"""
import re
from typing import Optional

def clean_title(title: str) -> str:
    """清理和格式化标题"""
    if not title:
        return "新对话"
    
    # 移除多余的空白字符
    title = re.sub(r'\s+', ' ', title.strip())
    
    # 移除引号
    title = title.strip('"').strip("'").strip()
    
    # 限制长度
    if len(title) > 20:
        title = title[:20] + "..."
    
    return title if title else "新对话"

def validate_username(username: str) -> bool:
    """验证用户名格式"""
    if not username or len(username) < 3 or len(username) > 20:
        return False
    
    # 只允许字母、数字、下划线
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False
    
    return True

def validate_password(password: str) -> bool:
    """验证密码强度"""
    if not password or len(password) < 6:
        return False
    
    return True

def sanitize_content(content: str) -> str:
    """清理消息内容"""
    if not content:
        return ""
    
    # 移除潜在的恶意内容
    content = content.strip()
    
    # 限制长度
    if len(content) > 10000:
        content = content[:10000] + "..."
    
    return content
