import ollama

print("Connecting to Ollama...")

response = ollama.chat(
    model="gemma3",
    messages=[
        {
            "role": "user",
            "content": "Say hello in one sentence."
        }
    ]
)

print("\nAI Response:")
print(response.message.content)