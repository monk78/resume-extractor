from datetime import date
from pathlib import Path
from ollama import chat
from pydantic import BaseModel, Field, ValidationError
import json


class Resume(BaseModel):
    name: str
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    phone: str
    skills: list[str]
    career_start_year: int = Field(ge=1960, le=date.today().year)


SYSTEM_PROMPT = (
    "Extract the person's details from the resume text. "
    "career_start_year is the year of the person's earliest job, even if newer jobs are listed first. "
    "Reply with JSON only, using the keys: name, email, phone, skills, career_start_year."
)


def extract(text, use_format=True, max_tries=3):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": text},
    ]
    for attempt in range(1, max_tries + 1):
        response = chat(
            model="llama3.2",
            messages=messages,
            format=Resume.model_json_schema() if use_format else None,
            options={"temperature": 0},
        )
        answer = response.message.content
        try:
            return Resume.model_validate_json(answer)
        except ValidationError as error:
            print(f"Try {attempt} failed:\n{error}\n")
            messages.append({"role": "assistant", "content": answer})
            messages.append({
                "role": "user",
                "content": f"Your answer broke these rules:\n{error}\nReply again with corrected JSON only.",
            })
    raise RuntimeError(f"No valid answer after {max_tries} tries")


EXPECTED_START_YEAR = {
    "01_rahul.txt": 2019,
    "02_priya.txt": 2021,
    "03_arjun.txt": 2016,
    "04_sneha.txt": 2018,
    "05_mohammed.txt": 2017,
    "06_ananya.txt": 2025,
    "07_vikram.txt": 2014,
    "08_fatima.txt": 2020,
    "09_karthik.txt": 2015,
    "10_neha.txt": 2020,
}

valid = 0
correct = 0
results = []

for path in sorted(Path("resumes").glob("*.txt")):
    print(f"\n=== {path.name} ===")
    text = path.read_text()
    try:
        resume = extract(text)
    except RuntimeError as error:
        print("Gave up:", error)
        continue
    valid += 1
    years = date.today().year - resume.career_start_year
    print(resume)
    print("Years of experience:", years)
    results.append({"file": path.name, **resume.model_dump(), "years_of_experience": years})
    if resume.career_start_year == EXPECTED_START_YEAR[path.name]:
        correct += 1
    else:
        print(f"WRONG start year, expected {EXPECTED_START_YEAR[path.name]}")

print(f"\nValid JSON: {valid}/10")
print(f"Correct start year: {correct}/10")
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

print("Saved to results.json")