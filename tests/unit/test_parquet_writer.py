
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from loading.parquet_writer import (
    convert_batch_to_arrow,
    extract_to_parquet,
)


@pytest.fixture
def arrow_schema():
    return pa.schema([
        pa.field("CustomerID", pa.int32()),
        pa.field("CustomerName", pa.string()),
        pa.field("CreditLimit", pa.decimal128(18, 2)),
        pa.field("ValidFrom", pa.timestamp("us")),
    ])


def test_convert_batch_to_arrow(arrow_schema):
    batch = [
        (1, "Customer A", Decimal("100.50"), None),
        (2, "Customer B", None, None),
    ]

    result = convert_batch_to_arrow(
        arrow_schema.names,
        batch,
        schema=arrow_schema,
    )

    assert result.schema == arrow_schema
    assert result.num_rows == 2

    assert result.column("CustomerID").to_pylist() == [1, 2]
    assert result.column("CustomerName").to_pylist() == [
        "Customer A",
        "Customer B",
    ]

    assert result.column("CreditLimit").to_pylist() == [
        Decimal("100.50"),
        None,
    ]


def test_extract_to_parquet_multiple_batches(
    mocker, tmp_path, arrow_schema
):
    output_path = tmp_path / "customers.parquet"

    batches = [
        (
            arrow_schema,
            [
                (1, "Customer A", None, None),
                (2, "Customer B", None, None),
            ],
        ),
        (
            arrow_schema,
            [
                (3, "Customer C", Decimal("500.25"), None),
            ],
        ),
    ]

    mock_extract = mocker.patch(
        "loading.parquet_writer.extract_table",
        return_value=iter(batches),
    )

    extract_to_parquet(
        "Sales.Customers",
        output_path,
        batch_size=2,
    )

    mock_extract.assert_called_once_with(
        "Sales.Customers",
        batch_size=2,
    )

    parquet_file = pq.ParquetFile(output_path)

    assert parquet_file.metadata.num_rows == 3
    assert parquet_file.metadata.num_row_groups == 2
    assert parquet_file.schema_arrow == arrow_schema

    result = pq.read_table(output_path)

    assert result.column("CustomerID").to_pylist() == [1, 2, 3]
    assert result.column("CreditLimit").to_pylist() == [
        None,
        None,
        Decimal("500.25"),
    ]


def test_extract_to_parquet_empty(mocker, tmp_path):
    output_path = tmp_path / "customers.parquet"

    mocker.patch(
        "loading.parquet_writer.extract_table",
        return_value=iter([]),
    )

    extract_to_parquet("Sales.Customers", output_path)

    # Current behavior: no Parquet file is created.
    assert not output_path.exists()


def test_writer_closes_on_error(mocker, tmp_path, arrow_schema):
    output_path = tmp_path / "customers.parquet"

    batches = [
        (arrow_schema, [(1, "Customer A", None, None)]),
    ]

    mocker.patch(
        "loading.parquet_writer.extract_table",
        return_value=iter(batches),
    )

    mock_writer_class = mocker.patch(
        "loading.parquet_writer.pq.ParquetWriter"
    )

    mock_writer = mock_writer_class.return_value
    mock_writer.write_table.side_effect = RuntimeError(
        "Parquet write failed"
    )

    with pytest.raises(RuntimeError, match="Parquet write failed"):
        extract_to_parquet("Sales.Customers", output_path)

    mock_writer_class.assert_called_once_with(
        output_path,
        schema=arrow_schema,
    )

    mock_writer.close.assert_called_once()
