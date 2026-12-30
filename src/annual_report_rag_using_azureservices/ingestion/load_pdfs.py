"""
Prepare annual report PDFs as Markdown for the RAG pipeline.

Reuse local files to avoid downloading and converting the same reports on
every run. For each report:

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

"""
Load annual report PDFs from Azure Blob Storage, convert them into
Markdown, extract images, and cache the processed content for reuse.

Each report is returned with its metadata for downstream chunking
and indexing.
"""

import sys 
from pathlib import Path 
from typing import Dict, List 

sys.path.insert(0, str(Path(__file__).parent.parent))

import config 

from azure_clients import blob_container

import logging 

logger = logging.getLogger(__name__)


def download_pdf(document:Dict) -> Path: 
    
    """
    Return the local PDF path, downloading it to data/raw if needed.
    """
    local_path = config.RAW_PDF_DIR / document["filename"]
    
    # Reuse the original PDF when a previous run has already downloaded it.
    if local_path.exists():
        return local_path 
    
    config.RAW_PDF_DIR.mkdir(parents=True, exist_ok=True)
    
    blob = blob_container().get_blob_client(document["filename"])
    
    local_path.write_bytes(blob.download_blob().readall())
    return local_path
    
    

def analysis_pdf(pdf_path:Path)->str:
    """Extract a PDF as Markdown using the local PyMuPDF4LLM library."""
    # Cached reports can be loaded without importing the conversion library.
    import pymupdf4llm
    
    return pymupdf4llm.to_markdown(
        str(pdf_path),
        show_progress=False
    )

def cache_path_for(document: Dict) -> Path:
    """Build the Markdown cache path from the company and fiscal year."""

    return config.PROCESSED_DIR / f"{document['company']}_{document['fiscal_year']}.md"
    

def load_single_pdf(document:Dict)->Dict:
    """Load a report's Markdown and attach its source metadata."""
    
    cache_path = cache_path_for(document)
    if cache_path.exists():
        # A cached conversion avoids both Blob Storage access and PDF processing.

        markdown = cache_path.read_text(encoding="utf-8")
        
        source = "cache"
    
    else:
        # Save the conversion as UTF-8 to preserve symbols such as ₹.
        pdf_path = download_pdf(document)
        markdown = analysis_pdf(pdf_path)
        config.PROCESSED_DIR.mkdir(parents=True,exist_ok=True)
        cache_path.write_text(markdown,encoding="utf-8")
        source = "PyMuPDF4LLM"
    
    return {
        # Keep report details with the text so later chunks retain their source.
        
        "text": markdown,
        "company": document["company"],
        "fiscal_year": document["fiscal_year"],
        "year_label": document["year_label"],
        "source_file": document["filename"],
        "loaded_from": source,
    }




def load_all_pdfs(verbose: bool=True)-> List[Dict]:
    """
    Load every report in config.DOCUMENTS and return the collected results.

    When verbose is enabled, print a summary of the last report processed.
    """
    loaded = []
    for document in config.DOCUMENTS:
        result = load_single_pdf(document)
        loaded.append(result)
    
        if verbose:
            print(f"  {document['filename']:22} {len(result['text']):>10,} characters  "
                f"(from {result['loaded_from']})")
        
    return loaded
    
        

if __name__ == "__main__":
    # Start ingestion when this module is executed directly.
    
    load_all_pdfs()