from azure.identity import DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient

def upload_to_adls(local_path, file_system, remote_path):
    credential = DefaultAzureCredential()

    account_url = "https://stgmigrationdev01.dfs.core.windows.net"

    service_client = DataLakeServiceClient(
        account_url=account_url,
        credential=credential
    )

    file_system_client = service_client.get_file_system_client(
        file_system=file_system
    )

    file_client = file_system_client.get_file_client(remote_path)
    with open(local_path, "rb") as file:
        file_client.upload_data(file, overwrite=True)

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(override=True)
    upload_to_adls(
        local_path="customers.parquet",
        file_system="landing",
        remote_path="sales/customers.parquet"
    )