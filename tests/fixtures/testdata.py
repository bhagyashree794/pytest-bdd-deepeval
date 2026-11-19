import pytest

from tests.utils.testdata import SessionsData, load_sessions_data


@pytest.fixture
def sessions_data(request: pytest.FixtureRequest) -> SessionsData:
    """The 'Sessions' sheet row of the scenario's @TC_ tag (TC_KYXO_SESS_001 -> TC-KYXO-SESS-001)."""
    for marker in request.node.iter_markers():
        if marker.name.startswith("TC_"):
            return load_sessions_data(marker.name.replace("_", "-"))
    raise LookupError("The scenario has no @TC_ tag")
