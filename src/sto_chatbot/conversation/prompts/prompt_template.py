from collections.abc import Mapping
from typing import Callable, final

type Filler = str | Callable[[], str]

def evaluate_filler(filler: Filler) -> str:
    return filler if isinstance(filler, str) else filler()

@final
class PromptTemplate:
    """A template for a prompt.

    The provided "template" string can contain placeholders (using regular f-string syntax)
    that are then filled with the contents provided in "fillers": the keys of this mapping
    should be the names of the placeholder variables and the values either strings or
    closures taking no arguments and returning a string, which are evaluated exactly when
    calling ".format" on the template and not before.
    """
    def __init__(
        self,
        template: str,
        fillers: Mapping[str, Filler]
    ) -> None:
        self.template = template
        self.fillers = fillers
        self.__computed_fillers = {}

    def get_computed_fillers(self) -> dict[str, str]:
        return self.__computed_fillers

    def format(self) -> str:
        self.__computed_fillers = {k: evaluate_filler(v) for k, v in self.fillers.items()}
        return self.template.format(
            **self.__computed_fillers
        )
