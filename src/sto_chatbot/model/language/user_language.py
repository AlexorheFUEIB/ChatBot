from enum import StrEnum

class UserLanguage(StrEnum):
    En = "ENGLISH"
    Es = "SPANISH"
    Ca = "CATALAN"
    Unknown = "UNKNOWN"

    @classmethod
    def from_str(cls, lang: str) -> "UserLanguage":
        uppercase_lang = lang.upper()
        capitalized_lang = lang.capitalize()
        if uppercase_lang in cls:
            return cls(uppercase_lang)
        elif capitalized_lang in cls._member_names_:
            return cls(getattr(cls, capitalized_lang))
        else:
            return cls.Unknown


