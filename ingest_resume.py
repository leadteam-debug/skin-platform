#!/usr/bin/env python3
"""
SKIN Resume-Capable Ingestion
Checks existing databases and skips already-processed documents
"""

import os
import sys
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# ============================================================
# CONFIGURATION
# ============================================================

SOURCE_BASE = Path("/mnt/c/Users/moust/Desktop/DataSource")

DOMAIN_CONFIG = {
    "Legal": {
        "source_path": SOURCE_BASE / "Legal",
        "db_path": "./data/vector_db/legal",
        "description": "Contracts, PPA, EPC, clauses"
    },
    "Technical": {
        "source_path": SOURCE_BASE / "Technical",
        "db_path": "./data/vector_db/theory",  # Your existing theory folder
        "description": "Solar PV, Gevorkian, NREL, IEC"
    },
    "Program-Management": {
        "source_path": SOURCE_BASE / "Program-Management",
        "db_path": "./data/vector_db/program_mgmt",
        "description": "Construction schedules, CPM"
    },
    "Cyber-Infra": {
        "source_path": SOURCE_BASE / "Cyber-Infra",
        "db_path": "./data/vector_db/cyber",
        "description": "NIST, IEC 62443"
    },
    "DataCenter": {
        "source_path": SOURCE_BASE / "DataCenter",
        "db_path": "./data/vector_db/datacenter",
        "description": "Data center energy"
    },
    "Commercial": {
        "source_path": SOURCE_BASE / "Commercial",
        "db_path": "./data/vector_db/commercial",
        "description": "Tariffs, market"
    },
    "Business": {
        "source_path": SOURCE_BASE / "Business",
        "db_path": "./data/vector_db/business",
        "description": "DFI, World Bank, ESG"
    },
}

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150
BATCH_SIZE = 100

# ============================================================
# TRACK EXISTING DOCUMENTS
# ============================================================

def get_processed_files(db_path: Path) -> Set[str]:
    """Get set of already-processed filenames from existing database"""
    processed = set()
    
    if not db_path.exists():
        return processed
    
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-m3",
            model_kwargs={'device': 'cpu'}
        )
        db = Chroma(persist_directory=str(db_path), embedding_function=embeddings)
        
        # Get all unique sources from metadata
        # Chroma doesn't have direct get_all, but we can try to read from disk
        import sqlite3
        db_file = db_path / "chroma.sqlite3"
        if db_file.exists():
            conn = sqlite3.connect(str(db_file))
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT string_value FROM embedding_metadata WHERE key = 'source'")
            for row in cursor.fetchall():
                if row[0]:
                    processed.add(row[0])
            conn.close()
        
        print(f"   📊 Found {len(processed)} already-processed documents in {db_path.name}")
    except Exception as e:
        print(f"   ⚠️ Could not read existing DB: {e}")
    
    return processed

# ============================================================
# LOAD NEW DOCUMENTS ONLY
# ============================================================

def load_new_documents(folder_path: Path, processed_files: Set[str], domain_name: str) -> List:
    """Load only documents not already processed"""
    documents = []
    skipped = 0
    
    for file_path in folder_path.glob("*.pdf"):
        if file_path.name in processed_files:
            print(f"   ⏭️ Skipping (already processed): {file_path.name}")
            skipped += 1
            continue
        
        try:
            loader = PyPDFLoader(str(file_path))
            docs = loader.load()
            
            for doc in docs:
                doc.metadata['source'] = file_path.name
                doc.metadata['domain'] = domain_name
                doc.metadata['ingested_at'] = datetime.now().isoformat()
            
            documents.extend(docs)
            print(f"   ✅ {file_path.name}: {len(docs)} pages (NEW)")
            
        except Exception as e:
            print(f"   ❌ Error: {file_path.name}: {e}")
    
    print(f"   📊 {len(documents)} new documents, {skipped} already processed")
    return documents

# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 70)
    print("📚 SKIN Resume-Capable Ingestion")
    print("   Checks existing databases, only processes new documents")
    print("=" * 70)
    
    if not SOURCE_BASE.exists():
        print(f"\n❌ Source folder not found: {SOURCE_BASE}")
        sys.exit(1)
    
    # Initialize embeddings
    print("\n🔧 Initializing BGE-M3 embeddings...")
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("   ✅ Embedding model ready\n")
    
    for domain_name, config in DOMAIN_CONFIG.items():
        source_path = config["source_path"]
        db_path = Path(config["db_path"])
        
        print("=" * 60)
        print(f"📁 DOMAIN: {domain_name}")
        
        if not source_path.exists():
            print(f"   ⚠️ Source folder not found, skipping...")
            continue
        
        # Check existing processed files
        print(f"   🔍 Checking existing database...")
        processed_files = get_processed_files(db_path)
        
        # Load new documents
        print(f"   📄 Scanning for new documents...")
        documents = load_new_documents(source_path, processed_files, domain_name)
        
        if not documents:
            print(f"   ✅ No new documents for {domain_name}")
            continue
        
        # Chunk
        print(f"   ✂️ Chunking {len(documents)} documents...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ".", " ", ""],
        )
        chunks = text_splitter.split_documents(documents)
        print(f"   ✅ Created {len(chunks)} new chunks")
        
        # Add to database (append, not overwrite)
        print(f"   🗄️ Adding to database...")
        
        db_path.mkdir(parents=True, exist_ok=True)
        
        # If database exists, load and add; otherwise create new
        if db_path.exists() and any(db_path.iterdir()):
            db = Chroma(persist_directory=str(db_path), embedding_function=embeddings)
            db.add_documents(chunks)
            print(f"   ✅ Appended {len(chunks)} chunks to existing database")
        else:
            # Process in batches
            for i in range(0, len(chunks), BATCH_SIZE):
                batch = chunks[i:i + BATCH_SIZE]
                Chroma.from_documents(
                    documents=batch,
                    embedding=embeddings,
                    persist_directory=str(db_path)
                )
                print(f"   💾 Batch {i//BATCH_SIZE + 1}: {len(batch)} chunks")
        
        # Verify
        db_size = sum(f.stat().st_size for f in db_path.glob("**/*") if f.is_file()) / (1024 * 1024)
        print(f"   ✅ Complete! Database size: {db_size:.1f} MB")
    
    print("\n" + "=" * 70)
    print("✅ INGESTION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
