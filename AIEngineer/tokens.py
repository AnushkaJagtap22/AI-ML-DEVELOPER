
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
role = "user"
prompt = "Suggest a brand name for a new product that is a smartwatch designed for fitness enthusiasts."

message_system = {
        "role": "system",
        "content": "You are a brand manager who suggests brand names for new products. "
    }


message = {
        "role": "user",
        "content": prompt
    }


messages = [message_system,message]

# Generate response
response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=2,
)

# Print only the LLM response
print(response.choices[0].message.content)
