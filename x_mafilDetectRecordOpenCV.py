"""OpenCV Haar-cascade experiment: record while a face/body is in view.

Runs only as a script so the file can be imported in smoke tests. Camera
open is skipped in mock mode.
"""

import datetime
import os
import time

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None


SECONDS_TO_RECORD_AFTER_DETECTION = 5


def _mock():
    return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


def run(camera_id=0):
    if cv2 is None:
        print("opencv-python is not installed; cannot run the OpenCV recorder.")
        return
    if _mock():
        print("Mock mode: skipping live OpenCV capture.")
        return

    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print("Unable to open camera {}".format(camera_id))
        return

    # Open CV Built in Face and Body Classifiers (These classifiers use greyscale images).
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    body_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_fullbody.xml"
    )

    detection = False
    detection_stopped_time = None
    timer_started = False
    out = None

    frame_size = (int(cap.get(3)), int(cap.get(4)))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Unable to read from camera")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Scale Factor determines scale and accuracy of scale.
            # Set 1.3 - 1.5. Low low very accurate but long time to run.
            # Min number of neighbours. 2 - 6, 5 good middleground.
            # If there are 5 overlapping boxes then equals one.
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            bodies = body_cascade.detectMultiScale(gray, 1.3, 5)

            if len(faces) + len(bodies) > 0:
                if detection:
                    timer_started = False
                else:
                    detection = True
                    current_time = datetime.datetime.now().strftime("%d-%m-%Y-%H-%M-%S")
                    out = cv2.VideoWriter(
                        "{}.mp4".format(current_time), fourcc, 20, frame_size
                    )
                    print("Unknown Person. Started Recording.")
            elif detection:
                if timer_started:
                    if time.time() - detection_stopped_time >= SECONDS_TO_RECORD_AFTER_DETECTION:
                        detection = False
                        timer_started = False
                        if out is not None:
                            out.release()
                            out = None
                        print("Stopped Recording.")
                else:
                    timer_started = True
                    detection_stopped_time = time.time()

            if detection and out is not None:
                out.write(frame)

            cv2.imshow("Mafil Cam", frame)

            if cv2.waitKey(1) == ord("q"):
                break
    finally:
        if out is not None:
            out.release()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
