
import ollama

print("================================")
print("       MON PREMIER AGENT IA")
print("================================")

response = ollama.chat(
    model="llama3.2",
    messages=[
        {
            "role": "user",
            "content": "Bonjour ! Présente-toi et explique-moi ce qu'est un agent IA."
        }
    ]
)

print("\nRéponse de mon IA :")
print(response.message.content)
