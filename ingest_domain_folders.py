#!/usr/bin/env python3
"""
SKIN Domain-Specific Ingestion
Reads documents from pre-organized folders:
- Legal, Technical, Program-Management, Cyber-Infra, DataCenter, Commercial, Business

Usage: python3 ingest_domain_folders.py
"""

import os
import sys
import time
import shutil
from pathlib import Path
from typing import Dict, List
from datetime import datetime

from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# ============================================================
# CONFIGURATION
# ============================================================

# Source data folders (your organized structure)
SOURCE_BASE = Path("/mnt/c/Users/moust/Desktop/DataSource")

# Map folder names to database paths
DOMAIN_CONFIG = {
    "Legal": {
        "source_path": SOURCE_BASE / "Legal",
        "db_path": "./data/vector_db/legal",
        "description": "Contracts, PPA, EPC, clauses, compliance"
    },
    "Technical": {
        "source_path": SOURCE_BASE / "Technical",
        "db_path": "./data/vector_db/technical",
        "description": "Solar PV, Gevorkian, NREL, IEC standards"
    },
    "Program-Management": {
        "source_path": SOURCE_BASE / "Program-Management",
        "db_path": "./data/vector_db/program_mgmt",
        "description": "Construction schedules, CPM, logistics"
    },
    "Cyber-Infra": {
        "source_path": SOURCE_BASE / "Cyber-Infra",
        "db_path": "./data/vector_db/cyber",
        "description": "NIST, IEC 62443, critical infrastructure"
    },
    "DataCenter": {
        "source_path": SOURCE_BASE / "DataCenter",
        "db_path": "./data/vector_db/datacenter",
        "description": "Data center energy, cooling, PUE"
    },
    "Commercial": {
        "source_path": SOURCE_BASE / "Commercial",
        "db_path": "./data/vector_db/commercial",
        "description": "Tariffs, market analysis, PPA pricing"
    },
    "Business": {
        "source_path": SOURCE_BASE / "Business",
        "db_path": "./data/vector_db/business",
        "description": "DFI, World Bank, ESG, investment cases"
    },
}

# Processing settings
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150
BATCH_SIZE = 100

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def get_file_hash(filepath: Path) -> str:
    """Get file hash to track changes"""
    import hashlib
    with open(filepath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:16]

def load_documents_from_folder(folder_path: Path, domain_name: str) -> List:
    """Load all PDFs and text files from a folder"""
    documents = []
    
    # Supported extensions
    pdf_files = list(folder_path.glob("*.pdf"))
    txt_files = list(folder_path.glob("*.txt"))
    md_files = list(folder_path.glob("*.md"))
    
    all_files = pdf_files + txt_files + md_files
    
    if not all_files:
        print(f"   ⚠️ No documents found in {folder_path}")
        return documents
    
    for file_path in all_files:
        try:
            if file_path.suffix.lower() == '.pdf':
                loader = PyPDFLoader(str(file_path))
                docs = loader.load()
            elif file_path.suffix.lower() in ['.txt', '.md']:
                loader = TextLoader(str(file_path), encoding='utf-8')
                docs = loader.load()
            else:
                continue
            
            for doc in docs:
                doc.metadata['source'] = file_path.name
                doc.metadata['domain'] = domain_name
                doc.metadata['source_path'] = str(file_path)
                doc.metadata['ingested_at'] = datetime.now().isoformat()
            
            documents.extend(docs)
            print(f"   ✅ {file_path.name}: {len(docs)} pages")
            
        except Exception as e:
            print(f"   ❌ Error loading {file_path.name}: {e}")
    
    return documents

# ============================================================
# MAIN INGESTION
# ============================================================

def main():
    print("=" * 70)
    print("📚 SKIN Domain-Specific Ingestion")
    print("   Reading from pre-organized folders")
    print("=" * 70)
    
    # Verify source base exists
    if not SOURCE_BASE.exists():
        print(f"\n❌ ERROR: Source folder not found: {SOURCE_BASE}")
        print("   Please ensure your DataSource folder is at this location.")
        print("   Current location: /mnt/c/Users/moust/Desktop/DataSource")
        sys.exit(1)
    
    # Initialize embeddings (native HuggingFace - no Ollama for bulk)
    print("\n🔧 Initializing BGE-M3 embeddings...")
    print("   (First time downloads ~2GB model, may take 2-3 minutes)")
    
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("   ✅ Embedding model ready\n")
    
    # Process each domain
    total_chunks = 0
    total_documents = 0
    
    for domain_name, config in DOMAIN_CONFIG.items():
        source_path = config["source_path"]
        db_path = Path(config["db_path"])
        description = config["description"]
        
        print("=" * 60)
        print(f"📁 DOMAIN: {domain_name}")
        print(f"   📖 {description}")
        print(f"   📂 Source: {source_path}")
        print(f"   💾 Target DB: {db_path}")
        print("-" * 40)
        
        if not source_path.exists():
            print(f"   ⚠️ Source folder not found, skipping...")
            continue
        
        # Load documents
        print(f"\n📄 Loading documents...")
        documents = load_documents_from_folder(source_path, domain_name)
        
        if not documents:
            print(f"   ⚠️ No documents loaded for {domain_name}")
            continue
        
        total_documents += len(documents)
        
        # Chunk documents
        print(f"\n✂️ Chunking {len(documents)} documents...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ".", " ", ""],
            length_function=len,
        )
        chunks = text_splitter.split_documents(documents)
        print(f"   ✅ Created {len(chunks)} chunks")
        total_chunks += len(chunks)
        
        # Create/overwrite database
        print(f"\n🗄️ Creating vector database...")
        
        # Clear existing if any
        if db_path.exists():
            print(f"   ⚠️ Removing existing database...")
            shutil.rmtree(db_path)
        
        db_path.mkdir(parents=True, exist_ok=True)
        
        # Process in batches for progress visibility
        for i in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[i:i + BATCH_SIZE]
            
            Chroma.from_documents(
                documents=batch,
                embedding=embeddings,
                persist_directory=str(db_path)
            )
            
            percent = min(100, int((i + BATCH_SIZE) / len(chunks) * 100))
            print(f"   💾 Progress: {percent}% ({i + len(batch)}/{len(chunks)})")
        
        # Verify
        db_size = sum(f.stat().st_size for f in db_path.glob("**/*") if f.is_file()) / (1024 * 1024)
        print(f"   ✅ Complete! Database size: {db_size:.1f} MB")
    
    # Summary
    print("\n" + "=" * 70)
    print("✅ INGESTION COMPLETE")
    print("=" * 70)
    print(f"\n📊 Summary:")
    print(f"   Total documents processed: {total_documents}")
    print(f"   Total chunks created: {total_chunks}")
    print(f"   Domains processed: {len([c for c in DOMAIN_CONFIG if Path(c['db_path']).exists()])}")
    print("\n📁 Database locations:")
    for domain_name, config in DOMAIN_CONFIG.items():
        db_path = Path(config["db_path"])
        if db_path.exists():
            size_mb = sum(f.stat().st_size for f in db_path.glob("**/*") if f.is_file()) / (1024 * 1024)
            print(f"   {domain_name}: {db_path} ({size_mb:.1f} MB)")

if __name__ == "__main__":
    main()
