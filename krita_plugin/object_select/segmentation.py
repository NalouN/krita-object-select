"""Finds an object inside a rough selection (numpy, OpenCV, ONNX Runtime). Does not import Krita or Qt.

Both methods take a BGR ``uint8`` image and return a ``uint8`` mask of the same size: 0 outside the object,
255 inside, with a slightly soft edge.
"""
import os

import cv2
import numpy as np

GRABCUT_MAX_SIDE = 1000  # GrabCut gets slow on large images: it works on a reduced copy
GRABCUT_ITERATIONS = 5
SAM_SIDE = 1024          # input size expected by MobileSAM
CRUMB_RATIO = 0.005      # AI: parts smaller than this, compared to the largest one, are noise

ENCODER_FILE = "mobile_sam_image_encoder.onnx"
DECODER_FILE = "sam_mask_decoder_single.onnx"


class ObjectNotFound(Exception):
    """Nothing in the selection looks like an object."""


class NoBackground(Exception):
    """The selection covers the whole image, so GrabCut has no background to compare with."""


def grabcut(bgr, selection):
    """Separates the object from the background by colour. ``selection`` is the rough mask (0..255)."""
    h, w = selection.shape
    outside = selection == 0
    scale = min(1.0, GRABCUT_MAX_SIDE / max(w, h))
    if scale < 1.0:
        size = (max(1, int(w * scale)), max(1, int(h * scale)))
        bgr = cv2.resize(bgr, size, interpolation=cv2.INTER_AREA)
        selection = cv2.resize(selection, size, interpolation=cv2.INTER_NEAREST)

    inside = selection > 127
    if not inside.any():
        raise ObjectNotFound()
    if inside.all():
        raise NoBackground()

    labels = np.where(inside, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
    background, foreground = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, labels, None, background, foreground, GRABCUT_ITERATIONS, cv2.GC_INIT_WITH_MASK)
    found = (labels == cv2.GC_FGD) | (labels == cv2.GC_PR_FGD)
    mask = _finish(_largest_part(found), w, h)
    mask[outside] = 0  # enlarging and softening the edge can go a few pixels too far
    return mask


class MobileSam:
    """MobileSAM on the processor. The models are loaded once and kept in memory."""

    def __init__(self, models_dir):
        import onnxruntime  # only needed by the AI version

        onnxruntime.disable_telemetry_events()  # on by default in Microsoft's Windows builds

        def load(name):
            return onnxruntime.InferenceSession(os.path.join(models_dir, name), providers=["CPUExecutionProvider"])

        self._encoder = load(ENCODER_FILE)
        self._decoder = load(DECODER_FILE)

    def segment(self, bgr, box):
        """Selects the object framed by ``box``: (left, top, right, bottom) in image pixels."""
        h, w = bgr.shape[:2]
        scale = SAM_SIDE / max(w, h)
        size = (max(1, round(w * scale)), max(1, round(h * scale)))
        rgb = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), size,
                         interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR).astype(np.float32)
        embedding = self._encoder.run(None, {self._encoder.get_inputs()[0].name: rgb})[0]

        left, top, right, bottom = (value * scale for value in box)
        masks = self._decoder.run(["masks"], {
            "image_embeddings": embedding,
            "point_coords": np.array([[[left, top], [right, bottom]]], np.float32),
            "point_labels": np.array([[2, 3]], np.float32),  # 2 and 3: corners of a box
            "mask_input": np.zeros((1, 1, 256, 256), np.float32),
            "has_mask_input": np.zeros(1, np.float32),
            "orig_im_size": np.array([h, w], np.float32),
        })[0]
        return _finish(_drop_crumbs(masks[0, 0] > 0), w, h)


def _parts(found):
    """Label of each pixel, and area of each label. Label 0 is the background, with an area of 0."""
    count, labels, stats, _ = cv2.connectedComponentsWithStats(found.astype(np.uint8), connectivity=8)
    if count < 2:
        raise ObjectNotFound()
    areas = stats[:, cv2.CC_STAT_AREA].copy()
    areas[0] = 0
    return labels, areas


def _largest_part(found):
    labels, areas = _parts(found)
    return labels == int(np.argmax(areas))


def _drop_crumbs(found):
    """Removes specks but keeps the real separate parts of an object."""
    labels, areas = _parts(found)
    return (areas >= max(1, areas.max() * CRUMB_RATIO))[labels]


def _finish(found, w, h):
    mask = found.astype(np.uint8) * 255
    if mask.shape != (h, w):
        # Enlarge, then cut again: otherwise the edge would get blurrier as the image gets larger.
        mask = np.where(cv2.resize(mask, (w, h), interpolation=cv2.INTER_LINEAR) > 127, 255, 0).astype(np.uint8)
    return cv2.GaussianBlur(mask, (3, 3), 0)
