# """A short version of a hand tracker: will count fingers and recognize handsigns"""

# # ------------------- 1. Install and set up dependencies ------------------

# import shutil
# import time
# import urllib.request
# from dataclasses import dataclass
# from pathlib import Path

# import cv2
# import mediapipe as mp

# HAND_CONNECTIONS = [
#     (1, 2),
#     (2, 3),
#     (3, 4),
#     (5, 6),
#     (6, 7),
#     (7, 8),
#     (9, 10),
#     (10, 11),
#     (11, 12),
#     (13, 14),
#     (14, 15),
#     (15, 16),
#     (17, 18),
#     (18, 19),
#     (19, 20),
#     (0, 1),
#     (0, 5),
#     (0, 17),
#     (5, 9),
#     (9, 13),
#     (13, 17),
# ]


# @dataclass
# class Hand:
#     label: str  # "Left" or "Right"
#     score: float  # confidence in the label 0 to 1
#     points: list[tuple[int, int]]  # 21 (x, y) pixel positions, in mediapipe's order


# model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
# output_path = Path("models") / "hand_landmarker.task"

# # if not output_path.exists():
# #     # auto creates the 'models' folder if missing
# #     output_path.parent.mkdir(parents=True, exist_ok=True)

# #     with (
# #         urllib.request.urlopen(model_url, timeout=30) as response,
# #         output_path.open("wb") as out_file,
# #     ):
# #         shutil.copyfileobj(response, out_file)

# print("Downloading the landmarker model...")
# model = urllib.request.urlopen(model_url, timeout=30).read()

# vision = mp.tasks.vision

# # setup
# options = vision.HandLandmarkerOptions(
#     base_options=mp.tasks.BaseOptions(
#         model_asset_buffer=model
#     ),  # pass the raw bytes variable instead of a path
#     running_mode=vision.RunningMode.VIDEO,  # frames arrive in order with timestamps
#     num_hands=4,
# )

# landmarker = vision.HandLandmarker.create_from_options(
#     options
# )  # loads the model once before the loop


# def hands_from_result(result, width: int, height: int) -> list[Hand]:
#     """Convert a HandLandmarkerResult into Hand objects with pixel coordinates. Labels are swapped to correct for the mirrored frame"""

#     handedness = result.handedness
#     hand_landmarks = result.hand_landmarks
#     output = []

#     for categories, landmarks in zip(handedness, hand_landmarks):
#         # when we flip the frame to mirror it the model labels hands wrong the left hand
#         # of a person shows up on the right side of the projection, so the model labels it 'Right'
#         # even though that is your left hand. correct it here

#         category = categories[0]
#         if category.category_name == "Left":
#             this_hand = "Right"
#         else:
#             this_hand = "Left"

#         confidence = category.score

#         # To draw, multiply them by the frame's width and height
#         pixel_points = [
#             (int(point.x * width), int(point.y * height)) for point in landmarks
#         ]

#         new_hand = Hand(label=this_hand, score=confidence, points=pixel_points)
#         output.append(new_hand)

#     return output


# # ------------------- 2. open the webacam ------------------
# def main():
#     camera = cv2.VideoCapture(0)
#     camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
#     camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
#     win_name = "Webcam Preview"
#     cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)

#     ok, frame = camera.read()
#     if not ok:  # camera failed to give a frame: don't touch frame.shape
#         raise RuntimeError("Couldn't read from the webcam")
#     h, w = frame.shape[:2]
#     # cv2.resizeWindow(win_name, w, h)

#     # setup variables
#     count = 1
#     prev_time = time.monotonic()
#     fps_smooth = 0
#     fontFace = cv2.FONT_HERSHEY_PLAIN
#     scale = h / 720
#     fontScale = 1.6 * scale
#     fontThickness = 1
#     # the while loop: read frame → detect → draw → show → waitKey
#     while cv2.waitKey(1) != 27:  # Esc
#         has_frame, frame = camera.read()
#         if not has_frame:
#             break

#         if count == 1:
#             print(frame.shape)

#         now = time.monotonic()
#         dt = now - prev_time
#         prev_time = now
#         fps = 1 / dt
#         fps_smooth = 0.9 * fps_smooth + 0.1 * fps
#         # frame prep
#         frame = cv2.flip(frame, 1)  # horizontal filp so the camera mirrors
#         rgb = cv2.cvtColor(
#             frame, cv2.COLOR_BGR2RGB
#         )  # mediapipe wants rgb and cv2 gives bgr
#         mp_img = mp.Image(
#             image_format=mp.ImageFormat.SRGB, data=rgb
#         )  # wrap in mp's image type
#         timestamp_ms = int(now * 1000)  # curr time in ms, always increasing
#         result = landmarker.detect_for_video(
#             mp_img, timestamp_ms
#         )  # call the model on this fram

#         # detect
#         height, width = frame.shape[:2]  # first two vals of (height, width, channel)
#         hands = hands_from_result(result, width=width, height=height)

#         # draw!!
#         for hand in hands:
#             hand_color = (250, 75, 0) if hand.label == "Left" else (30, 0, 210)
#             for point in hand.points:
#                 cv2.circle(frame, point, 5, hand_color, -1, cv2.LINE_AA)

#             # draw skeleton
#             for pair in HAND_CONNECTIONS:
#                 a, b = pair
#                 cv2.line(
#                     frame, hand.points[a], hand.points[b], hand_color, 2, cv2.LINE_AA
#                 )

#             left = min(x for x, _ in hand.points)
#             top = min(y for _, y in hand.points)
#             position = (left, top - 65)
#             text = f"{hand.label.lower()},\n confidence: {hand.score:.2f}"
#             cv2.putText(
#                 frame,
#                 text,
#                 position,
#                 fontFace,
#                 fontScale,
#                 hand_color,
#                 fontThickness,
#                 cv2.LINE_AA,
#             )
#         cv2.putText(
#             frame,
#             f"FPS: {fps_smooth:.0f}",
#             (10, 30),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             1,
#             (0, 255, 0),
#             2,
#         )
#         cv2.imshow(win_name, frame)  # show the frame to the user after all processes

#         if count != 0:
#             print(hands)
#             # count -= 1

#     camera.release()
#     cv2.destroyWindow(win_name)
#     landmarker.close()


# if __name__ == "__main__":
#     main()
