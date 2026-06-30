import os
import cohere
import chromadb
import PyPDF2
import bleach
from dotenv import load_dotenv

load_dotenv()

# Initialize Cohere and ChromaDB
co = cohere.Client(os.getenv("COHERE_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("documents")

def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text()
    return text

def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def upload_document(file_path, filename):
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
    elif filename.endswith(".txt"):
        text = extract_text_from_txt(file_path)
    else:
        return False

    # Split text into chunks
    chunks = [text[i:i+500] for i in range(0, len(text), 500)]

    # Save chunks to ChromaDB with filename as metadata
    for i, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk],
            ids=[f"{filename}_{i}"],
            metadatas=[{"source": filename}]
        )
    return True

def delete_document(filename):
    try:
        # Get all IDs for this document
        results = collection.get(
            where={"source": filename}
        )
        if results["ids"]:
            collection.delete(ids=results["ids"])
            return True
        return False
    except Exception as e:
        print("Delete error:", str(e))
        return False

def get_uploaded_files():
    try:
        results = collection.get()
        # Get unique filenames from metadata
        files = list(set([
            m["source"] for m in results["metadatas"]
            if m and "source" in m
        ]))
        return files
    except Exception as e:
        print("Get files error:", str(e))
        return []

def get_rag_response(question):
    try:
        # ✅ XSS protection
        question = bleach.clean(question)

        # Search ChromaDB for relevant chunks
        results = collection.query(
            query_texts=[question],
            n_results=3
        )

        if not results["documents"][0]:
            return {
                "answer": "No documents uploaded yet! Please upload a document first.",
                "source": None
            }

        # Get context and source
        context = " ".join(results["documents"][0])
        sources = list(set([
            m["source"] for m in results["metadatas"][0]
            if m and "source" in m
        ]))

        # Ask Cohere with context
        response = co.chat(
            message=question,
            preamble=f"Answer based on this context: {context}",
            model="command-r-plus-08-2024"
        )

        return {
            "answer": response.text,
            "source": sources
        }

    except Exception as e:
        print("RAG Error:", str(e))
        return {
            "answer": f"Error: {str(e)}",
            "source": None
        }