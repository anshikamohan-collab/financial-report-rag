from groq import Groq
from document_processor import retrieve_relevant_chunks
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def answer_question(collection_name, question):
    relevant_chunks = retrieve_relevant_chunks(collection_name, question)
    context = "\n\n".join(relevant_chunks)
    prompt = f"""You are a financial analyst assistant. Answer the question based only on the provided context from the company's 10-K filing.
If the answer is not in the context, say "I could not find that information in the filing."

Context:
{context}

Question: {question}

Answer:"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

        