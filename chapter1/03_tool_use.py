import math

import boto3


# 東京リージョンのBedrock Runtimeクライアント
client = boto3.client(
    "bedrock-runtime",
    region_name="ap-northeast-1",
)

# 日本国内の推論プロファイル（処理先は東京または大阪）
MODEL_ID = "jp.anthropic.claude-sonnet-4-6"


# 円の面積を計算するツール
def circle_area_tool(radius: float) -> str:
    area = math.pi * radius**2
    return f"{area:.10f}"


# ツール名とPython関数の対応
tool_list = {
    "circle_area_tool": circle_area_tool,
}

# モデルに渡すツール定義
tool_spec = {
    "toolSpec": {
        "name": "circle_area_tool",
        "description": "円の半径から面積を計算するツール",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "radius": {
                        "type": "number",
                        "description": "円の半径（cm）",
                    }
                },
                "required": ["radius"],
            }
        },
    }
}

# ユーザーの質問
messages = [
    {
        "role": "user",
        "content": [
            {
                "text": "半径3センチと半径7センチの円の面積を教えて"
            }
        ],
    }
]

# ツール実行要求がなくなるまで繰り返す
while True:
    response = client.converse(
        modelId=MODEL_ID,
        messages=messages,
        toolConfig={"tools": [tool_spec]},
        inferenceConfig={"maxTokens": 1024},
    )

    assistant_message = response["output"]["message"]

    # モデルの応答を会話履歴に追加
    messages.append(assistant_message)

    tool_requests = []

    for content in assistant_message["content"]:
        if "text" in content:
            print(content["text"])

        if "toolUse" in content:
            tool_requests.append(content["toolUse"])

    # ツール実行要求がなければ終了
    if not tool_requests:
        break

    tool_results = []

    for tool_use in tool_requests:
        tool_use_id = tool_use["toolUseId"]
        tool_name = tool_use["name"]
        tool_input = tool_use["input"]

        print(f"\nツール名: {tool_name}")
        print(f"入力: {tool_input}")

        # 指定されたPython関数を実行
        try:
            tool = tool_list[tool_name]
            result = tool(**tool_input)

            print(f"計算結果: {result}\n")

            tool_results.append(
                {
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"text": result}],
                    }
                }
            )
        except Exception as error:
            tool_results.append(
                {
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"text": str(error)}],
                        "status": "error",
                    }
                }
            )

    # 計算結果を会話履歴に追加し、次の呼び出しでモデルへ返す
    messages.append(
        {
            "role": "user",
            "content": tool_results,
        }
    )