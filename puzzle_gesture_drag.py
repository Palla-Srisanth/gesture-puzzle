import cv2
import mediapipe as mp
import numpy as np
import random
import math

cap = cv2.VideoCapture(0)

# Hand tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Puzzle state
solved_layout = [1,2,3,4,5,6,7,8,0]
layout = solved_layout.copy()
captured_image = None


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
                    (20,40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0,255,0), 2)

        cv2.imshow("Gesture Puzzle", display)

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

    # Slice original tiles
    original_tiles = []
    for r in range(3):
        for c in range(3):
            original_tiles.append(
                img[r*tile_h:(r+1)*tile_h,
                    c*tile_w:(c+1)*tile_w]
            )

    # Build puzzle tiles
    puzzle_tiles = []
    for val in layout:
        if val == 0:
            blank = np.zeros((tile_h, tile_w, 3), dtype=np.uint8)
            puzzle_tiles.append(blank)
        else:
            puzzle_tiles.append(original_tiles[val-1])

    grid = np.vstack([
        np.hstack(puzzle_tiles[0:3]),
        np.hstack(puzzle_tiles[3:6]),
        np.hstack(puzzle_tiles[6:9])
    ])

    # Draw grid lines
    for i in range(1,3):
        cv2.line(grid, (i*tile_w,0),(i*tile_w,h),(0,255,0),2)
        cv2.line(grid, (0,i*tile_h),(w,i*tile_h),(0,255,0),2)

    # ---------- HAND TRACKING ----------

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        hand = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(grid, hand, mp_hands.HAND_CONNECTIONS)

        # Fingertip positions
        ix = int(hand.landmark[8].x * w)
        iy = int(hand.landmark[8].y * h)

        tx = int(hand.landmark[4].x * w)
        ty = int(hand.landmark[4].y * h)

        # Pinch detection
        dist = math.hypot(ix - tx, iy - ty)

        empty = layout.index(0)
        er, ec = divmod(empty, 3)

        # ----- SAFE TILE DETECTION -----

        fr = iy // tile_h
        fc = ix // tile_w

        # Clamp inside grid (prevents crash)
        fr = max(0, min(2, fr))
        fc = max(0, min(2, fc))

        finger_index = fr * 3 + fc

        # ----- PINCH = GRAB -----
        if dist < 40:

            # Only allow move if adjacent to empty
            if (abs(fr - er) + abs(fc - ec)) == 1:

                swap = finger_index

                if 0 <= swap < 9:
                    layout[empty], layout[swap] = layout[swap], layout[empty]

    # ---------- WIN CHECK ----------
    if layout == solved_layout:
        cv2.putText(grid, "SOLVED!",
                    (w//2 - 120, h//2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.5, (0,255,0), 4)

    cv2.putText(grid,
        "Pinch to move tiles | N: New Photo | ESC: Exit",
        (10,30), cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (255,255,255), 2)

    cv2.imshow("Gesture Puzzle", grid)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('n'):
        captured_image = None

    elif key == 27:
        break


cap.release()
cv2.destroyAllWindows()