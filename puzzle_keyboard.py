import cv2
import numpy as np
import random

# Open laptop camera
cap = cv2.VideoCapture(0)

# Initial solved layout (0 = empty tile)
layout = [1, 2, 3,
          4, 5, 6,
          7, 8, 0]

# Shuffle puzzle at start
random.shuffle(layout)

while True:

    ret, frame = cap.read()
    if not ret:
        break

    # Mirror view
    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape
    tile_h = h // 3
    tile_w = w // 3

    # Slice original tiles from live video
    original_tiles = []

    for row in range(3):
        for col in range(3):
            tile = frame[
                row*tile_h:(row+1)*tile_h,
                col*tile_w:(col+1)*tile_w
            ]
            original_tiles.append(tile)

    # Build puzzle using layout mapping
    puzzle_tiles = []

    for val in layout:

        if val == 0:
            # Black empty tile
            blank = np.zeros((tile_h, tile_w, 3), dtype=np.uint8)
            puzzle_tiles.append(blank)
        else:
            puzzle_tiles.append(original_tiles[val - 1])

    # Reassemble puzzle grid
    top = np.hstack(puzzle_tiles[0:3])
    mid = np.hstack(puzzle_tiles[3:6])
    bot = np.hstack(puzzle_tiles[6:9])

    grid = np.vstack([top, mid, bot])

    # Draw grid lines
    for i in range(1, 3):
        cv2.line(grid, (i * tile_w, 0), (i * tile_w, h), (0, 255, 0), 2)
        cv2.line(grid, (0, i * tile_h), (w, i * tile_h), (0, 255, 0), 2)

    cv2.imshow("Sliding Puzzle", grid)

    # Get key input
    key = cv2.waitKey(1) & 0xFF

    # Find empty tile position
    empty = layout.index(0)
    r, c = divmod(empty, 3)

    # W A S D controls

    # Move UP (tile below moves up)
    if key == ord('w') and r < 2:
        swap = empty + 3
        layout[empty], layout[swap] = layout[swap], layout[empty]

    # Move DOWN
    elif key == ord('s') and r > 0:
        swap = empty - 3
        layout[empty], layout[swap] = layout[swap], layout[empty]

    # Move LEFT
    elif key == ord('a') and c < 2:
        swap = empty + 1
        layout[empty], layout[swap] = layout[swap], layout[empty]

    # Move RIGHT
    elif key == ord('d') and c > 0:
        swap = empty - 1
        layout[empty], layout[swap] = layout[swap], layout[empty]

    # ESC to exit
    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()