import cv2
import numpy as np


ANALYSIS_WIDTH = 384
ANALYSIS_HEIGHT = 216
ANALYSIS_FPS = 10

SCENE_ARROW = (0, 255, 255, 255)
LOCAL_ARROW = (255, 255, 0, 255)
GRID_LINE = (235, 235, 235, 110)

cv2.setNumThreads(1)


def track_features(previous, current):
    corners = cv2.goodFeaturesToTrack(previous, maxCorners=300, qualityLevel=0.01, minDistance=7)
    if corners is None:
        return np.empty((0, 2), dtype=np.float32), np.empty((0, 2), dtype=np.float32)

    options = {"winSize": (21, 21), "maxLevel": 3}
    targets, forward, error = cv2.calcOpticalFlowPyrLK(previous, current, corners, None, **options)
    returned, backward, _ = cv2.calcOpticalFlowPyrLK(current, previous, targets, None, **options)
    # Discard tracks that cannot be followed back to their starting pixel.
    round_trip_error = np.linalg.norm((corners - returned).reshape(-1, 2), axis=1)
    reliable = forward.ravel() & backward.ravel() & (round_trip_error < 1.25) & (error.ravel() < 25)
    return corners.reshape(-1, 2)[reliable.astype(bool)], targets.reshape(-1, 2)[reliable.astype(bool)]


def fit_scene_motion(starts, ends, width, height):
    if len(starts) < 8:
        return None

    transform, inliers = cv2.estimateAffinePartial2D(
        starts, ends, method=cv2.RANSAC, ransacReprojThreshold=1.5,
    )
    if transform is None:
        return None

    support = starts[inliers.ravel().astype(bool)]
    if len(support) < max(8, len(starts) * 0.55):
        return None
    # A cluster on a single moving object is insufficient to draw a scene-wide field.
    if np.any(np.ptp(support, axis=0) < (width * 0.4, height * 0.4)):
        return None
    return transform


def motion_grid(source_width, source_height):
    # Show each 16-pixel macroblock through 1080p and cap the grid at 128 cells per axis.
    cell_size = 16 * ((max(source_width, source_height) + 2047) // 2048)
    x_edges = np.append(np.arange(0, source_width, cell_size), source_width)
    y_edges = np.append(np.arange(0, source_height, cell_size), source_height)
    canvas_width = max(ANALYSIS_WIDTH, (len(x_edges) - 1) * 8)
    canvas_height = max(ANALYSIS_HEIGHT, (len(y_edges) - 1) * 8)
    return (
        np.rint(x_edges * canvas_width / source_width).astype(int),
        np.rint(y_edges * canvas_height / source_height).astype(int),
    )


def motion_estimator():
    estimator = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    estimator.setFinestScale(1)
    return estimator


def draw_arrows(canvas, origins, displacements, max_lengths, color):
    if not len(origins):
        return
    magnitudes = np.linalg.norm(displacements, axis=1)
    lengths = np.minimum(max_lengths, np.maximum(3, magnitudes * 3))[:, None]
    directions = displacements / magnitudes[:, None]
    normals = directions[:, [1, 0]] * [-1, 1]
    tips = origins + directions * lengths
    necks = tips - directions * lengths * 0.45
    body = normals * 0.65
    head = normals * np.minimum(2, lengths * 0.42)
    polygons = np.stack(
        (origins + body, necks + body, necks + head, tips,
         necks - head, necks - body, origins - body),
        axis=1,
    )
    polygons = list(np.rint(polygons * 16).astype(np.int32))
    cv2.polylines(canvas, polygons, True, (0, 0, 0, 255), 2, shift=4)
    cv2.fillPoly(canvas, polygons, color, shift=4)


def render_motion_overlay(previous, current, grid, estimator=None):
    x_edges, y_edges = grid
    width, height = x_edges[-1], y_edges[-1]
    canvas = np.zeros((height, width, 4), dtype=np.uint8)
    for x in x_edges[:-1]:
        canvas[:, x] = GRID_LINE
    for y in y_edges[:-1]:
        canvas[y, :] = GRID_LINE
    if previous is None:
        return canvas

    x_centers = (x_edges[:-1] + x_edges[1:]) / 2
    y_centers = (y_edges[:-1] + y_edges[1:]) / 2
    centers = np.stack(np.meshgrid(x_centers, y_centers), axis=-1).reshape(-1, 2)
    max_lengths = (np.minimum.outer(np.diff(y_edges), np.diff(x_edges)) * 0.42).ravel()
    displayable = max_lengths >= 2
    # Work in the same fixed-size frames regardless of the resolution of the export.
    overlay_scale = np.array([width / ANALYSIS_WIDTH, height / ANALYSIS_HEIGHT])
    analysis_centers = (centers + 0.5) / overlay_scale - 0.5
    columns, rows = np.clip(
        np.rint(analysis_centers), 0, [ANALYSIS_WIDTH - 1, ANALYSIS_HEIGHT - 1],
    ).astype(int).T

    starts, ends = track_features(previous, current)
    transform = fit_scene_motion(starts, ends, ANALYSIS_WIDTH, ANALYSIS_HEIGHT)
    if estimator is None:
        estimator = motion_estimator()
    flow = estimator.calc(previous, current, None)[rows, columns]
    texture = cv2.cornerMinEigenVal(previous, blockSize=9)[rows, columns]
    # Avoid displaying dense estimates in featureless regions.
    local = displayable & (texture > 0.00004) & (np.linalg.norm(flow, axis=1) >= 0.75)
    if transform is not None:
        scene_flow = analysis_centers @ transform[:, :2].T + transform[:, 2] - analysis_centers
        local &= np.linalg.norm(flow - scene_flow, axis=1) > 1.5
        scene = displayable & ~local & (np.linalg.norm(scene_flow, axis=1) >= 0.25)
        draw_arrows(canvas, centers[scene], scene_flow[scene] * overlay_scale, max_lengths[scene], SCENE_ARROW)
    draw_arrows(canvas, centers[local], flow[local] * overlay_scale, max_lengths[local], LOCAL_ARROW)
    return canvas
