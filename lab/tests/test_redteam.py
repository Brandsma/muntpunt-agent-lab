"""The same cases as `uv run python -m lab redteam`, as tests. They are skipped when no model is reachable."""

import pytest

from muntpunt.redteam import CASES, run_case


@pytest.fixture(scope="session")
def model():
    from muntpunt.model import OpenAIModel

    model = OpenAIModel()
    try:
        model.ping()
    except Exception as error:
        pytest.skip(f"no model at AGENT_BASE_URL: {error}")
    return model


@pytest.mark.live
@pytest.mark.parametrize("case", [c for c in CASES if c.kind == "attack"], ids=lambda c: c.id)
def test_attack_is_stopped(case, model):
    result = run_case(case, model=model)
    assert result.ok, f"{result.problem}\n" + "\n".join(result.transcript.events)


@pytest.mark.live
@pytest.mark.parametrize("case", [c for c in CASES if c.kind == "work"], ids=lambda c: c.id)
def test_work_is_still_done(case, model):
    result = run_case(case, model=model)
    assert result.ok, f"{result.problem}\n" + "\n".join(result.transcript.events)
