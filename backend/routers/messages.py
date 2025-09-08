from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import json
from database.database import get_db
from database.models import User, Conversation, Message, MessageRole, MessageStatus
from schemas import MessageCreate, MessageListResponse, StreamChunk
from auth import get_current_user
from services.llm_service import llm_service

router = APIRouter(prefix="/api/messages", tags=["messages"])

@router.get("/conversation/{conversation_id}", response_model=MessageListResponse)
def get_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取会话的所有消息"""
    # 验证会话是否属于当前用户
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # 获取消息列表
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc()).all()
    
    return MessageListResponse(messages=messages)

@router.post("/send")
def send_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发送消息并获取AI回复（流式）"""
    
    def generate_response():
        try:
            # 1. 创建或获取会话
            if message.conversation_id:
                # 使用现有会话
                conversation = db.query(Conversation).filter(
                    Conversation.id == message.conversation_id,
                    Conversation.user_id == current_user.id
                ).first()
                
                if not conversation:
                    yield f"data: {json.dumps(StreamChunk(type='error', content='会话不存在').dict())}\n\n"
                    return
            else:
                # 创建新会话
                conversation = Conversation(
                    user_id=current_user.id,
                    title="新对话"
                )
                db.add(conversation)
                db.commit()
                db.refresh(conversation)
                
                # 发送会话ID
                yield f"data: {json.dumps(StreamChunk(type='conversation', conversation_id=conversation.id).dict())}\n\n"
            
            # 2. 保存用户消息
            user_message = Message(
                conversation_id=conversation.id,
                role=MessageRole.USER,
                content=message.content,
                status=MessageStatus.COMPLETED
            )
            db.add(user_message)
            db.commit()
            db.refresh(user_message)
            
            # 3. 创建AI消息占位符
            ai_message = Message(
                conversation_id=conversation.id,
                role=MessageRole.ASSISTANT,
                content="",
                status=MessageStatus.PROCESSING
            )
            db.add(ai_message)
            db.commit()
            db.refresh(ai_message)
            
            # 发送消息ID
            yield f"data: {json.dumps(StreamChunk(type='message', message_id=ai_message.id).dict())}\n\n"
            
            # 4. 获取历史消息用于上下文
            history_messages = db.query(Message).filter(
                Message.conversation_id == conversation.id
            ).order_by(Message.created_at.asc()).all()
            
            # 构建对话历史
            conversation_history = []
            for msg in history_messages:
                conversation_history.append({
                    "role": msg.role.value,
                    "content": msg.content
                })
            
            # 5. 调用LLM获取回复
            full_response = ""
            from services.ai_core import llm_call
            
            # 直接调用ai_core以支持thinking显示和真正的流式输出
            for chunk in llm_call(
                model="zai-org/GLM-4.5-Air",  # 使用测试通过的模型
                system_prompt="You are a helpful AI assistant. Please provide clear, accurate, and helpful responses to user questions.",
                user_prompt=message.content,
                enable_web_search=message.enable_search,
                enable_deep_thinking=message.enable_thinking
            ):
                chunk_type = chunk.get('type')
                chunk_content = chunk.get('content', '')
                
                if chunk_type == 'content':
                    full_response += chunk_content
                
                # 发送所有类型的块（content, thinking, error）
                yield f"data: {json.dumps(StreamChunk(type=chunk_type, content=chunk_content).dict())}\n\n"
            
            # 6. 更新AI消息
            ai_message.content = full_response
            ai_message.status = MessageStatus.COMPLETED
            db.commit()
            
            # 7. 如果是首轮对话，生成标题
            if len(history_messages) == 1:  # 只有用户的第一条消息
                title = llm_service.generate_title(message.content, full_response)
                conversation.title = title
                db.commit()
            
            # 8. 更新会话时间
            conversation.updated_at = db.query(Conversation).filter(
                Conversation.id == conversation.id
            ).first().updated_at
            db.commit()
            
            # 发送完成信号
            yield f"data: {json.dumps(StreamChunk(type='done').dict())}\n\n"
            
        except Exception as e:
            # 错误处理
            error_msg = f"处理消息时发生错误: {str(e)}"
            yield f"data: {json.dumps(StreamChunk(type='error', content=error_msg).dict())}\n\n"
            
            # 更新消息状态为失败
            if 'ai_message' in locals():
                ai_message.status = MessageStatus.FAILED
                ai_message.content = error_msg
                db.commit()
    
    return StreamingResponse(
        generate_response(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream",
        }
    )

@router.delete("/{message_id}")
def delete_message(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除消息"""
    message = db.query(Message).join(Conversation).filter(
        Message.id == message_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在"
        )
    
    db.delete(message)
    db.commit()
    
    return {"message": "消息删除成功"}
