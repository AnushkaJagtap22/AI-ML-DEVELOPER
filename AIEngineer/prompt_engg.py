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

def llm_ans(prompt):
    message = {
        "role" : "user",
        "content" : prompt
    }
    messages = [message]
    response = client.chat.completions.create(model=model , messages=messages)
    ans = response.choices[0].message.content
    print(ans)

bad_prompt = f'''
    This is a user complaint.
    My laptop is not working.
    Classify this.
'''

print("*********************")
print(llm_ans(bad_prompt))

good_prompt = f'''
    You are a support assistant at a mobile/laptop company .

    TASK :
    You have to classify the issue in a category

    CONSTRAINT:
    Classify the issue in one of the 3 categories only : Billing , Technical , Return

    OUTPUT FORMAT:
    Your answer should be in one word only which should be from one of the given categories.

    ONE SHOT :
    For instance if a user says he wants a refund the category is Return.

    FALLBACK :
    If the issue is unrelated to any if the given constarints return None.

    This is a user complaint:
    My Laptop is not working.
'''

print("\n*********************\n")
print(llm_ans(good_prompt))