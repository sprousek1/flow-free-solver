from PIL import Image
import numpy as np
from flowbot import *



REFERENCE_COLORS = {
    1: (255,0,0),     # red
    2: (255,127,0),    # orange
    3: (238,238,0),    # yellow
    4: (0,128,0),     # green
    5: (0,0,255),     # blue
}
EMPTY_BRIGHTNESS_THRESHOLD = 30
PATCH_RADIUS = 4  
OUTER_LINE_COLOR = (127,127,63)
INNER_LINE_COLOR = (110,110,54)


def sample_patch(image, center_y, center_x, radius=PATCH_RADIUS):
    return image[center_y][center_x]
    y0, y1 = center_y - radius, center_y + radius + 1
    x0, x1 = center_x - radius, center_x + radius + 1
    patch = image[y0:y1, x0:x1] 
    flat = patch.reshape(-1, 3)
    return np.median(flat, axis=0)

def is_empty(rgb):
    return np.mean(rgb) < EMPTY_BRIGHTNESS_THRESHOLD

def classify_color(rgb, palette=REFERENCE_COLORS):
    rgb = np.array(rgb, dtype=float)
    best_id, best_dist = None, float("inf")
    for color_id, ref in palette.items():
        ref = np.array(ref, dtype=float)
        dist = np.linalg.norm(rgb - ref)
        if dist < best_dist:
            best_dist = dist
            best_id = color_id
    return best_id, best_dist

def classify_cell(image, center_y, center_x):
    rgb = sample_patch(image, center_y, center_x)
    if is_empty(rgb):
        return 0, rgb, None
    color_id, dist = classify_color(rgb)
    return color_id, rgb, dist

def find_box(image, line=OUTER_LINE_COLOR, tol=20):
    diff = np.abs(image.astype(int) - np.array(line))
    mask = np.all(diff < tol, axis=2)
    if not mask.any():
        raise ValueError("No grid line color found")
    rows = np.any(mask, axis=1)
    cols = np.any(mask, axis=0)
    top, bottom = np.where(rows)[0][[0, -1]]
    left, right = np.where(cols)[0][[0, -1]]
    return (int(top), int(bottom), int(left), int(right))

def find_size(image, outer_line=OUTER_LINE_COLOR, inner_line=INNER_LINE_COLOR, tol=20):
    lineCounter = 0
    H, W = image.shape[:2]
    mid_y, mid_x = H // 2, W // 2
    top = None
    def matches(pixel):
        return np.all(np.abs(pixel.astype(int) - np.array(outer_line)) < tol) or np.all(np.abs(pixel.astype(int) - np.array(inner_line)) < tol)
    for y in range(H):
        if matches(image[y, mid_x]):
            lineCounter += 1
    return lineCounter - 1

def find_puzz(image):
    top, bottom, left, right = find_box(image)
    grid_size = find_size(image)
    puzzle = puzzle = np.zeros((grid_size, grid_size), dtype=int)
    height = bottom - top
    width = right - left
    cell_size = height // grid_size
    for i in range(grid_size):
        for j in range(grid_size):
            cell_y = (top + cell_size // 2)  + cell_size * i
            cell_x = (left + cell_size // 2)  + cell_size * j
            color_id, rgb, dist = classify_cell(image, cell_y, cell_x)
            puzzle[i][j] = color_id
    return puzzle



    return

img = np.array(Image.open("puzzle.png"))

img = np.array(Image.open("puzzle.png"))
if img.shape[2] == 4:
    img = img[:, :, :3]

puzz = find_puzz(img)
print(puzz)
heads = find_heads(puzz)
print(grow(puzz, heads))
# import matplotlib.pyplot as plt

# top, bottom, left, right = find_box(img)
# grid_size = find_size(img)
# cell_size = (bottom - top) // grid_size

# print(f"box: top={top}, bottom={bottom}, left={left}, right={right}")
# print(f"grid_size={grid_size}, cell_size={cell_size}")

# plt.imshow(img)
# for i in range(grid_size):
#     for j in range(grid_size):
#         cy = top + cell_size // 2 + cell_size * i
#         cx = left + cell_size // 2 + cell_size * j
#         plt.plot(cx, cy, 'wx', markersize=15, markeredgewidth=2)
# plt.show()