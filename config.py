import os 
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


# ==============================================================================
# SECTION 1 - FOLDERS
# ==============================================================================

PROJECT_ROOT = Path(__file__).parent                    # this folder: azure_based/

load_dotenv(PROJECT_ROOT / ".env", override=True)       # read azure_based/.env; its values 

DATA_DIR = PROJECT_ROOT / "data"                        # everything this pipeline writes lives under here
RAW_PDF_DIR = DATA_DIR / "raw"                          # PDFs downloaded from Blob Storage land here
PROCESSED_DIR = DATA_DIR / "processed"                  # markdown from PyMuPDF4LLM is cached here


# Where upload_pdfs.py finds the PDFs to send to Blob Storage. Put the four
# reports in azure_based/pdfs/, or point LOCAL_PDF_DIR in .env at another folder.
LOCAL_PDF_DIR = Path(os.getenv("LOCAL_PDF_DIR", "pdfs")).expanduser()  # expanduser turns ~ into your home folder
if not LOCAL_PDF_DIR.is_absolute():                     # a relative path like ./pdfs...
    LOCAL_PDF_DIR = PROJECT_ROOT / LOCAL_PDF_DIR        # ...means relative to azure_based/, wherever you run from


DOCUMENTS = [
    {
        "filename": "JPMC annualreport-2024.pdf",
        "company": "JPMorgan Chase",
        "fiscal_year": "FY2024",
        "year_label": "2024 Annual Report",
    },
    {
        "filename": "JPMC annualreport-2025.pdf",
        "company": "JPMorgan Chase",
        "fiscal_year": "FY2025",
        "year_label": "2025 Annual Report",
    },
    {
        "filename": "Gms 2024-annual-report.pdf",
        "company": "Goldman Sachs",
        "fiscal_year": "FY2024",
        "year_label": "2024 Annual Report",
    },
    {
        "filename": "Gms 2025 annual-report.pdf",
        "company": "Goldman Sachs",
        "fiscal_year": "FY2025",
        "year_label": "2025 Annual Report",
    },
]
# ==============================================================================
# SECTION 1 - BLOB STORAGE
# ==============================================================================

AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")    
AZURE_STORAGE_CONTAINER = os.getenv("AZURE_STORAGE_CONTAINER", "annual-reports") 


def require(*names: str) -> None:
    """Stop with a clear message if any of the named settings is empty."""
    missing = [name for name in names if not globals().get(name)]   # look each name up among this file's settings
    if missing:                                                     # anything not filled in?
        raise RuntimeError(                                         # stop, saying exactly what to fix
            "These settings are missing from azure_based/.env:\n  "
            + "\n  ".join(missing)                                  # one missing name per line
            + "\nCopy .env.example to .env, or run azure_setup/provision.sh."
        )
