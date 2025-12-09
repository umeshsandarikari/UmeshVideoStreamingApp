import os
import uuid
from config import Config
from azure.storage.blob import BlobServiceClient, ContentSettings

def ensure_upload_folder():
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

def save_locally(file_stream, filename):
    ensure_upload_folder()
    unique = f"{uuid.uuid4().hex}_{filename}"
    path = os.path.join(Config.UPLOAD_FOLDER, unique)
    with open(path, "wb") as f:
        f.write(file_stream.read())
    return path, unique

def upload_to_azure(local_path, blob_name):
    conn = Config.AZURE_STORAGE_CONNECTION_STRING
    if not conn:
        raise RuntimeError("Azure Storage connection string not configured")
    service_client = BlobServiceClient.from_connection_string(conn)
    container_client = service_client.get_container_client(Config.AZURE_CONTAINER)
    try:
        container_client.create_container()
    except Exception:
        pass
    content_settings = ContentSettings(content_type="video/mp4")
    with open(local_path, "rb") as data:
        container_client.upload_blob(name=blob_name, data=data, overwrite=True, content_settings=content_settings)
    blob_url = f"https://{service_client.account_name}.blob.core.windows.net/{Config.AZURE_CONTAINER}/{blob_name}"
    return blob_url
