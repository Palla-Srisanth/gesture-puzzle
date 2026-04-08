import cv2
import numpy as np
import random

cap = cv2.VideoCapture(0)

solved_layout = [1, 2, 3,
                 4, 5, 6,
                 7, 8, 0]

layout = solved_layout.copy()

captured_image = None


# ---------- SOLVABLE SHUFFLE ----------
def shuffle_puzzle(layout, moves=50):

    for _ in range(moves):

        empty = layout.index(0)
        r, c = divmod(empty, 3)

        possible = []

        if r > 0: possible.append(empty - 3)
        if r < 2: possible.append(empty + 3)
        if c > 0: possible.append(empty - 1)
        if c < 2: possible.append(empty + 1)

        swap = random.choice(possible)
        layout[empty], layout[swap] = layout[swap], layout[empty]


while True:

    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    display = frame.copy()

    # ---------- CAPTURE MODE ----------
    if captured_image is None:

        cv2.putText(display, "Press C to Capture Photo",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

        cv2.imshow("Snapshot Puzzle", display)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            captured_image = frame.copy()
            layout = solved_layout.copy()
            shuffle_puzzle(layout)

        elif key == 27:
            break

        continue


    # ---------- PUZZLE MODE ----------

    img = captured_image

    h, w, _ = img.shape
    tile_h = h // 3
    tile_w = w // 3

    original_tiles = []

    for row in range(3):
        for col in range(3):
            tile = img[
                row*tile_h:(row+1)*tile_h,
                col*tile_w:(col+1)*tile_w
            ]
            original_tiles.append(tile)

    puzzle_tiles = []

    for val in layout:

        if val == 0:
            blank = np.zeros((tile_h, tile_w, 3), dtype=np.uint8)
            puzzle_tiles.append(blank)
        else:
            puzzle_tiles.append(original_tiles[val - 1])

    top = np.hstack(puzzle_tiles[0:3])
    mid = np.hstack(puzzle_tiles[3:6])
    bot = np.hstack(puzzle_tiles[6:9])

    grid = np.vstack([top, mid, bot])

    # Draw grid
    for i in range(1, 3):
        cv2.line(grid, (i * tile_w, 0), (i * tile_w, h), (0, 255, 0), 2)
        cv2.line(grid, (0, i * tile_h), (w, i * tile_h), (0, 255, 0), 2)

    # WIN CHECK
    if layout == solved_layout:
        cv2.putText(grid, "SOLVED!",
                    (w//2 - 120, h//2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.5, (0, 255, 0), 4)

    # UI text
    cv2.putText(grid,
                "WASD: Move | R: Shuffle | N: New Photo | ESC: Exit",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 2)

    cv2.imshow("Snapshot Puzzle", grid)

    key = cv2.waitKey(1) & 0xFF

    empty = layout.index(0)
    r, c = divmod(empty, 3)

    # Movement
    if key == ord('w') and r < 2:
        swap = empty + 3
        layout[empty], layout[swap] = layout[swap], layout[empty]

    elif key == ord('s') and r > 0:
        swap = empty - 3
        layout[empty], layout[swap] = layout[swap], layout[empty]

    elif key == ord('a') and c < 2:
        swap = empty + 1
        layout[empty], layout[swap] = layout[swap], layout[empty]

    elif key == ord('d') and c > 0:
        swap = empty - 1
        layout[empty], layout[swap] = layout[swap], layout[empty]

    # Shuffle again
    elif key == ord('r'):
        layout = solved_layout.copy()
        shuffle_puzzle(layout)

    # Take new photo
    elif key == ord('n'):
        captured_image = None

    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()