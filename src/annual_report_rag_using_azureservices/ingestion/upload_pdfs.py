"""
Entry point for uploading local annual-report PDFs to Azure Blob Storage.

The planned ingestion step reads PDFs from a local directory and sends them
to the configured blob container. 

Configuration expected in .env:
    AZURE_STORAGE_CONNECTION_STRING: Connection details for the storage account.
    AZURE_STORAGE_CONTAINER: Destination container, such as annual-reports.
    LOCAL_PDF_DIR: Source folder containing the PDFs, such as ./data/raw.

Run this file from the project root:
    python ingestion/upload_pdfs.py
"""


import sys
from pathlib import Path
from config import LOCAL_PDF_DIR
from azure_clients import blob_container

def upload_all():
    """
    """
    pass
