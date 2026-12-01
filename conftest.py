import os
import re
from collections.abc import Callable

import allure
import pytest
from pytest_bdd.parser import Feature, Scenario, Step

pytest_plugins = [
    "tests.fixtures.context",
    "tests.fixtures.financial_demo",
    "tests.steps.financial_demo_common_steps",
    "tests.steps.financial_demo_chat_ui_steps",
    "tests.steps.financial_demo_account_steps",
    "tests.steps.financial_demo_transfer_steps",
    "tests.steps.financial_demo_payment_steps",
    "tests.steps.financial_demo_search_steps",
    "tests.steps.financial_demo_interruption_steps",
    "tests.steps.financial_demo_api_steps",
]


def pytest_configure(config: pytest.Config) -> None:
    """Register every tag used in the feature files as a marker so --strict-markers can stay on."""
    for path in config.rootpath.joinpath("tests", "features").rglob("*.feature"):
        for tag in set(re.findall(r"@([A-Za-z0-9_]+)", path.read_text(encoding="utf-8"))):
            config.addinivalue_line("markers", f"{tag}: tag from {path.name}")


def pytest_bdd_after_step(
    request: pytest.FixtureRequest,
    feature: Feature,
    scenario: Scenario,
    step: Step,
    step_func: Callable[..., object],
    step_func_args: dict[str, object],
) -> None:
    """Opt-in per-step screenshots (SCREENSHOT_EVERY_STEP=true)."""
    if os.getenv("SCREENSHOT_EVERY_STEP", "").lower() == "true":
        page = request.getfixturevalue("page")
        allure.attach(page.screenshot(), name=step.name, attachment_type=allure.attachment_type.PNG)
