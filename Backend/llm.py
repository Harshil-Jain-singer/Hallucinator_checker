from google import genai
from dotenv import load_dotenv
import os

# Load API Key
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# ----------------------------------------------------
# Generate AI Answer
# ----------------------------------------------------
def get_ai_answer(question: str):

    prompt = f"""
You are a factual AI assistant.

Answer ONLY the user's question.

Rules:
- Maximum 3 sentences.
- No markdown.
- No bullet points.
- No headings.
- Be concise and factual.

Question:
{question}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text.strip()

    except Exception as e:
        return f"Error: {e}"
    
def generate_search_queries(question: str, ai_answer: str) -> list[str]:
    prompt = f"""
You are a search query generator for a fact-checking system.

Given a question and an AI-generated answer, generate 2 to 3 short, specific search queries
that would help verify the factual claims in the answer.

Rules:
- Each query must be 3 to 6 words.
- Queries must be specific, not general.
- Return ONLY the queries, one per line.
- No numbering. No explanation.

Question: {question}
Answer: {ai_answer}
"""
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        lines = response.text.strip().split("\n")
        return [line.strip() for line in lines if line.strip()][:3]
    except Exception:
        return [question]  # Fallback to the original question


# ----------------------------------------------------
# Extract Main Topic
# ----------------------------------------------------
def extract_topic(question: str):

    prompt = f"""
Extract ONLY the main topic from the following question.

Rules:
- Return ONLY the topic.
- Maximum 3 words.
- No explanation.
- No punctuation.

Examples:

Question: Who invented Python?
Answer: Python

Question: What is Artificial Intelligence?
Answer: Artificial Intelligence

Question: Why do people make money?
Answer: Money

Question: What causes Global Warming?
Answer: Global Warming

Question:
{question}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text.strip()

    except Exception:
        return question