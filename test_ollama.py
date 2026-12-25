import ollama

response = ollama.chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": "Explain what a flight search assistant does in one sentence."
        }
    ]
)

print(response.message.content)