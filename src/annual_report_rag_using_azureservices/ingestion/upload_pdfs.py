"""
Upload the annual-report PDFs listed in config.DOCUMENTS to Azure Blob Storage.

Settings read from .env:
    AZURE_STORAGE_CONNECTION_STRING: Connection details for the storage account.
    AZURE_STORAGE_CONTAINER: Name of the destination container.
    LOCAL_PDF_DIR: Folder containing the PDF files, such as ./data/raw.

Run from the project root:
    PYTHONPATH=.:src uv run python -m annual_report_rag_using_azureservices.ingestion.upload_pdfs
"""

import sys
from pathlib import Path

# Add the package folder to Python's import locations.
# The command above also makes the root-level config and azure_clients available.
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from azure_clients import blob_container


def upload_all() -> None:
    """Upload configured reports, skipping missing or unusually small files.

    Existing blobs with the same filenames are replaced. Storage errors are
    passed to the caller and stop the upload process.
    """
    # Get the shared client used to access the destination container.
    container = blob_container()

    # Prepare the container if this is the first upload and it does not exist.
    if not container.exists():
        container.create_container()

    # Each document contains a filename and its company and year details.
    for document in config.DOCUMENTS:
        # Join the source folder (a Path object) with this report's filename.
        local_path = config.LOCAL_PDF_DIR / document["filename"]

        # Skip missing files so the remaining reports can still be uploaded.
        if not local_path.exists():
            print(f"  SKIPPED   {document['filename']}  (not found in {config.LOCAL_PDF_DIR})")
            continue

        # Files below 1,000 bytes may be Git LFS pointers rather than reports.
        # This size check is a quick filter; it does not validate PDF contents.
        if local_path.stat().st_size < 1000:
            print(f"  SKIPPED   {document['filename']}  (looks like a Git LFS pointer -- run 'git lfs pull')")
            continue

        # Read binary data and close the file automatically after the upload.
        with open(local_path, "rb") as pdf_file:
            container.upload_blob(
                # Keep the local filename as the blob's name in Azure.
                name=document["filename"],
                # Pass the open file so the SDK can read its contents.
                data=pdf_file,
                # Allow later runs to replace an existing copy of this report.
                overwrite=True,
            )

        # Convert bytes to decimal megabytes for a readable upload summary.
        size_mb = local_path.stat().st_size / 1_000_000
        print(f"  UPLOADED  {document['filename']}  ({size_mb:.1f} MB)")


# Start uploads only when run as a script or with -m, not when imported.
if __name__ == "__main__":
    print(f"Uploading from {config.LOCAL_PDF_DIR} to container '{config.AZURE_STORAGE_CONTAINER}'")
    upload_all()
