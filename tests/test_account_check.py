from unittest.mock import MagicMock, patch

import pytest

from ops_core.aws.snapshots import cleanup_snapshots, verify_account


def _sts_for(account_id):
    sts = MagicMock()
    sts.get_caller_identity.return_value = {"Account": account_id}
    return sts


def test_empty_allowed_list_stops():
    """Sin cuentas permitidas no se ejecuta nada (ni se consulta AWS)."""
    with patch("ops_core.aws.snapshots.boto3.client") as client:
        with pytest.raises(PermissionError):
            verify_account([])
        client.assert_not_called()


@patch("ops_core.aws.snapshots.boto3.client")
def test_other_account_stops(client):
    client.return_value = _sts_for("999999999999")
    with pytest.raises(PermissionError):
        verify_account(["123456789012"])


@patch("ops_core.aws.snapshots.boto3.client")
def test_allowed_account_passes(client):
    client.return_value = _sts_for("123456789012")
    verify_account(["123456789012"])


@patch("ops_core.aws.snapshots.verify_account")
@patch("ops_core.aws.snapshots.boto3.client")
def test_cleanup_reports_region_error(client, _verify):
    """Si una region falla, la limpieza devuelve False y el script sale con 1."""
    client.return_value.describe_snapshots.side_effect = RuntimeError("boom")
    config = {"aws": {"snapshots": {"allowed_account_ids": ["1"]}}}
    assert cleanup_snapshots(config) is False
