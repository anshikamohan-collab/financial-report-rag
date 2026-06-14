# 📊 Financial Report RAG Analyzer

An AI-powered chatbot that lets you chat with any public company's latest 10-K annual filing using RAG (Retrieval Augmented Generation).

## What it does
- Fetches real 10-K filings directly from SEC EDGAR for any public company
- Chunks and embeds the document using sentence-transformers
- Stores embeddings in ChromaDB for semantic search
- Answers questions about the filing using Groq (LLaMA 3.3)

## Tech Stack
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Vector Database:** ChromaDB
- **Embeddings:** sentence-transformers (all-MiniLM-L6-v2)
- **LLM:** Groq (LLaMA 3.3 70b)
- **Data:** SEC EDGAR (free, no API key needed)

## How to run locally

1. **Clone the repo**
   git clone https://github.com/anshikamohan-collab/financial-report-rag.git
   cd financial-report-rag

2. **Create and activate virtual environment**
   On Windows:
   python -m venv venv
   venv\Scripts\activate
   On Mac/Linux:
   python -m venv venv
   source venv/bin/activate

3. **Install dependencies**
   pip install -r requirements.txt

4. **Create a `.env` file** with your Groq API key
   GROQ_API_KEY=your_groq_key_here
   Get your free API key at: https://console.groq.com

5. **Start the FastAPI backend**
   uvicorn main:app --reload

6. **Start the Streamlit frontend** in a new terminal
   streamlit run app.py

7. Open your browser and go to http://localhost:8501
