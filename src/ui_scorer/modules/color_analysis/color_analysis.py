from ui_scorer.models import Module, ModuleScore, ModuleWarning
from colorthief import ColorThief
from colormath.color_objects import sRGBColor, LabColor, HSVColor
from colormath.color_conversions import convert_color
from colormath import color_diff_matrix
import numpy as np
from numpy import ndarray

class ColorAnalysisWarning(ModuleWarning):
    colors_suggested: list[tuple[int, int, int]] = []

class ColorAnalysisScorer(Module):
    def __init__(self) -> None:
        self.module_score = ModuleScore(self.__class__.__name__)
        self.palette: list[list]
        self.complementary_colors: list[HSVColor] = []
        self.triadic_colors: list[HSVColor] = []
        self.analogous_colors: list[HSVColor] = []
        self.subscores: list[float] = []
        return
    
    # ==================== COLOR COMPATIBILITY SCORING =====================
    def get_lab_colors(self) -> tuple[list, list]:
        vectors = []
        matrices = []

        for color in self.palette:
            color_srgb = sRGBColor(color[0], color[1], color[2], is_upscaled=True)
            color_lab = convert_color(color_srgb, LabColor)
            vectors.append(np.array([color_lab.lab_l, color_lab.lab_a, color_lab.lab_b]))
            matrices.append(np.array([(color_lab.lab_l, color_lab.lab_a, color_lab.lab_b)]))

        return vectors, matrices
    
    def score_color_compatibility(self) -> None:
        
        vectors, matrices = self.get_lab_colors()
        deltas = []

        # Calculate color differences between the pallet
        for i in range(len(self.palette)):
            for j in range(i + 1, len(self.palette)):
                        delta_e = color_diff_matrix.delta_e_cie2000(vectors[i], matrices[j])
                        delta_e = delta_e.item()
                        deltas.append(delta_e)

        delta_sum = 0
        for i in range(len(deltas)):
             delta_sum += deltas[i]
        
        score = delta_sum / len(deltas) / 50.0

        # print("Compatibility ", score)

        if score < 0.6:
            warning = ColorAnalysisWarning()
            warning.description = (
                 f"The colors used in this website are not very compatible or are too similar, which may lead to users finding it odd looking"
            )
            self.module_score.warnings.append(warning)

        self.subscores.append(score)
    

    # ==================== COLOR HARMONY SCORING =====================
    #TODO: Suggest colors
    def rgb_to_hsv(self, rgb) -> ndarray:
        color = sRGBColor(rgb[0], rgb[1], rgb[2])
        hsv = convert_color(color, HSVColor)
        return np.array([hsv.hsv_h, hsv.hsv_s, hsv.hsv_v])
    
    def hsv_to_rgb(self, hsv_values: ndarray) -> tuple[int, int, int]:
        hsv_color = HSVColor(hsv_values[0], hsv_values[1], hsv_values[2])
        rgb_color = convert_color(hsv_color, sRGBColor)
        return (round(rgb_color.rgb_r), round(rgb_color.rgb_g), round(rgb_color.rgb_b))

    def calculate_complementary_score(self, hsv_colors: list[ndarray]):
        total_score = 0
        num_comparisons = 0

        for i in range(len(hsv_colors)):
            complementary_color = hsv_colors[i]
            complementary_color[0] = complementary_color[0] + 180
            if complementary_color[0] > 360:
                complementary_color[0] = complementary_color[0] - 360

            for j in range(i + 1, len(hsv_colors)):
                hue_diff = abs(hsv_colors[i][0] - hsv_colors[j][0])
                if hue_diff > 180:
                    hue_diff = 180 - (hue_diff - 180)
                total_score += hue_diff
                num_comparisons += 1
                
                if abs(180 - hue_diff) < 15:
                    self.complementary_colors.append(complementary_color)

        average = total_score / num_comparisons
        normalized_score = average / 180
        return normalized_score

    def calculate_analogous_score(self, hsv_colors: list[ndarray]):
        total_score = 0
        num_comparisons = 0

        for i in range(len(hsv_colors)):
            analogous_color = hsv_colors[i]
            analogous_color[0] = abs(analogous_color[0] - 30)
            if analogous_color[0] > 360:
                analogous_color[0] = analogous_color[0] - 360

            for j in range(len(hsv_colors)):
                hue_diff = abs(hsv_colors[i][0] - hsv_colors[j][0])
                if hue_diff > 180:
                    hue_diff = 180 - (hue_diff - 180)
                score = max(30 - abs(30 - hue_diff), 0) 
                total_score += score
                num_comparisons += 1
                if abs(30 - hue_diff) < 10:
                    self.analogous_colors.append(analogous_color)


        average_score = total_score / num_comparisons
        normalized_score = average_score / 30 
        return normalized_score    

    def calculate_triadic_score(self, hsv_colors: list[ndarray]):
        total_score = 0
        num_comparisons = 0

        for i in range(len(hsv_colors)):
            triadic_color = hsv_colors[i]
            triadic_color[0] = abs(triadic_color[0] - 30)
            if triadic_color[0] > 360:
                triadic_color[0] = triadic_color[0] - 360

            for j in range(len(hsv_colors)):
                hue_diff = abs(hsv_colors[i][0] - hsv_colors[j][0])
                if hue_diff > 180:
                    hue_diff = 180 - (hue_diff - 180)
                score = max(120 - abs(120 - hue_diff), 0) 
                total_score += score
                num_comparisons += 1

                if abs(120 - hue_diff) < 10:
                    self.triadic_colors.append(triadic_color)

        
        average_score = total_score / num_comparisons
        normalized_score = average_score / 120 
        return normalized_score 
    
    
    def score_color_harmony(self) -> None:

        hsv_colors = [self.rgb_to_hsv(rgb) for rgb in self.palette]
        complementary_score = self.calculate_complementary_score(hsv_colors)
        analogous_score = self.calculate_analogous_score(hsv_colors)
        triadic_score = self.calculate_triadic_score(hsv_colors)

        complementary_threshold = 0.6
        analogous_threshold = 0.32
        triadic_threshold = 0.5

        weighted_complementary_score = min((complementary_score / complementary_threshold), 1)
        weighted_analogous_score = min((analogous_score / analogous_threshold), 1)
        weighted_triadic_score = min((triadic_score / triadic_threshold), 1)
        print(complementary_score, analogous_score, triadic_score)
        print(weighted_complementary_score, weighted_analogous_score, weighted_triadic_score)
          
        self.subscores.append(weighted_analogous_score)
        self.subscores.append(weighted_complementary_score)
        self.subscores.append(weighted_triadic_score)

        if weighted_complementary_score < 0.8 and weighted_analogous_score < 0.4 and weighted_triadic_score < 0.4:
            warning = ColorAnalysisWarning()
            warning.description = (
                f"The color palette is very sparse, try complementary colors for contrast and vibrancy,"
                f" analogous for balance or triadic for balance and dynamism"
            )
            warning.colors_suggested = [self.hsv_to_rgb(hsv) for hsv in [self.complementary_colors[0], self.analogous_colors[0], self.triadic_colors[0]]]
            self.module_score.warnings.append(warning)
        else:
            if weighted_complementary_score < 0.7 and weighted_analogous_score > 0.5:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette lacks some contrast, this might make your website look bland or hard "
                    f"to read, try using some complementary colors to get some contrast"
                )
                warning.colors_suggested = [self.hsv_to_rgb(hsv) for hsv in self.complementary_colors[:2]]
                self.module_score.warnings.append(warning)
            if weighted_analogous_score < 0.5:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette might use some cohesiveness, try adding more similar colors to make "
                    f"the website more harmonious and cohesive"
                )
                warning.colors_suggested = [self.hsv_to_rgb(hsv) for hsv in self.analogous_colors[:2]]
                self.module_score.warnings.append(warning)
            if weighted_triadic_score < 0.8:
                warning = ColorAnalysisWarning()
                warning.description = (
                    f"The color palette might use some balance, using some triadic colors adds balance and "
                    f"dynamism"
                )
                warning.colors_suggested = [self.hsv_to_rgb(hsv) for hsv in self.triadic_colors[:2]]
                self.module_score.warnings.append(warning)



    def calculate_score(self) -> None:
        brute_score = 0.0
        for i in range(len(self.subscores)):
            brute_score += self.subscores[i]

        self.module_score.score = brute_score / len(self.subscores)
    
        return 
        

    def score(self, 
              image_path: str = None,
    ) -> ModuleScore:
        
        self.complementary_colors = []
        self.triadic_colors = []
        self.analogous_colors = []
        self.subscores = []
        self.module_score.warnings = []

        color_thief = ColorThief(image_path)
        dominant_color = color_thief.get_color()
        self.palette = list(color_thief.get_palette(color_count=6))
        print("Palette: ", self.palette)
        print("Dominant: ", dominant_color)

        self.score_color_compatibility()
        self.score_color_harmony()

        self.calculate_score()

        return self.module_score