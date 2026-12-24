
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

EMBEDDING_MODEL = "gemini-embedding-001"
GENERATION_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_DIMENSIONS = 768


def get_gemini_client():
    """Create a Gemini client using the API key from .env."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from the environment.")

    return genai.Client(api_key=api_key)


def generate_embedding(
    text: str,
    task_type: str = "RETRIEVAL_DOCUMENT",
) -> list[float]:
    """Generate an embedding for document text or a search query."""
    if not text.strip():
        raise ValueError("Text cannot be empty.")

    client = get_gemini_client()

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBEDDING_DIMENSIONS,
        ),
    )

    return response.embeddings[0].values


def generate_response(question: str, context: str) -> str:
    """Generate an answer using the retrieved document context."""
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    client = get_gemini_client()

    prompt = f"""
    Answer the question using only the provided document context.

    If the answer is not available in the context, say:
    "I could not find the answer in the uploaded documents."

    Document context:
    {context}

    Question:
    {question}
    """

    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
