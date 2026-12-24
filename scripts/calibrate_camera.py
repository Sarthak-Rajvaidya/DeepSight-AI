"""One-shot focal length calibration.

Photograph an object of known height at a known distance, fully inside the frame,
then measure its height in pixels (the bounding box from image upload works).

    python scripts/calibrate_camera.py --height-m 1.70 --distance-m 3.0 --pixels 620 --image-width 1280
"""
import argparse

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for name in ("--height-m", "--distance-m", "--pixels"):
    parser.add_argument(name, type=float, required=True)
parser.add_argument("--image-width", type=int, required=True)
args = parser.parse_args()
if min(args.height_m, args.distance_m, args.pixels, args.image_width) <= 0:
    parser.error("all values must be positive")
print("Add to backend/.env:")
print(f"CAMERA_FOCAL_LENGTH_PX={args.pixels * args.distance_m / args.height_m:.1f}")
print(f"CAMERA_CALIBRATION_WIDTH={args.image_width}")
