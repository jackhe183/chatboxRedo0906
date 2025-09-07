# 文件名：llm_testSiliconFlow.py

import requests
import json
import sys  # 引入 sys 用于 flush


def llm_call(_model, _prompt):
    """
    调用 SiliconFlow API，以生成器（Generator）形式返回流式响应内容。
    """

    url = "https://api.siliconflow.cn/v1/chat/completions"

    payload = {
        "model": _model,
        "thinking_budget": 4096,
        "top_p": 0.7,
        "stream": True,  # 启用流式传输
        "messages": [
            {
                "content": _prompt,
                "role": "user"
            }
        ]
    }
    # 警告：请务必替换为您自己的有效密钥
    headers = {
        "Authorization": "Bearer sk-xjfkcbhkqyognkrgsgldlgcboubdululbrzzflvnxglofmfg",
        "Content-Type": "application/json"
    }

    # 注意：requests.post 中必须设置 stream=True 来处理流式响应
    try:
        response = requests.post(url, json=payload, headers=headers, stream=True)
        response.raise_for_status()  # 检查HTTP错误（例如4xx或5xx）

        # 遍历流式响应的每一行
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')

                # SiliconFlow/OpenAI 兼容流格式以 "data: " 开头
                if decoded_line.startswith('data: '):
                    json_str = decoded_line[6:].strip()

                    if json_str == '[DONE]':
                        break

                    try:
                        data = json.loads(json_str)
                        # 提取内容块
                        content = data.get("choices", [{}])[0].get("delta", {}).get(
                            "content", "")

                        if content:
                            # 关键：使用 yield 返回内容块
                            yield content

                    except json.JSONDecodeError:
                        # 忽略非标准或解析错误的行
                        continue

    except requests.exceptions.RequestException as e:
        # 处理网络或请求错误
        error_message = f"API请求失败: {e}"
        print(error_message, file=sys.stderr)
        yield error_message  # 将错误信息作为输出返回
    except Exception as e:
        # 处理其他未知错误
        error_message = f"发生未知错误: {e}"
        print(error_message, file=sys.stderr)
        yield error_message


if __name__ == '__main__':
    prompt = "请用中文简短介绍一下 Python 中的生成器是什么？"
    model = "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B"

    print("--- 模型开始输出 ---")
    # 遍历生成器，打印结果
    for chunk in llm_call(model, prompt):
        print(chunk, end='', flush=True)

    print("\n--- 输出结束 ---")
