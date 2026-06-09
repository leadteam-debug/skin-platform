#!/usr/bin/env python3
"""
Ingest expert textbooks and technical documents into ChromaDB
Creates two vector databases:
- DB A: Physics & Engineering Theory (for DeepSeek R1)
- DB B: UI Code Standards (for Qwen 2.5)
"""

import os
import sys
from pathlib import Path
from typing import List, Dict
import hashlib

# LangChain imports
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Configuration
OLLAMA_BASE = "http://localhost:11434"
EMBEDDINGS_MODEL = "bge-m3:latest"  # Best for technical documents

# Knowledge base paths - UPDATE THESE WITH YOUR ACTUAL PATHS
KNOWLEDGE_PATHS = {
     "anna_technical": "/mnt/c/Users/moust/Desktop/anna-technical PV Solar",
    # Add more: "dijkstra": "/path/to/dijkstra.pdf",
    # Add more: "yescombe": "/path/to/yescombe.pdf",
}

# Output directories for vector DBs
DB_THEORY_PATH = Path("./data/vector_db/theory")      # For DeepSeek R1
DB_UI_PATH = Path("./data/vector_db/ui")              # For Qwen 2.5

# Create directories
DB_THEORY_PATH.mkdir(parents=True, exist_ok=True)
DB_UI_PATH.mkdir(parents=True, exist_ok=True)

def get_file_hash(filepath: Path) -> str:
    """Get file hash to avoid re-processing"""
    if not filepath.exists():
        return ""
    with open(filepath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:16]

def load_documents():
    """Load all PDF and text documents from knowledge paths"""
    documents = []
    
    for name, path in KNOWLEDGE_PATHS.items():
        path_obj = Path(path)
        
        if not path_obj.exists():
            print(f"⚠️ Warning: {name} not found at {path}")
            continue
        
        print(f"📚 Loading: {name}")
        
        if path_obj.is_file() and path_obj.suffix.lower() == '.pdf':
            try:
                loader = PyPDFLoader(str(path_obj))
                docs = loader.load()
                # Add metadata
                for doc in docs:
                    doc.metadata['source'] = name
                    doc.metadata['source_type'] = 'book'
                documents.extend(docs)
                print(f"   ✅ Loaded {len(docs)} pages from {path_obj.name}")
            except Exception as e:
                print(f"   ❌ Error loading PDF: {e}")
                
        elif path_obj.is_dir():
            # Load all PDFs in directory
            for pdf_file in path_obj.glob("*.pdf"):
                try:
                    loader = PyPDFLoader(str(pdf_file))
                    docs = loader.load()
                    for doc in docs:
                        doc.metadata['source'] = name
                        doc.metadata['source_type'] = 'collection'
                        doc.metadata['filename'] = pdf_file.name
                    documents.extend(docs)
                    print(f"   ✅ Loaded {len(docs)} pages from {pdf_file.name}")
                except Exception as e:
                    print(f"   ❌ Error loading {pdf_file.name}: {e}")
    
    print(f"\n📊 Total documents loaded: {len(documents)}")
    return documents

def chunk_documents(documents, chunk_size=1500, chunk_overlap=200):
    """Split documents into smaller chunks for embedding"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
        length_function=len,
    )
    
    chunks = text_splitter.split_documents(documents)
    print(f"📦 Created {len(chunks)} chunks from {len(documents)} documents")
    return chunks

def classify_chunk(chunk) -> str:
    """Classify chunk as theory (for DeepSeek) or UI (for Qwen)"""
    content = chunk.page_content.lower()
    metadata = chunk.metadata
    
    # Theory content contains: formulas, standards, engineering principles
    theory_keywords = ['formula', 'equation', 'calculation', 'standard', 'iec', 
                       'gevorkian', 'pvlib', 'efficiency', 'thermal', 'irradiance',
                       'kwh', 'w/m²', 'degradation', 'soiling', 'albedo']
    
    # UI content contains: components, styling, layout
    ui_keywords = ['component', 'react', 'css', 'glass', 'layout', 'button',
                   'sidebar', 'dossier', 'navigation', 'modal', 'popup']
    
    theory_score = sum(1 for kw in theory_keywords if kw in content)
    ui_score = sum(1 for kw in ui_keywords if kw in content)
    
    if 'book' in metadata.get('source_type', ''):
        return 'theory'  # Books are theory by default
    elif ui_score > theory_score:
        return 'ui'
    else:
        return 'theory'

def create_vector_dbs(chunks):
    """Create two separate vector databases"""
    
    embeddings = OllamaEmbeddings(
        base_url=OLLAMA_BASE,
        model=EMBEDDINGS_MODEL
    )
    
    theory_chunks = []
    ui_chunks = []
    
    for chunk in chunks:
        category = classify_chunk(chunk)
        if category == 'theory':
            theory_chunks.append(chunk)
        else:
            ui_chunks.append(chunk)
    
    print(f"\n🔬 Theory chunks (for DeepSeek R1): {len(theory_chunks)}")
    print(f"🎨 UI chunks (for Qwen 2.5): {len(ui_chunks)}")
    
    # Create theory database
    if theory_chunks:
        print("\n📚 Creating Theory Database (Physics & Engineering)...")
        theory_db = Chroma.from_documents(
            documents=theory_chunks,
            embedding=embeddings,
            persist_directory=str(DB_THEORY_PATH)
        )
        print(f"   ✅ Theory DB created at {DB_THEORY_PATH}")
    else:
        print("⚠️ No theory chunks found")
    
    # Create UI database
    if ui_chunks:
        print("\n🎨 Creating UI Database (Code Standards)...")
        ui_db = Chroma.from_documents(
            documents=ui_chunks,
            embedding=embeddings,
            persist_directory=str(DB_UI_PATH)
        )
        print(f"   ✅ UI DB created at {DB_UI_PATH}")
    else:
        print("⚠️ No UI chunks found")
    
    return theory_chunks, ui_chunks

def main():
    print("=" * 70)
    print("📚 SKIN Expert Library Ingestion")
    print("   Creating vector databases for DeepSeek R1 (Theory) and Qwen 2.5 (UI)")
    print("=" * 70)
    
    # Load documents
    documents = load_documents()
    
    if not documents:
        print("\n❌ No documents found! Please update KNOWLEDGE_PATHS with your file locations.")
        print("\n📁 Expected locations:")
        for name, path in KNOWLEDGE_PATHS.items():
            print(f"   - {name}: {path}")
        return
    
    # Chunk
    chunks = chunk_documents(documents)
    
    # Create vector databases
    theory_chunks, ui_chunks = create_vector_dbs(chunks)
    
    print("\n" + "=" * 70)
    print("✅ Ingestion Complete!")
    print("=" * 70)
    print(f"\n📁 Theory DB: {DB_THEORY_PATH}")
    print(f"📁 UI DB: {DB_UI_PATH}")
    print("\n🚀 Next: Run the orchestrator with RAG enabled")

if __name__ == "__main__":
    main()
