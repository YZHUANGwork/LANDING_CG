import os

SOURCE_FOLDER = "CG"
OUTPUT_NAME = "LANDING_ANIMATION_ROUTE3_FULL.webm"

FILE_ORDER = [
    "landing_TRAJECTORY.webm",
    "landing_route3_1.webm",
    "landing_route3_2.webm",
    "landing_route3_3.webm"
]

source_folder = os.path.abspath(SOURCE_FOLDER)
final_output = os.path.join(source_folder, OUTPUT_NAME)

concat_list = "/tmp/concat_list.txt"
with open(concat_list, "w") as f:
    for filename in FILE_ORDER:
        f.write(f"file '{os.path.join(source_folder, filename)}'\n")

os.system(f'ffmpeg -y -f concat -safe 0 -i "{concat_list}" -c copy "{final_output}"')
print(f"done -> {final_output}")
