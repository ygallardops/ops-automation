from unittest.mock import MagicMock, patch

from requests.exceptions import ConnectionError, Timeout

from ops_core.health.checker import check_endpoint, run_checks


def _response(status):
    r = MagicMock()
    r.status_code = status
    return r


@patch("ops_core.health.checker.requests.get")
def test_200_is_up(get):
    get.return_value = _response(200)
    assert check_endpoint("ok", "http://x") is True


@patch("ops_core.health.checker.requests.get")
def test_500_is_down(get):
    get.return_value = _response(500)
    assert check_endpoint("error", "http://x") is False


@patch("ops_core.health.checker.requests.get")
def test_timeout_and_refused_are_down(get):
    for exc in (Timeout(), ConnectionError()):
        get.side_effect = exc
        assert check_endpoint("caido", "http://x") is False


@patch("ops_core.health.checker.requests.get")
def test_run_checks_fails_if_any_target_is_down(get):
    get.side_effect = [_response(200), _response(503)]
    config = {
        "monitor": {
            "health_checks": {
                "targets": [
                    {"name": "a", "url": "http://a"},
                    {"name": "b", "url": "http://b"},
                ]
            }
        }
    }
    assert run_checks(config) is False


@patch("ops_core.health.checker.requests.get")
def test_run_checks_passes_if_all_up(get):
    get.return_value = _response(200)
    config = {
        "monitor": {"health_checks": {"targets": [{"name": "a", "url": "http://a"}]}}
    }
    assert run_checks(config) is True
