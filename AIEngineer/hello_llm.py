
import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env
load_dotenv()

myapikey = os.getenv("GroqAPI")

if not myapikey:
    raise ValueError("GroqAPI environment variable not set")

# Initialize Groq client
client = Groq(api_key=myapikey)

# Model
model = "openai/gpt-oss-120b"

# Prompt
prompt = "Do you know Salman Khan?"

messages = [
    {
        "role": "user",
        "content": prompt
    }
]

# Generate response
response = client.chat.completions.create(
    model=model,
    messages=messages
)

# Print only the LLM response
print(response.choices[0].message.content)
