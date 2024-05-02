from ui_scorer.models.module_score import ModuleScore
from abc import ABC, abstractmethod


class Module(ABC):
    @abstractmethod
    def __init__(
        self,
        api_key: str = None,
    ) -> None:
        pass

    @abstractmethod
    def score(
        self,
        image_path: str,
    ) -> ModuleScore:
        pass
