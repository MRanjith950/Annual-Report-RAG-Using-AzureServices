import os 
from dotenv import load_dotenv

load_dotenv()
# Configuring PDF PATH 
LOCAL_PDF_DIR = os.getenv("LOCAL_PDF_DIR")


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