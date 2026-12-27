import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key=os.getenv("GroqAPI")

if not my_api_key:
    raise ValueError("Incorrect API key")

client=Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"

#step 1 knowledge base
knowledge_base = {
    "age" : "The age of Anushka is 21 years .",
    "net worth" : "The net worth of Anushka is 0Ruppees"
}

#step 2 Retrieval
def retrieve(question):
    question = question.lower()
    if("age" in question):
        return knowledge_base['age']
    elif ("net worth" in question):
        return knowledge_base["net worth"]
    else:
        return None

def ask_llm(question):
    context = retrieve(question)
    sys_prompt = f"""Answer in one line only. Answer only based on this context . Do not halliculate.
    Context : {context}"""
    system_message = {
        "role" : "system",
        "content": sys_prompt
    }
    message = {
        "role" : "user",
        "content": question
    }
    messages = [system_message,message]
    response = client.chat.completions.create(model=model,messages=messages)
    answer = response.choices[0].message.content
    return answer

question = "How rich is ANushka? "
print(ask_llm(question))