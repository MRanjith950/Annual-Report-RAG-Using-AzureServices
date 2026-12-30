"""
Prepare annual report PDFs as Markdown for the RAG pipeline.

I want to reuse files that are already available instead of downloading and
converting the same reports each time. The planned workflow for each report is:

1. Check data/processed for an existing Markdown file. If it is available,
   read it and skip the download and conversion steps.
2. Otherwise, look for the PDF in data/raw. Use the local copy if it exists,
   or download it from Azure Blob Storage.
3. Convert the PDF to Markdown with PyMuPDF4LLM and save the result in
   data/processed for future runs.

Annual reports contain headings, paragraphs, and financial tables. Extracting
plain text from a PDF can lose some of that structure, making the report harder
to split into useful chunks.

Markdown gives the next step, chunk.py, headings it can use as section boundaries.
Keeping table rows and columns together also helps the factual guardrail interpret
financial figures in context. Conversion quality still needs to be checked,
especially for complex tables.

"""

import sys 
from pathlib import Path 
from typing import Dict, List 

sys.path.insert(0, str(Path(__file__).parent.parent))

import config 

from azure_clients import blob_container

import logging 

logger = logging.getLogger(__name__)


# ── STEP A · GET THE PDF ──────────────────────────────────────────────────────

def get_pdfs(document:Dict) -> Path: 
    
    """
    These Function checks the pdfs,
        if PDF already exists  locally , reuse it without downloading it again 
        if the PDF does not exist locally, Download it from Azure Blob storage and save it in data/processed and return its Path
        This avoids unnecessary downloads every time we run our Annual Report RAG ingestion pipeline. 
    """
    local_path = config.RAW_PDF_DIR / document["filename"]
    
    if local_path.exists():
        return local_path 
    
    config.RAW_PDF_DIR.mkdir(parents=True, exist_ok=True)
    # First, make sure the data/raw/ folder exists.
    #   parents=True    also create data/ if that's missing
    #   exist_ok=True   don't complain if the folder is already there
    
    blob = blob_container().get_blob_client(document["filename"])
    # Connect to our container, then point at ONE file inside it:
    
    local_path.write_bytes(blob.download_blob().readall())
    # Let's read this from the inside out:
    #   blob.download_blob()   start downloading the file from Blob Storage
    #   .readall()             read every byte of it
    #   local_path.write_bytes(...)   write those bytes into data/raw/ on the laptop
    # So, after this line, the PDF is on this machine.
    return local_path
    
    

# ── STEP B · PDF TO MARKDOWN ──────────────────────────────────────────────────





# ── STEP C · WHERE THE MARKDOWN IS SAVED ──────────────────────────────────────

# ── STEP D · ONE REPORT, START TO FINISH ──────────────────────────────────────

# ── STEP E · ALL FOUR REPORTS ─────────────────────────────────────────────────

# ── RUN IT ────────────────────────────────────────────────────────────────────