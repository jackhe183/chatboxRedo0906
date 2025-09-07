"""
简化的启动脚本 - 直接运行FastAPI应用
"""
import uvicorn
from main import app

if __name__ == "__main__":
    print("🚀 启动 ChatBox 后端服务...")
    print("📖 API文档: http://localhost:8000/docs")
    print("🔧 健康检查: http://localhost:8000/health")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )
