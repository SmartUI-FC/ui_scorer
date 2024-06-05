from inference import get_model
from cv2 import imread
from cv2.typing import MatLike

from ui_scorer.models import Module, ModuleScore, ModuleWarning


ALIGNMENT_THRESHOLD_PERCENT = 5
MISALIGNMENT_THRESHOLD_PERCENT = 10
CONFIDENCE_THRESHOLD = 0.75
CLASSES = (
    "button",
    "heading",
    "image",
)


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

    def get_prediction(
        self,
        image: MatLike,
    ) -> tuple[int, int, list]:
        results = self.model.infer(image)

        width, height = results[0].image.width, results[0].image.height
        boxes = results[0].predictions

        return width, height, boxes

    def compare_box_lists(
        self,
        boxes1: list,
        boxes2: list,
        min_threshold: int,
        max_threshold: int,
        direction: str,  # "v" for vertical, "h" for horizontal
    ) -> tuple[int, list]:
        comparison_count = 0
        pairs = []
        seen = set()

        if direction == "v":
            get_box_bounds = lambda b: (
                int(b.y - b.height / 2),
                int(b.y + b.height / 2),
            )
        else:
            get_box_bounds = lambda b: (
                int(b.x - b.width / 2),
                int(b.x + b.width / 2),
            )

        for box1 in boxes1:
            for box2 in boxes2:
                if (box1.detection_id, box2.detection_id) in seen or (
                    box2.detection_id,
                    box1.detection_id,
                ) in seen:
                    continue
                is_aligned = False
                is_misaligned = False
                bounds1 = get_box_bounds(box1)
                bounds2 = get_box_bounds(box2)
                for bound1 in bounds1:
                    if is_aligned:
                        break
                    for bound2 in bounds2:
                        if is_aligned:
                            break
                        diff = abs(bound1 - bound2)
                        if diff <= min_threshold:
                            is_aligned = True
                        elif diff <= max_threshold:
                            is_misaligned = True
                if not is_aligned and is_misaligned:
                    pairs.append((box1, box2))
                comparison_count += 1
                seen.add((box1.detection_id, box2.detection_id))

        return comparison_count, pairs

    def calculate_score(
        self,
        prediction: list[dict],
    ) -> ModuleScore:
        # initialize score
        score = ModuleScore(self.__class__.__name__)

        # get attributes
        x_dim, y_dim = prediction[:2]
        alignment_threshold = max(x_dim, y_dim) * ALIGNMENT_THRESHOLD_PERCENT // 100
        misalignment_threshold = (
            max(x_dim, y_dim) * MISALIGNMENT_THRESHOLD_PERCENT // 100
        )
        boxes = list(
            filter(
                lambda b: b.class_name in CLASSES
                and b.confidence > CONFIDENCE_THRESHOLD,
                prediction[2],
            )
        )

        # not enough elements
        if len(boxes) <= 1:
            score.score = 0
            warn = VisualAlignmentWarning()
            warn.description = "Not enough elements were detected to generate a score"
            score.warnings.append(warn)
            return score

        # segment boxes
        # FIXME: overlap between corners of size (x_dim/4)*(y_dim/4), some by design, some not
        upper, lower, left, right = [], [], [], []
        upper_threshold = y_dim * 25 // 100
        lower_threshold = upper_threshold * 3
        left_threshold = x_dim * 25 // 100
        right_threshold = left_threshold * 3
        for box in boxes:
            if int(box.y - box.height / 2) < upper_threshold:
                upper.append(box)
            if int(box.y + box.height / 2) > lower_threshold:
                lower.append(box)
            if int(box.x - box.width / 2) < left_threshold:
                left.append(box)
            if int(box.x + box.width / 2) > right_threshold:
                right.append(box)

        # evaluate rules
        upper_sideways_count, upper_sideways_box_pairs = self.compare_box_lists(
            boxes1=upper,
            boxes2=upper,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="h",
        )
        upper_downwards_count, upper_downwards_box_pairs = self.compare_box_lists(
            boxes1=upper,
            boxes2=boxes,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="v",
        )
        left_sideways_count, left_sideways_box_pairs = self.compare_box_lists(
            boxes1=left,
            boxes2=boxes,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="h",
        )
        left_downwards_count, left_downwards_box_pairs = self.compare_box_lists(
            boxes1=left,
            boxes2=left,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="v",
        )
        lower_sideways_count, lower_sideways_box_pairs = self.compare_box_lists(
            boxes1=lower,
            boxes2=lower,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="h",
        )
        right_downwards_count, right_downwards_box_pairs = self.compare_box_lists(
            boxes1=right,
            boxes2=right,
            min_threshold=alignment_threshold,
            max_threshold=misalignment_threshold,
            direction="v",
        )

        # join all results
        count = (
            upper_sideways_count
            + upper_downwards_count
            + left_sideways_count
            + left_downwards_count
            + lower_sideways_count
            + right_downwards_count
        )
        all_box_pairs = (
            upper_sideways_box_pairs
            + upper_downwards_box_pairs
            + left_sideways_box_pairs
            + left_downwards_box_pairs
            + lower_sideways_box_pairs
            + right_downwards_box_pairs
        )

        # convert into warnings
        seen = set()
        for box1, box2 in all_box_pairs:
            if (box1.detection_id, box2.detection_id) in seen or (
                box2.detection_id,
                box1.detection_id,
            ) in seen:
                continue
            warn = VisualAlignmentWarning()
            warn.description = (
                f"Element '{box1.class_name}' at ({box1.x}, {box1.y}) is not aligned with"
                f" element '{box2.class_name}' at ({box2.x}, {box2.y})"
            )
            warn.locations = [
                (box1.x, box1.y),
                (box2.x, box2.y),
            ]
            score.warnings.append(warn)
            seen.add((box1.detection_id, box2.detection_id))

        # calculate score by subtracting error rate from unity
        score.score = 1 - len(score.warnings) / count

        return score

    def score(
        self,
        image_path: str = None,
    ) -> ModuleScore:
        if not isinstance(image_path, str):
            # TODO: log or raise error
            score = ModuleScore(self.__class__.__name__)
            warn = VisualAlignmentWarning()
            warn.description = "Invalid 'image_path'"
            score.warnings.append(warn)
            return score

        image = imread(image_path)

        prediction = self.get_prediction(image)

        score = self.calculate_score(prediction)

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
    for warn in score_from_str.warnings:
        print(warn.description)
        print(warn.locations)

    print("none")
    print(score_from_none.score)
    for warn in score_from_none.warnings:
        print(warn.description)
        print(warn.locations)
