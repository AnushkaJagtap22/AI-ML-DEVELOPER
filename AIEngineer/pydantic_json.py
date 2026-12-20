import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, ValidationError

# Load API key from .env
load_dotenv()

myapikey = os.getenv("GroqAPI")
if not myapikey:
    raise ValueError("GroqAPI environment variable not set")

# Initialize Groq client
client = Groq(api_key=myapikey)
model = "openai/gpt-oss-120b"

# Structured output format
class Ticket(BaseModel):
    name: str
    device: str
    address: str
    phone_number: str
    email_address: str

schema = Ticket.model_json_schema()

system_prompt = f"""
Extract personal information strictly from the text and return it in valid JSON matching this schema:
{schema}
"""

# Input text & prompt
text = (
    "My name is Anushka. I have an iPhone which is not working properly. "
    "My address is 123 Main Street, New York, NY 10001. "
    "My phone number is (555) 123-4567. "
    "My email address is anushka@example.com."
)

prompt = f"""This is a customer support request.
Please extract the following information from the text: name, device, address, phone number, and email address.

Text:
{text}"""

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": prompt},
]

# Generate response
response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=0,
    response_format={"type": "json_object"},
)

answer = response.choices[0].message.content

# Validate and parse directly into the Pydantic model
try:
    ticket = Ticket.model_validate_json(answer)
    print(ticket.name)
    print(ticket.device)
    print(ticket.address)
    print(ticket.phone_number)
    print(ticket.email_address)
except ValidationError as e:
    print("Failed to validate LLM output against Ticket schema:", e)