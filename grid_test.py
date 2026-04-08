import cv2
import numpy as np

cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()
    if not ret:
        break

    # Mirror view
    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    tile_h = h // 3
    tile_w = w // 3

    tiles = []

    # Slice into 3x3 tiles
    for row in range(3):
        for col in range(3):
            tile = frame[
                row*tile_h:(row+1)*tile_h,
                col*tile_w:(col+1)*tile_w
            ]
            tiles.append(tile)

    # Rebuild grid
    top = np.hstack(tiles[0:3])
    middle = np.hstack(tiles[3:6])
    bottom = np.hstack(tiles[6:9])

    grid = np.vstack([top, middle, bottom])

    # 🔥 DRAW GRID LINES (THIS WAS MISSING)

    for i in range(1, 3):
        # Vertical lines
        cv2.line(grid, (i * tile_w, 0), (i * tile_w, h), (0, 255, 0), 2)

        # Horizontal lines
        cv2.line(grid, (0, i * tile_h), (w, i * tile_h), (0, 255, 0), 2)

    cv2.imshow("3x3 Grid", grid)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()