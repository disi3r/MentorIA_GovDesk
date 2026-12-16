import pytest

from govdesk.agent import GovDeskAgent


@pytest.fixture
def agent():
    return GovDeskAgent.from_directory()


def kinds(agent):
    return [event["kind"] for event in agent.audit.events]
