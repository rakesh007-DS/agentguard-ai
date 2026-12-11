import pytest

from backend.app.approvals import service


@pytest.fixture(autouse=True)
def isolated_database(monkeypatch, tmp_path):

    monkeypatch.setattr(
        service,
        "DB_PATH",
        tmp_path / "approvals.db"
    )


def test_create_approval():

    result = service.create_approval(
        "github_create_pull_request",
        "Proposed documentation update"
    )

    assert result["status"] == "pending"


def test_approve():

    request = service.create_approval(
        "github_create_pull_request",
        "Proposed update"
    )

    result = service.decide_approval(
        request["id"],
        "approved"
    )

    assert result["status"] == "approved"


def test_reject():

    request = service.create_approval(
        "execute_code",
        "Proposed code execution"
    )

    result = service.decide_approval(
        request["id"],
        "rejected"
    )

    assert result["status"] == "rejected"


def test_prevent_duplicate_decision():

    request = service.create_approval(
        "execute_code",
        "Proposed operation"
    )

    service.decide_approval(
        request["id"],
        "rejected"
    )

    with pytest.raises(ValueError):

        service.decide_approval(
            request["id"],
            "approved"
        )


def test_unauthorized_tool():

    with pytest.raises(ValueError):

        service.create_approval(
            "delete_database",
            "Delete records"
        )


def test_list_approvals():

    service.create_approval(
        "execute_code",
        "Proposed operation"
    )

    assert len(service.list_approvals()) == 1
