# services/ai_core.py

import requests
import json
import sys
from typing import Generator, Dict, Any

# ... web_search 函数保持不变 ...
def web_search(query: str) -> str:
    # ... (no changes here) ...
    print("【Executing Web Search...】", flush=True)

    url = "https://api.bochaai.com/v1/web-search"
    headers = {
        'Authorization': 'Bearer sk-b57f9410d9424ede860fc2e408eadba0',
        'Content-Type': 'application/json'
    }
    payload = json.dumps({"query": query, "count": 5})

    try:
        response = requests.post(url, headers=headers, data=payload, timeout=20)
        response.raise_for_status()
        data = response.json()

        if data.get('code') != 200:
            error_msg = f"【Web Search API returned an error: {data.get('msg', 'Unknown error')}】"
            print(error_msg, file=sys.stderr)
            return error_msg

        results_list = data.get('data', {}).get('webPages', {}).get('value', [])
        if not results_list:
            return "【Web search returned no results.】"

        formatted_results = "--- Web Search Results ---\n\n"
        for i, result in enumerate(results_list, 1):
            title = result.get('name', 'No Title')
            content = result.get('summary') or result.get('snippet', 'No content available.')
            content = content.replace('\ue50a', '').replace('\ue50b', '').strip()
            formatted_results += f"[{i}] Title: {title}\n"
            formatted_results += f"    Content: {content}\n\n"

        print("【Web Search Finished】", flush=True)
        return formatted_results.strip()

    except requests.exceptions.RequestException as e:
        error_message = f"【Web Search network request failed: {e}】"
        print(error_message, file=sys.stderr)
        return error_message
    except (json.JSONDecodeError, KeyError) as e:
        error_message = f"【Failed to parse search results JSON: {e}】"
        print(error_message, file=sys.stderr)
        return error_message


def llm_call(
    model: str,
    system_prompt: str,
    user_prompt: str,
    enable_web_search: bool = False,
    enable_deep_thinking: bool = False
) -> Generator[Dict[str, Any], None, None]:
    """
    调用LLM API，支持系统提示词、联网搜索、深度思考
    返回生成器，包含type和content字段
    """
    final_user_content = user_prompt

    if enable_web_search:
        # V V V V V [CHANGE 1 START] V V V V V
        # 立即 yield 一个状态，告诉前端我们正在搜索
        yield {'type': 'tool_start', 'content': '正在联网搜索...'}
        
        search_results = web_search(user_prompt)
        
        # yield 搜索结果，让前端知道搜索已完成
        yield {'type': 'tool_end', 'content': search_results}
        # ^ ^ ^ ^ ^ [CHANGE 1 END] ^ ^ ^ ^ ^

        final_user_content = (
            "Here are the real-time web search results provided for your reference. Please synthesize and answer the user's question based on this information. "
            "If the results are irrelevant, rely on your own knowledge.\n\n"
            f"{search_results}\n\n"
            "--- End of Search Results ---\n\n"
            f"User's Question: {user_prompt}"
        )

    # ... 后续的 LLM API 调用代码保持不变 ...
    # 构建LLM API请求
    url = "https://api.siliconflow.cn/v1/chat/completions"
    headers = {
        "Authorization": "Bearer sk-xjfkcbhkqyognkrgsgldlgcboubdululbrzzflvnxglofmfg",
        "Content-Type": "application/json"
    }

    # 构建标准消息列表
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": final_user_content}
    ]

    payload = {
        "model": model,
        "stream": True,
        "messages": messages
    }

    if enable_deep_thinking:
        print("【Deep Thinking Enabled】", flush=True)
        payload["thinking"] = True
    else:
        print("【Standard Mode】", flush=True)

    # 调用LLM API并处理流式响应
    try:
        response = requests.post(url, json=payload, headers=headers, stream=True, timeout=60)
        response.raise_for_status()

        is_thinking_started = False

        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')
                if decoded_line.startswith('data: '):
                    json_str = decoded_line[6:].strip()
                    if json_str == '[DONE]':
                        break
                    try:
                        data = json.loads(json_str)
                        delta = data.get("choices", [{}])[0].get("delta", {})

                        # 处理思考内容
                        thinking_content = delta.get("thinking")
                        if enable_deep_thinking and thinking_content:
                            if not is_thinking_started:
                                print("\n--- [Thinking Process] ---\n", end="", flush=True)
                                is_thinking_started = True
                            yield {'type': 'thinking', 'content': thinking_content}

                        # 处理回答内容
                        answer_content = delta.get("content")
                        if answer_content:
                            yield {'type': 'content', 'content': answer_content}

                    except json.JSONDecodeError:
                        continue

    except requests.exceptions.RequestException as e:
        yield {'type': 'error', 'content': f"\n【LLM API Request Failed: {e}】"}
    except Exception as e:
        yield {'type': 'error', 'content': f"\n【An unexpected error occurred during LLM call: {e}】"}