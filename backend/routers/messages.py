# routers/messages.py

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import json
from database.database import get_db, SessionLocal  # <--- [CHANGE 2.1] 导入 SessionLocal
from database.models import User, Conversation, Message, MessageRole, MessageStatus
from auth import get_current_user
from services.llm_service import llm_service
from services.ai_core import llm_call
from schemas import MessageCreate, MessageListResponse, StreamChunk,LLMHistoryItem

router = APIRouter(prefix="/api/messages", tags=["messages"])


# ... get_messages 保持不变 ...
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

def _update_db_after_stream(
        ai_message_id: int,
        conversation_id: int,
        full_response: str,
        is_new_conversation: bool,
        user_prompt: str
):
    """
    这个函数将在后台执行，用于更新数据库。
    它会自己创建独立的数据库会话。
    """
    db: Session = SessionLocal()  # 创建一个新的、独立的 Session
    try:
        # ... 后续逻辑完全不变 ...
        ai_message = db.query(Message).filter(Message.id == ai_message_id).first()
        conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()

        if not ai_message or not conversation:
            return

        ai_message.content = full_response
        ai_message.status = MessageStatus.COMPLETED

        if is_new_conversation:
            title = llm_service.generate_title(user_prompt, full_response)
            conversation.title = title

        db.commit()

    except Exception as e:
        print(f"后台任务出错: {e}")
        db.rollback()
    finally:
        db.close()  # 确保关闭这个独立的 Session

@router.post("/send")
def send_message(
        message: MessageCreate,
        background_tasks: BackgroundTasks,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    # ... 函数前半部分创建 conversation 和 message 的代码保持不变 ...
    # 1. 创建或获取会话（同步执行）
    is_new_conversation = False
    if message.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == message.conversation_id,
            Conversation.user_id == current_user.id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="会话不存在")
    else:
        is_new_conversation = True
        conversation = Conversation(user_id=current_user.id, title="新对话")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # 2. 保存用户消息和创建AI消息占位符（同步执行）
    user_message = Message(
        conversation_id=conversation.id, role=MessageRole.USER, content=message.content, status=MessageStatus.COMPLETED
    )
    ai_message = Message(
        conversation_id=conversation.id, role=MessageRole.ASSISTANT, content="", status=MessageStatus.PROCESSING
    )
    db.add(user_message)
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)
    db.refresh(conversation)  # 确保我们有关联的ID

    def generate_response():
        _ai_message_id = ai_message.id
        _conversation_id = conversation.id

        if is_new_conversation:
            yield f"data: {json.dumps(StreamChunk(type='conversation', conversation_id=_conversation_id).dict())}\n\n"

        yield f"data: {json.dumps(StreamChunk(type='message', message_id=_ai_message_id).dict())}\n\n"

        # 3. 获取并格式化历史消息
        history_for_llm = []
        if not is_new_conversation:
            # 查询除了刚刚创建的用户消息和AI占位符之外的所有历史消息
            history_messages = db.query(Message).filter(
                Message.conversation_id == _conversation_id,
                Message.id != user_message.id,  # 排除当前用户消息
                Message.id != _ai_message_id  # 排除AI占位符
            ).order_by(Message.created_at.asc()).all()

            # 格式化成 LLM 需要的格式
            for msg in history_messages:
                # 确保只包含已完成的、有内容的消息
                if msg.status == MessageStatus.COMPLETED and msg.content:
                    history_for_llm.append(
                        LLMHistoryItem(role=msg.role.value, content=msg.content).dict()
                    )

        full_response = ""
        try:
            # for 循环部分完全不变
            for chunk in llm_call(
                    model="zai-org/GLM-4.5-Air",
                    system_prompt="你是一位讲中文的AI助手，帮助用户解答各种问题",
                    user_prompt=message.content,
                    history=history_for_llm,  # <--- 在这里传入历史记录
                    enable_web_search=message.enable_search,
                    enable_deep_thinking=message.enable_thinking
            ):
                chunk_type = chunk.get('type')
                chunk_content = chunk.get('content', '')

                if chunk_type == 'content':
                    full_response += chunk_content

                yield f"data: {json.dumps(StreamChunk(type=chunk_type, content=chunk_content).dict())}\n\n"

            # V V V V V [CHANGE 2.3 START] V V V V V
            # 注册后台任务时，不再传递 db 对象
            background_tasks.add_task(
                _update_db_after_stream,
                # db=db, # <--- 移除这一行
                ai_message_id=_ai_message_id,
                conversation_id=_conversation_id,
                full_response=full_response,
                is_new_conversation=is_new_conversation,
                user_prompt=message.content
            )
            # ^ ^ ^ ^ ^ [CHANGE 2.3 END] ^ ^ ^ ^ ^

        except Exception as e:
            # ... except 和 finally 块保持不变 ...
            error_msg = f"处理消息时发生错误: {str(e)}"
            yield f"data: {json.dumps(StreamChunk(type='error', content=error_msg).dict())}\n\n"
            # 也可以在这里更新消息状态为失败，但这会轻微阻塞
            db.query(Message).filter(Message.id == _ai_message_id).update(
                {"status": MessageStatus.FAILED, "content": error_msg})
            db.commit()
        finally:
            # 6. 发送完成信号
            # 确保无论成功失败，都告知前端数据流结束
            yield f"data: {json.dumps(StreamChunk(type='done').dict())}\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


# ... delete_message 保持不变 ...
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
