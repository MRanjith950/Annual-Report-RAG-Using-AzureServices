import os 
from dotenv import load_dotenv

load_dotenv()
# Configuring PDF PATH 
LOCAL_PDF_DIR = os.getenv("LOCAL_PDF_DIR")