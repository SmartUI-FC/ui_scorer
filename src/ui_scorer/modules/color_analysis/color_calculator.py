from colormath.color_objects import sRGBColor, LabColor, HSVColor
from colormath.color_conversions import convert_color
from numpy import ndarray
from typing import Tuple
import numpy as np


def rgb_to_hsv(rgb: list) -> ndarray:
    color = sRGBColor(rgb[0], rgb[1], rgb[2])
    hsv = convert_color(color, HSVColor)
    return np.array([hsv.hsv_h, hsv.hsv_s, hsv.hsv_v])
    

def hsv_to_rgb(hsv_values: ndarray) -> tuple[int, int, int]:
    hsv_color = HSVColor(hsv_values[0], hsv_values[1], hsv_values[2])
    rgb_color = convert_color(hsv_color, sRGBColor)
    return (round(rgb_color.rgb_r), round(rgb_color.rgb_g), round(rgb_color.rgb_b))


def get_complementary(hsv_color: ndarray) -> ndarray:
    complementary_color = [hsv_color[0], hsv_color[1], hsv_color[2]]
    complementary_color[0] = add_angles(complementary_color[0], 180)
    return complementary_color


def get_triadic_colors(hsv_color: ndarray) -> Tuple[ndarray, ndarray]:
    triadic_color_1 = [hsv_color[0], hsv_color[1], hsv_color[2]]
    triadic_color_2 = [hsv_color[0], hsv_color[1], hsv_color[2]]
    
    triadic_color_1[0] = add_angles(triadic_color_1[0], 120)
    triadic_color_2[0] = substract_angles(triadic_color_2[0], 120)

    return triadic_color_1, triadic_color_2


def get_analogous(hsv_color: ndarray) -> Tuple[ndarray, ndarray]:
    analogous_color_1 = [hsv_color[0], hsv_color[1], hsv_color[2]]
    analogous_color_2 = [hsv_color[0], hsv_color[1], hsv_color[2]]
    
    analogous_color_1[0] = add_angles(analogous_color_1[0], 30)
    analogous_color_2[0] = substract_angles(analogous_color_2[0], 30)

    return analogous_color_1, analogous_color_2

def calc_difference(angle_1: float, angle_2: float) -> float:
    diff = abs(angle_1 - angle_2) % 360
    return min(diff, 360 - diff)


def add_angles(angle:float, add:float) -> float:
    res = angle + add
    if res > 360:
        res = res % 360
    return res

def substract_angles(angle:float, substract:float) -> float:
    res = angle - substract
    if res < 0:
        res += 360
    return res