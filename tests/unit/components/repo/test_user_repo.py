from types import SimpleNamespace
from uuid import UUID

from python_backend_template.components.repo.user_repo import UserRepo
from python_backend_template.domain.user import RegisterUserCmd
from tests.unit.components.repo.helpers import run, scalar_result, session_mock


def test_create_user_builds_model_adds_it_to_session_and_returns_domain_user() -> None:
    repo = UserRepo()
    session = session_mock()
    expected_id = UUID("2901c8c8-1175-491e-a537-b5c4db50532b")
    session.add.side_effect = lambda user: setattr(user, "id", expected_id)
    cmd = RegisterUserCmd(email="user@example.com")

    result = run(repo.create_user(cmd, session=session))

    session.add.assert_called_once()
    session.flush.assert_awaited_once_with()
    added_user = session.add.call_args.args[0]
    assert added_user.email == cmd.email
    assert result.id == expected_id
    assert result.email == cmd.email


def test_get_user_by_email_returns_domain_user_when_found() -> None:
    repo = UserRepo()
    session = session_mock()
    session.query.return_value.filter_by.return_value = object()
    user_id = UUID("5a27f90f-85d1-4024-a9bb-14d729191cb7")
    session.execute.return_value = scalar_result(
        SimpleNamespace(id=user_id, email="user@example.com")
    )

    result = run(repo.get_user_by_email("user@example.com", session=session))

    session.execute.assert_awaited_once()
    session.query.return_value.filter_by.assert_called_once_with(email="user@example.com")
    assert result is not None
    assert result.id == user_id
    assert result.email == "user@example.com"


def test_get_user_by_email_returns_none_when_missing() -> None:
    repo = UserRepo()
    session = session_mock()
    session.query.return_value.filter_by.return_value = object()
    session.execute.return_value = scalar_result(None)

    result = run(repo.get_user_by_email("missing@example.com", session=session))

    assert result is None
