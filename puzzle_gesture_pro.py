import cv2
import mediapipe as mp
import numpy as np
import random
import math
import time

cap = cv2.VideoCapture(0)

# Hand tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Puzzle state
solved_layout = [1,2,3,4,5,6,7,8,0]
layout = solved_layout.copy()
captured_image = None

start_time = None
moves = 0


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

        cv2.putText(display, "GESTURE PUZZLE",
                    (80,120), cv2.FONT_HERSHEY_SIMPLEX,
                    1.5, (0,255,0), 3)

        cv2.putText(display, "Press C to Capture Photo",
                    (60,200), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255,255,255), 2)

        cv2.imshow("Gesture Puzzle Pro", display)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            captured_image = frame.copy()
            layout = solved_layout.copy()
            shuffle_puzzle(layout)
            start_time = time.time()
            moves = 0

        elif key == 27:
            break

        continue


    # ---------- PUZZLE MODE ----------

    img = captured_image
    h, w, _ = img.shape
    tile_h = h // 3
    tile_w = w // 3

    original_tiles = []
    for r in range(3):
        for c in range(3):
            original_tiles.append(
                img[r*tile_h:(r+1)*tile_h,
                    c*tile_w:(c+1)*tile_w]
            )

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

        ix = int(hand.landmark[8].x * w)
        iy = int(hand.landmark[8].y * h)

        tx = int(hand.landmark[4].x * w)
        ty = int(hand.landmark[4].y * h)

        dist = math.hypot(ix - tx, iy - ty)

        empty = layout.index(0)
        er, ec = divmod(empty, 3)

        fr = max(0, min(2, iy // tile_h))
        fc = max(0, min(2, ix // tile_w))

        finger_index = fr * 3 + fc

        # ----- HOVER HIGHLIGHT -----
        cv2.rectangle(grid,
                      (fc*tile_w, fr*tile_h),
                      ((fc+1)*tile_w, (fr+1)*tile_h),
                      (0,255,255), 3)

        # ----- PINCH MOVE -----
        if dist < 40:
            if (abs(fr - er) + abs(fc - ec)) == 1:
                swap = finger_index
                layout[empty], layout[swap] = layout[swap], layout[empty]
                moves += 1
                time.sleep(0.15)  # prevents rapid multiple moves

    # ---------- TIMER ----------
    elapsed = int(time.time() - start_time)

    cv2.putText(grid, f"Time: {elapsed}s",
                (10, h-20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255,255,255), 2)

    cv2.putText(grid, f"Moves: {moves}",
                (w-150, h-20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255,255,255), 2)

    # ---------- WIN ----------
    if layout == solved_layout:
        cv2.putText(grid, "SOLVED!",
                    (w//2 - 120, h//2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.5, (0,255,0), 4)

    cv2.putText(grid,
        "Pinch to move | N: New Photo | ESC: Exit",
        (10,30), cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (255,255,255), 2)

    cv2.imshow("Gesture Puzzle Pro", grid)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('n'):
        captured_image = None

    elif key == 27:
        break


cap.release()
cv2.destroyAllWindows()