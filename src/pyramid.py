"""Signed Gaussian and Laplacian pyramids in original pixel coordinates."""

from operator import index

import cv2
import numpy as np


BORDER = cv2.BORDER_REFLECT_101


def shapes(shape, reductions):
    """Return exact parent and child shapes, including the Gaussian residual."""
    reductions = index(reductions)
    if reductions < 0 or len(shape) != 2 or min(shape) < 1:
        raise ValueError("Dimensões ou profundidade inválidas")
    dimensions = [tuple(shape)]
    for _ in range(reductions):
        h, w = dimensions[-1]
        if min(h, w) < 2:
            raise ValueError("Pirâmide mais profunda que o recorte")
        dimensions.append(((h+1)//2, (w+1)//2))
    return dimensions


def upsample(image, shape):
    return cv2.pyrUp(image, dstsize=shape[::-1], borderType=BORDER)


def _image(image):
    if (np.ma.is_masked(image) or image.ndim != 2
            or image.dtype not in (np.float32, np.float64) or not np.isfinite(image).all()):
        raise ValueError("Pirâmide requer uma imagem finita de ponto flutuante")


def gaussian(image, reductions):
    _image(image)
    dimensions = shapes(image.shape, reductions)
    levels = [np.asarray(image)]
    for shape in dimensions[1:]:
        levels.append(cv2.pyrDown(levels[-1], dstsize=shape[::-1], borderType=BORDER))
    return tuple(levels)


def laplacian(image, reductions):
    levels = gaussian(image, reductions)
    details = [parent - upsample(child, parent.shape) for parent, child in zip(levels, levels[1:])]
    return (*details, levels[-1])


def reconstruct(levels):
    if not levels:
        raise ValueError("Pirâmide vazia")
    expected = shapes(levels[0].shape, len(levels)-1)
    for level, shape in zip(levels, expected):
        _image(level)
        if level.shape != shape or level.dtype != levels[0].dtype:
            raise ValueError("Níveis incompatíveis na reconstrução")
    result = levels[-1].copy()
    for level in reversed(levels[:-1]):
        result = level + upsample(result, level.shape)
    return result
