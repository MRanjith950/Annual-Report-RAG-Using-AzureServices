"""
three functions
get_pdfs() : check or validate whether pdfs are available in local/ data directory 

upload_pdf() : 
    

upload_all_pdfs():
"""

from pathlib import Path
from config import PDF_PATH 

def get_pdfs():
    if PDF_PATH:
        raise ValueError("pdf file path is not found")
    pass
