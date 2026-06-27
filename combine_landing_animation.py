import os


# ---- CONFIG ----
SOURCE_FOLDER = "CG"   # <-- folder containing the source images/webm
OUTPUT_NAME = "LANDING_SUCCEED_ROUTE2_FULL.webm"        # <-- final file, written into SOURCE_FOLDER
TEMP_FOLDER = "/tmp/combine_temp"  # <-- lives outside SOURCE_FOLDER

# List the files to combine, in the exact order you want them concatenated.
# Mix images and videos freely - the script detects type by extension.
FILE_ORDER = [
    "landing_TRAJECTORY.webm",
    "landing_SUCCEED_000.png",
    "landing_SUCCEED_003.png",
    "landing_SUCCEED_002.png",
    "landing_SUCCEED.webm",
]


# ----------------

IMAGE_EXTS = {".png"}
VIDEO_EXTS = {".webm"}


def process_video(input_path, output_path):
    duration = float(os.popen(
        f"ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 \"{input_path}\""
    ).read().strip())
    os.system(
        f"ffmpeg -y -i \"{input_path}\" -vf tpad=stop_mode=clone:stop_duration=4,"
        f"fade=t=out:st={duration+3}:d=1 \"{output_path}\""
    )


def process_image(input_path, output_path):
    os.system(
        f"ffmpeg -y -loop 1 -t 3 -i \"{input_path}\" -vf fps=24,scale=1280:720,setsar=1,"
        f"fade=t=out:st=2:d=1 \"{output_path}\""
    )


source_folder = os.path.abspath(SOURCE_FOLDER)
os.system(f'mkdir -p "{TEMP_FOLDER}"')

clips_in_order = []

for filename in FILE_ORDER:
    input_path = os.path.join(source_folder, filename)
    base, ext = os.path.splitext(filename)
    ext = ext.lower()
    clip_out = os.path.join(TEMP_FOLDER, f"{base}.webm")

    if ext in IMAGE_EXTS:
        process_image(input_path, clip_out)
    elif ext in VIDEO_EXTS:
        process_video(input_path, clip_out)

    clips_in_order.append(clip_out)

inputs = " ".join(f'-i "{c}"' for c in clips_in_order)
n = len(clips_in_order)
final_output = os.path.join(source_folder, OUTPUT_NAME)

os.system(f'ffmpeg -y {inputs} -filter_complex concat=n={n}:v=1:a=0,setsar=1 "{final_output}"')

# clean up the temp folder
os.system(f'rm -rf "{TEMP_FOLDER}"')

print(f"done -> {final_output}")