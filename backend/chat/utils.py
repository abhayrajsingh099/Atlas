import os
from google import genai

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def generate_embedding(question):
    response = client.models.embed_content(
        model="models/gemini-embedding-2",
        contents=question
    )

    return response.embeddings[0].values

def generate_answer(context, question):
    prompt = f"""
        Answer only using the provided context.

        If the answer cannot be found in the context,
        say:

        "I could not find that information in the uploaded documents."

        Context:
        {context}

        Question:
        {question}
    """
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
    except Exception as e:
        return e

    return response.text