import pytest
from sto_chatbot.conversation.core import determine_answer_language

from sto_chatbot.conversation.detect_language import detect_language
from sto_chatbot.model.chat_history.chat_history import ChatMessage
from sto_chatbot.model.language import UserLanguage, AnswerLanguage

tests = [
    ("Bon dia. Vull tenir informació sobre els hotels de la costa de Llevant.", UserLanguage.Ca),
    ("En algún lugar de La Mancha, de cuyo nombre no quiero acordarme...", UserLanguage.Es),
    ("Is booze any good at Magaluf?", UserLanguage.En),
    ("Il prosciutto è più buono del jamón spagnolo", UserLanguage.Unknown),
    ("Ich möchte bitte ein Bier bestellen.", UserLanguage.Unknown),
    ("Bonjour, je voudrais des informations sur les vols pour Paris.", UserLanguage.Unknown),
    ("What are the best beaches in Mallorca?", UserLanguage.En),
    ("Vorrei prenotare un tavolo per due persone.", UserLanguage.Unknown),
    ("Bom dia, qual é o prato do dia?", UserLanguage.Unknown),
    ("Waar is het dichtstbijzijnde treinstation?", UserLanguage.Unknown),
]

@pytest.mark.api
@pytest.mark.asyncio
@pytest.mark.parametrize(("message", "expected_output"), tests)
async def test_determine_language_with_llm(message: str, expected_output: UserLanguage):
    output = await detect_language(
        [ChatMessage(role="user", content=message)]
    )

    assert output.result is expected_output

def test_determine_answer_language_en():
    assert determine_answer_language(UserLanguage.En, None) == AnswerLanguage.En

def test_determine_answer_language_es():
    assert determine_answer_language(UserLanguage.Es, None) == AnswerLanguage.Es

def test_determine_answer_language_ca():
    assert determine_answer_language(UserLanguage.Ca, None) == AnswerLanguage.Ca

def test_determine_answer_language_unknown_but_en_browser():
    assert determine_answer_language(UserLanguage.Unknown, UserLanguage.En) == AnswerLanguage.En

def test_determine_answer_language_unknown_but_es_browser():
    assert determine_answer_language(UserLanguage.Unknown, UserLanguage.Es) == AnswerLanguage.Es

def test_determine_answer_language_unknown_but_ca_browser():
    assert determine_answer_language(UserLanguage.Unknown, UserLanguage.Ca) == AnswerLanguage.Ca

def test_determine_answer_language_totally_unknown():
    assert determine_answer_language(UserLanguage.Unknown, None) == AnswerLanguage.Ca

coerce_language_tests = [
    ("en", UserLanguage.En),
    ("EnGLish", UserLanguage.En),
    ("ca", UserLanguage.Ca),
    ("CAtALaN", UserLanguage.Ca),
    ("es", UserLanguage.Es),
    ("spanish", UserLanguage.Es),
    ("ru", UserLanguage.Unknown),
    ("", UserLanguage.Unknown),
    ("catala", UserLanguage.Unknown),
]

@pytest.mark.parametrize(("language_str", "expected_output"), coerce_language_tests)
def test_user_language_from_str(language_str: str, expected_output: UserLanguage):
    assert UserLanguage.from_str(language_str) is expected_output
