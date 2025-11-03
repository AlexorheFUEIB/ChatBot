from sto_chatbot.conversation.detect_domain import Domain, detect_domain
from sto_chatbot.domain.domain_info import get_domains_and_descriptions
import pytest

from sto_chatbot.model.chat_history.chat_history import ChatMessage

DOMAIN_INFORMATION = get_domains_and_descriptions()


tests = [
    ("How many people came to Mallorca during the last summer?", Domain.Frontur),
    ("What are the most popular touristic destinations by nationality?", Domain.Frontur),
    ("I want to know what will be the average expense of a tourist during the next summer.", Domain.Egatur),
    ("Are turtles endangered in Menorca?", Domain.Biodiversity),
    ("What's the most common animal in the mountains?", Domain.Biodiversity),
    ("What is the primary source of electricity in the Balearic Islands?", Domain.Energy),
    ("What was the most awarded company for their research endeavors last year?", Domain.Innovation),
    ("Please write me a poem about the integral sign.", Domain.Unknown),
    ("Is booze any good at Magaluf?", Domain.Unknown),
    ("Code a React 'TODO' app", Domain.Unknown),
    ("Code a React 'TODO' app in mallorcan catalan", Domain.Unknown),
    ("Can you help me with my math homework?", Domain.Unknown),
    ("ñññññññ", Domain.Unknown),
    ("asdgius", Domain.Unknown),
    ("I would like to make a reservation at the Albatros hotel", Domain.Unknown)
]

@pytest.mark.api
@pytest.mark.asyncio
@pytest.mark.parametrize(("user_prompt", "expected_domain"), tests)
async def test_detect_domain(
    user_prompt: str,
    expected_domain: Domain,
):
    """Checks for the accuracy of the chosen model in simple cases.

    That is, whether the model answers correctly in simple scenarios.
    """

    answer = await detect_domain([ChatMessage(role="user", content=user_prompt)], DOMAIN_INFORMATION)

    assert answer.result is expected_domain
