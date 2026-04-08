import cv2

# Open laptop camera
cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        print("Camera not working")
        break

    # Mirror view (feels natural)
    frame = cv2.flip(frame, 1)

    cv2.imshow("Live Camera", frame)

    # Press ESC to exit
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()