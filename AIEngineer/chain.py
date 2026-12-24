
import os
from dotenv import load_dotenv
from groq import Groq

# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

myapikey = os.getenv("GroqAPI")

if not myapikey:
    raise ValueError("GroqAPI environment variable not set")

# Initialize Groq client
client = Groq(api_key=myapikey)

# Model
model="llama-3.3-70b-versatile"

# ==========================================
# 2. INPUT DATA
# ==========================================

JD = """
We are hiring a Backend Python Developer.

Requirements:
- Strong Python
- FastAPI or Django
- PostgreSQL
- Docker
- AWS
- REST APIs
- 2+ years of experience
"""

RESUME = """
Name: Rahul Sharma

Experience:
3 years as a Software Developer.

Skills:
Python, FastAPI, MySQL, Docker,
REST APIs, Git

Projects:
Built a food delivery backend using
FastAPI and MySQL.

Deployed applications using Docker.
"""


# ==========================================
# 3. LLM FUNCTION
# ==========================================

def ask_llm(system_prompt, user_prompt):

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0
        )

        return response.choices[0].message.content

    except Exception as e:
        print(f"Groq API Error: {e}")
        return None


# ==========================================
# 4. STEP 1: RESUME SKILL EXTRACTION
# ==========================================

def step1_resume_extract(resume):

    print("\n========== STEP 1: RESUME EXTRACTION ==========")

    system_prompt = """
    You are an expert technical HR assistant.

    Extract all technical skills explicitly mentioned
    in the candidate's resume.

    Rules:
    - Do not invent skills.
    - Do not infer skills from project descriptions.
    - Avoid duplicate skills.
    - Return only comma-separated skills.
    - Do not include explanations.
    """

    user_prompt = f"""
    Extract technical skills from this resume:

    {resume}
    """

    return ask_llm(system_prompt, user_prompt)


# ==========================================
# 5. STEP 2: JOB DESCRIPTION EXTRACTION
# ==========================================

def step2_JD_extract(jd_text):

    print("\n========== STEP 2: JD EXTRACTION ==========")

    system_prompt = """
    You are an expert technical HR assistant.

    Extract all technical skills and experience
    requirements explicitly mentioned in the job description.

    Rules:
    - Do not invent requirements.
    - Include programming languages, frameworks,
      databases, cloud platforms and tools.
    - Include experience requirements.
    - Avoid duplicates.
    - Return only comma-separated requirements.
    """

    user_prompt = f"""
    Extract requirements from this job description:

    {jd_text}
    """

    return ask_llm(system_prompt, user_prompt)


# ==========================================
# 6. STEP 3: RESUME AND JD MATCHING
# ==========================================

def step3_match(candidate, jd_skills):

    print("\n========== STEP 3: RESUME MATCHING ==========")

    system_prompt = """
    You are an experienced technical recruiter.

    Compare the candidate's skills with the job
    description requirements.

    Evaluate:
    1. Matching skills.
    2. Missing skills.
    3. Relevant experience.
    4. Overall technical suitability.

    Scoring:
    - Score must be between 1 and 100.
    - Consider skill coverage and experience.
    - Do not give credit for skills not mentioned.
    - Do not assume missing skills are present.

    Provide the result in this format:

    Match Score: XX/100

    Matching Skills:
    - ...

    Missing Skills:
    - ...

    Experience Evaluation:
    ...

    Verdict:
    Good Fit / Partial Fit / Not a Fit

    Reason:
    ...
    """

    user_prompt = f"""
    JOB DESCRIPTION REQUIREMENTS:
    {jd_skills}

    CANDIDATE SKILLS:
    {candidate}

    Compare the candidate against the requirements.
    """

    return ask_llm(system_prompt, user_prompt)


# ==========================================
# 7. MAIN EXECUTION
# ==========================================

def main():

    # Step 1: Extract resume skills
    candidate = step1_resume_extract(RESUME)

    if not candidate:
        print("Resume extraction failed.")
        return

    print("\nCandidate Skills:")
    print(candidate)

    # Step 2: Extract JD requirements
    jd_skills = step2_JD_extract(JD)

    if not jd_skills:
        print("JD extraction failed.")
        return

    print("\nJD Requirements:")
    print(jd_skills)

    # Step 3: Match candidate and JD
    result = step3_match(candidate, jd_skills)

    if not result:
        print("Resume matching failed.")
        return

    print("\n========== FINAL MATCHING RESULT ==========")
    print(result)


if __name__ == "__main__":
    main()
