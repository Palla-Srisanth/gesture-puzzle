import cv2
import mediapipe as mp
import numpy as np
import random
import math
import time

cap = cv2.VideoCapture(0)

# ---------- HAND TRACKING ----------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# ---------- PUZZLE STATE ----------
solved_layout = [1,2,3,4,5,6,7,8,0]
layout = solved_layout.copy()
captured_image = None

start_time = None
moves = 0
last_move_time = 0

solved = False
final_time = 0
anim_phase = 0


# ---------- DRAW SHADOW TEXT ----------
def draw_text(img, text, pos, scale=0.7, color=(0,255,255), thick=2):
    x, y = pos
    cv2.putText(img, text, (x+2, y+2),
                cv2.FONT_HERSHEY_DUPLEX,
                scale, (0,0,0), thick+2, cv2.LINE_AA)
    cv2.putText(img, text, (x, y),
                cv2.FONT_HERSHEY_DUPLEX,
                scale, color, thick, cv2.LINE_AA)


# ---------- SOLVABLE SHUFFLE ----------
def shuffle_puzzle(layout, moves=60):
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

    # =========================================================
    # 🟢 CAPTURE SCREEN
    # =========================================================
    if captured_image is None:

        draw_text(display, "TOUCHLESS GESTURE PUZZLE",
                  (40,100), 1.1, (0,255,255), 3)

        draw_text(display, "Press C to Capture Photo",
                  (70,180), 0.9, (255,255,255), 2)

        draw_text(display, "Solve using pinch gesture",
                  (110,240), 0.7, (200,200,200), 2)

        cv2.imshow("Gesture Puzzle Final", display)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            captured_image = frame.copy()
            layout = solved_layout.copy()
            shuffle_puzzle(layout)

            start_time = time.time()
            moves = 0
            last_move_time = 0
            solved = False

        elif key == 27:
            break

        continue


    # =========================================================
    # 🔵 PUZZLE SCREEN
    # =========================================================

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

    # Grid lines
    for i in range(1,3):
        cv2.line(grid, (i*tile_w,0),(i*tile_w,h),(0,255,0),2)
        cv2.line(grid, (0,i*tile_h),(w,i*tile_h),(0,255,0),2)

    # =========================================================
    # ✋ HAND CONTROL (disabled if solved)
    # =========================================================

    if not solved:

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

            # Hover highlight
            cv2.rectangle(grid,
                          (fc*tile_w, fr*tile_h),
                          ((fc+1)*tile_w, (fr+1)*tile_h),
                          (0,255,255), 3)

            # Pinch move
            now = time.time()
            if dist < 40 and (now - last_move_time) > 0.3:
                if (abs(fr - er) + abs(fc - ec)) == 1:
                    layout[empty], layout[finger_index] = \
                        layout[finger_index], layout[empty]

                    moves += 1
                    last_move_time = now

    # =========================================================
    # ⏱ TIMER
    # =========================================================

    if not solved:
        elapsed = int(time.time() - start_time)
    else:
        elapsed = final_time

    draw_text(grid, f"Time: {elapsed}s", (10, h-20))
    draw_text(grid, f"Moves: {moves}", (w-170, h-20))

    # =========================================================
    # 🏆 WIN DETECTION
    # =========================================================

    if not solved and layout == solved_layout:
        solved = True
        final_time = int(time.time() - start_time)

    if solved:

        anim_phase += 1
        glow = int(120 + 120 * math.sin(anim_phase * 0.1))

        # Glowing border
        cv2.rectangle(grid, (5,5), (w-5,h-5),
                      (0, glow, 255), 6)

        draw_text(grid, "SOLVED!",
                  (w//2 - 120, h//2),
                  1.6, (0,255,0), 4)

        draw_text(grid, f"Final Time: {final_time}s",
                  (w//2 - 130, h//2 + 60),
                  0.8, (255,255,255), 2)

        # Confetti dots
        for _ in range(20):
            x = random.randint(0, w)
            y = random.randint(0, h)
            cv2.circle(grid, (x,y), 3,
                       (0,255,255), -1)

    draw_text(grid,
        "Pinch to move | N: New Photo | ESC: Exit",
        (10,30), 0.6, (200,200,200), 2)

    cv2.imshow("Gesture Puzzle Final", grid)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('n'):
        captured_image = None

    elif key == 27:
        break


cap.release()
cv2.destroyAllWindows()