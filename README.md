# Resume Extractor

Turns messy resume text into clean, checked JSON using a local AI model (Llama 3.2 with Ollama).

## How it works
1. Reads every resume in the resumes folder
2. Asks the model for JSON that matches a Pydantic schema
3. If a rule is broken, sends the error back to the model and retries, up to 3 times
4. Calculates years of experience in Python, not with the AI
5. Scores the result against known answers and saves results.json

## Results
On 10 made-up resumes: valid JSON 10/10, correct start year 10/10.
The start year score was 9/10 until the prompt said to use the earliest job.

## Run it
Install uv and Ollama, then run:
- ollama pull llama3.2
- uv run main.py

## What I learned
Structured output, Pydantic validation, retries with feedback, and why valid data can still be wrong.