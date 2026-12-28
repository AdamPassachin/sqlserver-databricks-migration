
import pytest

from loading.adls_uploader import upload_to_adls


def test_upload_to_adls(mocker, tmp_path):
    # Arrange
    local_file = tmp_path / "customers.parquet"
    local_file.write_bytes(b"fake parquet data")

    mock_credential = mocker.patch(
        "loading.adls_uploader.DefaultAzureCredential"
    )
    mock_service = mocker.patch(
        "loading.adls_uploader.DataLakeServiceClient"
    )

    mock_client = mock_service.return_value
    mock_file_system = mock_client.get_file_system_client.return_value
    mock_file = mock_file_system.get_file_client.return_value

    # Act
    upload_to_adls(
        local_path=local_file,
        file_system="landing",
        remote_path="sales/customers.parquet",
    )

    # Assert
    mock_credential.assert_called_once()

    mock_service.assert_called_once_with(
        account_url="https://stgmigrationdev01.dfs.core.windows.net",
        credential=mock_credential.return_value,
    )

    mock_client.get_file_system_client.assert_called_once_with(
        file_system="landing"
    )

    mock_file_system.get_file_client.assert_called_once_with(
        "sales/customers.parquet"
    )

    mock_file.upload_data.assert_called_once()
    assert mock_file.upload_data.call_args.kwargs["overwrite"] is True


def test_upload_binary_content(mocker, tmp_path):
    # Arrange
    content = b"\x00\x01\x02\xffPARQUET"
    local_file = tmp_path / "customers.parquet"
    local_file.write_bytes(content)

    mocker.patch("loading.adls_uploader.DefaultAzureCredential")

    mock_service = mocker.patch(
        "loading.adls_uploader.DataLakeServiceClient"
    )

    mock_file = (
        mock_service.return_value
        .get_file_system_client.return_value
        .get_file_client.return_value
    )

    uploaded = []

    def capture_upload(file, overwrite):
        uploaded.append(file.read())

    mock_file.upload_data.side_effect = capture_upload

    # Act
    upload_to_adls(
        local_file,
        "landing",
        "sales/customers.parquet",
    )

    # Assert
    assert uploaded == [content]


def test_upload_missing_file(mocker, tmp_path):
    # Arrange
    missing_file = tmp_path / "missing.parquet"

    mocker.patch("loading.adls_uploader.DefaultAzureCredential")

    mock_service = mocker.patch(
        "loading.adls_uploader.DataLakeServiceClient"
    )

    mock_file = (
        mock_service.return_value
        .get_file_system_client.return_value
        .get_file_client.return_value
    )

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        upload_to_adls(
            missing_file,
            "landing",
            "sales/missing.parquet",
        )

    mock_file.upload_data.assert_not_called()


def test_upload_azure_failure(mocker, tmp_path):
    # Arrange
    local_file = tmp_path / "customers.parquet"
    local_file.write_bytes(b"fake parquet data")

    mocker.patch("loading.adls_uploader.DefaultAzureCredential")

    mock_service = mocker.patch(
        "loading.adls_uploader.DataLakeServiceClient"
    )

    mock_file = (
        mock_service.return_value
        .get_file_system_client.return_value
        .get_file_client.return_value
    )

    mock_file.upload_data.side_effect = RuntimeError(
        "Azure upload failed"
    )

    # Act & Assert
    with pytest.raises(RuntimeError, match="Azure upload failed"):
        upload_to_adls(
            local_file,
            "landing",
            "sales/customers.parquet",
        )
