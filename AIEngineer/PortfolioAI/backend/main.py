from fastapi import FastAPI
from pathlib import Path
from pypdf import PdfReader
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import os
import json

app = FastAPI()

load_dotenv()
my_api_key = os.getenv("GROQAPI")

if not my_api_key:
    raise ValueError("GROQAPI environment variable is not set.")

client = Groq(api_key=my_api_key)
model = 'openai/gpt-oss-120b'


#pdf extraction
def read_pdf(file_path: Path):

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text

def parse_resume(resume_text):
    system_prompt = f'''
    You are an expert resume parser.

    Extract structured information from resumes based on its meaning and context , not only based in exact section headings.

    Different resumes may have different formats and structures, so you need to be flexible and adaptable in your parsing approach.

    For example:
    -Experience
    -Professional Experience
    -Work History
    -Employment
    -Internships

    These may all contain relevant experience.
    
    Skills may also appear in skills sections , work experince , internships , or projects.

    Return only valid matching JSON schema.

    {resume_schema}
     
    Important Rules:

    1. Do not invent any information that is not present in the resume.
    2. If a value is not available in the resume, return an empty list.
    3. If a list has no values, return an empty list.
    4. Include internship information in the experiences list.
    5. Extract skills  mentioned across the entire resume.

    '''

    user_prompt = f'''
    Parse the following resume :
    {resume_text}
    '''

    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

class Experience(BaseModel):
    company : str | None = None
    role : str | None = None
    duration : str | None = None
    description : str | None = None
    skills_used : list[str] = []

class Resume(BaseModel):
    name : str | None = None
    email : str | None = None
    phone : str | None = None
    total_experience : float | None = None
    skills : list[str] = []
    experiences : list[Experience] = []
    education : list[str] = []
    projects : list[str] = []
    certifications : list[str] = []

resume_schema = Resume.model_json_schema()

class ChatRequest(BaseModel):
    question : str

def ask_candidate(question: str, resume: Resume):

    system_prompt = f"""
You are an AI assistant representing a job candidate.

Below is everything you know about the candidate.

{resume.model_dump_json(indent=2)}

Rules:

1. Answer only using this information.

2. Never hallucinate.

3. If information is unavailable,
say

"I don't have enough information to answer that."

4. Be professional.

5. Answer as if HR is interviewing this candidate.
"""

    response = client.chat.completions.create(

        model=model,

        messages=[

            {
                "role":"system",
                "content":system_prompt
            },

            {
                "role":"user",
                "content":question
            }

        ]

    )

    return response.choices[0].message.content


@app.get("/")
def home():
    resume_text = read_pdf(Path("AnushkaJagtap_RESUME.pdf"))
    resume = parse_resume(resume_text)
    print(resume.model_dump_json(indent=2))
    return{
        "message" : "Resume Parsed"
    }

@app.post("/chat")
def chat(request: ChatRequest):
    resume_text = read_pdf(Path("AnushkaJagtap_RESUME.pdf"))
    resume = parse_resume(resume_text)
    answer = ask_candidate(request.question,resume)
    return{
        "answer": answer
    }