# Test 1 - verify that data is sacved corectly to a local file as a json

import json
from extraction.extract_exchange_rates import save_data
from unittest.mock import Mock
from extraction import extract_exchange_rates
import pytest 
import requests

def test_save_Data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = [{
        "base": "EUR",
        "quote": "USD",
        "rate": 1.08
    }]
    filename = save_data(data)
    with open(filename, "r", encoding="utf-8") as f:
        saved_data = json.load(f)
    assert saved_data == data


# Test 2 - Verify API extraction using a mock response

def test_fetch_exchange_rates(monkeypatch):

    # Arrange
    expected_data = [
        {"base": "EUR", "quote": "USD", "rate": 1.08}
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_data

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(
        extract_exchange_rates.requests,
        "get",
        mock_get
    )

    # Act
    actual_data = extract_exchange_rates.fetch_exchange_rates()

    # Assert
    assert actual_data == expected_data

    mock_response.raise_for_status.assert_called_once()


    # Test 3 - Verify S3 upload using a mock client

def test_upload_to_s3(monkeypatch):

    # Arrange
    filename = "test_data.json"

    mock_s3 = Mock()

    mock_client = Mock(return_value=mock_s3)

    monkeypatch.setattr(
        extract_exchange_rates.boto3,
        "client",
        mock_client
    )

    # Act
    extract_exchange_rates.upload_to_s3(filename)

    # Assert
    mock_client.assert_called_once_with(
        "s3",
        region_name="eu-central-1"
    )

    mock_s3.upload_file.assert_called_once_with(
        filename,
        "global-trade-lakehouse",
        f"raw/exchange_rates/{filename}"
    )

    # Test 4 - Verify API timeout behavior

def test_api_timeout(monkeypatch):

    # Arrange
    mock_get = Mock(
        side_effect=requests.exceptions.Timeout
    )

    monkeypatch.setattr(
        extract_exchange_rates.requests,
        "get",
        mock_get
    )

    # Act and Assert
    with pytest.raises(requests.exceptions.Timeout):

        extract_exchange_rates.fetch_exchange_rates()


# Temporary test to verify branch protection

# def test_branch_protection():
#    assert 1 == 2