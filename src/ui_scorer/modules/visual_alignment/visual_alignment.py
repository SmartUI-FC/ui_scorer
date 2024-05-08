from inference import get_model
from cv2 import imread
from cv2.typing import MatLike

from ui_scorer.models import Module, ModuleScore, ModuleWarning


class VisualAlignmentWarning(ModuleWarning):
    locations: list[tuple[int, int]] = []


class VisualAlignmentScorer(Module):

    def __init__(
        self,
        api_key: str = None,  # Roboflow API key to download dataset for the first time
    ) -> None:
        self.model = get_model(
            model_id="website-screenshots/1",
            api_key=api_key,
        )

    def get_boxes(
        self,
        image: MatLike,
    ) -> tuple[int, int, list]:
        results = self.model.infer(image)

        width, height = results[0].image.width, results[0].image.height
        boxes = results[0].predictions

        return width, height, boxes

    def calculate_score(
        self,
        boxes: list[dict],
    ) -> ModuleScore:
        # TODO: implement calculations
        score = ModuleScore(self.__class__.__name__)
        score.score = 1

        return score

    def score(
        self,
        image_path: str = None,
    ) -> ModuleScore:
        if not isinstance(image_path, str):
            # TODO: log or raise error
            return ModuleScore(self.__class__.__name__)

        image = imread(image_path)

        boxes = self.get_boxes(image)

        score = self.calculate_score(boxes)

        return score


if __name__ == "__main__":
    vas = VisualAlignmentScorer()
    # NOTE: to download the model for the first time
    # "api_key" must be passed to fetch from Roboflow

    image_str = "logo.png"

    score_from_str = vas.score(image_str)
    score_from_none = vas.score(None)

    print("str")
    print(score_from_str.score)
    print(score_from_str.warnings)

    print("none")
    print(score_from_none.score)
    print(score_from_none.warnings)
