"""
Shared setup for the Azure services used in this project.

Other files call the helpers here to get an Azure client: a Python object
used to send requests to a service.

blob_container() provides access to the container that stores our PDFs.
OpenAI and Search helpers can be added here later.

The container client is created on the first call and reused on later calls.
Importing this module alone does not create a storage client.

Example:
    from azure_clients import blob_container
    container = blob_container()
"""

# Read storage settings and the helper that checks required values.
import config
from functools import lru_cache


# Remember the returned client so later calls can reuse it.
# This function has no arguments, so it stores one result per Python process.
# maxsize=None means the cache has no size limit.
@lru_cache(maxsize=None)
def blob_container():
    """
    Return a ContainerClient for the configured PDF storage container.

    Missing required settings raise a RuntimeError explaining what is missing.
    The returned client can list, upload, and download blobs (stored files).

    Getting this client does not create the container or check that it exists.
    Use the returned client to perform storage operations when needed.
    """
    # Import the storage SDK when this helper is first called.
    from azure.storage.blob import BlobServiceClient

    # Check that both storage settings have values before using them.
    config.require(
        "AZURE_STORAGE_CONNECTION_STRING",
        "AZURE_STORAGE_CONTAINER"
        )

    # service is the account-level client. The connection string supplies
    # the storage account connection and authentication details.
    service = BlobServiceClient.from_connection_string(
        config.AZURE_STORAGE_CONNECTION_STRING
    )
    # Select the container within the storage account.
    # AZURE_STORAGE_CONTAINER holds its name, for example annual-reports.
    # Return a container-level client for the caller to use.
    return service.get_container_client(
        config.AZURE_STORAGE_CONTAINER
    )
