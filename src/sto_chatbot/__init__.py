from dotenv import load_dotenv

from sto_chatbot.domain import domain_info

_ = load_dotenv()
from .api import app  # pyright: ignore[reportUnusedImport]

def main() -> None:
    import asyncio
    from dotenv import load_dotenv
    from sto_chatbot.conversation.core import answer
    from sto_chatbot.conversation.detect_language import UserLanguage  # pyright: ignore[reportPrivateLocalImportUsage]
    from sto_chatbot.domain.domain_info import get_domains_and_descriptions
    from sto_chatbot.model.chat_history.chat_history import ChatMessage
    _ = load_dotenv()
    user_query = input("Hi! I'm the STO chatbot himself. Ask stuff: ")
    domain_information = get_domains_and_descriptions()

    response = asyncio.run(answer(
        domain_information=domain_information,
        message_history=[ChatMessage(role="user", content=user_query)],
        user_browser_language=UserLanguage.En
    ))

    url = domain_info.get_urls(response.domain, response.language)
    print(response)
    print(url)


if __name__ == "__main__":
    main()
