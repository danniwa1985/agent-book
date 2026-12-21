import boto3

# Bedrock Runtimeクライアントを作成
client = boto3.client(
    "bedrock-runtime",
    region_name="ap-northeast-1"
)


streaming_response = client.converse_stream(
    # 前回成功した modelId と同じ値にしてください
    modelId="us.anthropic.claude-sonnet-4-6",
    messages=[
        {
            "role": "user",
            "content": [
                {"text": "日本の四季をテーマにしたポエムを作って"}
            ],
        }
    ],
)

# 届いたテキストを順番に表示
for chunk in streaming_response["stream"]:
    if "contentBlockDelta" in chunk:
        delta = chunk["contentBlockDelta"]["delta"]
        if "text" in delta:
            print(delta["text"], end="", flush=True)

print()