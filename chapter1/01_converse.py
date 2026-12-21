
import boto3

# Bedrock Runtimeクライアントを作成
client = boto3.client(
    "bedrock-runtime",
    region_name="ap-northeast-1"
)

# Converse APIでモデルを呼び出す
response = client.converse(
    modelId="jp.anthropic.claude-sonnet-4-6",
    messages=[
        {
            "role": "user",
            "content": [
                {"text": "こんにちは"}
            ]
        }
    ],
    inferenceConfig={"maxTokens": 256}
)

# AIの回答を出力
print(response["output"]["message"]["content"][0]["text"])
