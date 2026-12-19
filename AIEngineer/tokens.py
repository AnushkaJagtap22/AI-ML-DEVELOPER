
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
prompt1 = "HI!"
prompt2 = "Explain time travel in detail."
prompt3 =  "Write a 1000 word essay on the history of AI."

for prompt in [prompt1, prompt2, prompt3]:
    message = {
        "role": "user",
        "content": prompt
    }


messages = [message]

# Generate response
response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=2,
)
usage = response.usage
print(f"Prompt tokens: {usage.prompt_tokens}, Completion tokens: {usage.completion_tokens}, Total tokens: {usage.total_tokens}")

# Print only the LLM response
#print(response.choices[0].message.content)



