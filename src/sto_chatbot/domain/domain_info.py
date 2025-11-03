import json
from typing import NamedTuple

from pydantic import BaseModel, HttpUrl, ValidationError, field_validator

from sto_chatbot.conversation.detect_domain import Domain
from sto_chatbot.model.language.answer_language import AnswerLanguage

type AnswerLanguageIndex[T] = dict[AnswerLanguage, T]


class NameAndDescription(NamedTuple):
    name: str
    description: str

    def to_dict(self) -> dict[str, str]:
        return {"name": self.name, "description": self.description}


class DomainInformation(BaseModel):
    name: Domain
    description: str
    urls: AnswerLanguageIndex[HttpUrl]

    @field_validator("name", mode="before")
    @classmethod
    def capitalize_name(cls, v: str) -> str:
        if isinstance(v, str):  # pyright: ignore[reportUnnecessaryIsInstance]
            return v.upper()
        return v  # pyright: ignore[reportUnreachable]

    @field_validator("urls", mode="before")
    @classmethod
    def transform_urls(cls, v: dict[str, HttpUrl]) -> dict[AnswerLanguage, HttpUrl]:
        """Transforms the languages into AnswerLanguage instances and fills in blanks (missing languages) if there's only one language key"""

        new_dict = {
            AnswerLanguage(AnswerLanguage.__members__[k.capitalize()]): v_
            for k, v_ in v.items()
        }
        answer_language_members = AnswerLanguage.__members__
        n_keys = len(new_dict)
        if len(answer_language_members) == n_keys:
            return new_dict
        elif n_keys == 1:
            (only_key,) = new_dict.keys()
            only_value = new_dict[only_key]
            return {lang: only_value for lang in answer_language_members.values()}

        raise ValidationError("Invalid language keys in URLs")

    def get_only_name_and_description(self) -> NameAndDescription:
        return NameAndDescription(name=self.name.value, description=self.description)


type IndexedURLs = dict[Domain, AnswerLanguageIndex[HttpUrl]]


class AllDomainInformation(BaseModel):
    domains: list[DomainInformation]

    def get_only_names_and_descriptions(self) -> list[NameAndDescription]:
        return [domain.get_only_name_and_description() for domain in self.domains]

    def get_indexed_urls(self) -> IndexedURLs:
        return {
            domain.name: {lang: url for lang, url in domain.urls.items()}
            for domain in self.domains
        }


with open("domain_info.json", "r") as f:
    _domain_information = AllDomainInformation.model_validate_json(f.read())

_formatted_domain_names_and_descriptions = json.dumps(
    {
        "domains": [
            d.to_dict() for d in _domain_information.get_only_names_and_descriptions()
        ]
    },
    separators=(",", ":"),
    indent=2,
)

_indexed_urls = _domain_information.get_indexed_urls()


def get_domains_and_descriptions() -> str:
    return _formatted_domain_names_and_descriptions


def get_indexed_urls() -> IndexedURLs:
    return _indexed_urls

def get_urls(domain: Domain, language: AnswerLanguage) -> HttpUrl | None:
    return _indexed_urls.get(domain, dict()).get(language)
