import argparse
import os
import sys
import time

try:
  import cv2
except ImportError:  # pragma: no cover
  cv2 = None
from moduleObjectDetector import ObjectDetector
from moduleObjectDetector import ObjectDetectorOptions
import moduleUtils

def _mock():
  return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


# Continuously run Inference on images aquired from camera
def run(model: str, camera_id: int, width: int, height: int, num_threads: int,
        enable_edgetpu: bool, max_frames=None) -> None:

  # Variables to calculate FPS
  counter, fps = 0, 0
  start_time = time.time()

  if cv2 is None:
    print("opencv-python is not installed; cannot open the camera.")
    return

  # Start capturing video input from the camera
  cap = cv2.VideoCapture(camera_id)
  cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
  cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
  if not cap.isOpened():
    if _mock() or max_frames == 0:
      print("No camera available (mock/desktop). Skipping live detection.")
      return
    sys.exit(
        "ERROR: Unable to open webcam. Please verify your webcam settings."
    )

  # Visualization parameters
  row_size = 20  # pixels
  left_margin = 24  # pixels
  text_color = (0, 0, 255)  # red
  font_size = 1
  font_thickness = 1
  fps_avg_frame_count = 10

  # Initialize the object detection model
  options = ObjectDetectorOptions(
      num_threads=num_threads,
      score_threshold=0.3,
      max_results=3,
      enable_edgetpu=enable_edgetpu)
  detector = ObjectDetector(model_path=model, options=options)

  # Continuously capture images from the camera and run inference
  while cap.isOpened():
    success, image = cap.read()
    if not success:
      if _mock():
        print("Unable to read from webcam (mock mode); stopping.")
        break
      sys.exit(
          'ERROR: Unable to read from webcam. Please verify your webcam settings.'
      )

    counter += 1
    image = cv2.flip(image, 1)

    # Run object detection estimation using the model.
    detections = detector.detect(image)

    # Draw keypoints and edges on input image
    image = moduleUtils.visualize(image, detections)

    # Calculate the FPS
    if counter % fps_avg_frame_count == 0:
      end_time = time.time()
      fps = fps_avg_frame_count / (end_time - start_time)
      start_time = time.time()

    # Show the FPS
    fps_text = 'FPS = {:.1f}'.format(fps)
    text_location = (left_margin, row_size)
    cv2.putText(image, fps_text, text_location, cv2.FONT_HERSHEY_PLAIN,
                font_size, text_color, font_thickness)

    # Stop the program if the ESC key is pressed.
    if cv2.waitKey(1) == 27:
      break
    cv2.imshow('object_detector', image)

    if max_frames is not None and counter >= max_frames:
      break

  cap.release()
  cv2.destroyAllWindows()

def main():
  parser = argparse.ArgumentParser(
      formatter_class=argparse.ArgumentDefaultsHelpFormatter)
  parser.add_argument(
      '--model',
      help='Path of the object detection model.',
      required=False,
      default='efficientdet_lite0.tflite')
  parser.add_argument(
      '--cameraId', help='Id of camera.', required=False, type=int, default=0)
  parser.add_argument(
      '--frameWidth',
      help='Width of frame to capture from camera.',
      required=False,
      type=int,
      default=640)
  parser.add_argument(
      '--frameHeight',
      help='Height of frame to capture from camera.',
      required=False,
      type=int,
      default=480)
  parser.add_argument(
      '--numThreads',
      help='Number of CPU threads to run the model.',
      required=False,
      type=int,
      default=4)
  parser.add_argument(
      '--enableEdgeTPU',
      help='Whether to run the model on EdgeTPU.',
      action='store_true',
      required=False,
      default=False)
  parser.add_argument(
      '--maxFrames',
      help='Stop after this many frames (useful for smoke tests). 0 skips the camera.',
      required=False,
      type=int,
      default=None)
  args = parser.parse_args()

  run(args.model, int(args.cameraId), args.frameWidth, args.frameHeight,
      int(args.numThreads), bool(args.enableEdgeTPU), args.maxFrames)


if __name__ == '__main__':
  main()