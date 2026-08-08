# LEVEL 3 - TASK 3: Automated File Organizer
# ==============================================================================

import csv
from datetime import datetime
import os
import shutil

EXTENSION_MAP = {
    ".pdf": "Documents/PDFs",
    ".docx": "Documents/Word",
    ".doc": "Documents/Word",
    ".xlsx": "Documents/Spreadsheets",
    ".csv": "Documents/Spreadsheets",
    ".pptx": "Documents/Presentations",
    ".txt": "Documents/TextFiles",
    ".jpg": "Media/Images",
    ".jpeg": "Media/Images",
    ".png": "Media/Images",
    ".gif": "Media/Images",
    ".mp4": "Media/Videos",
    ".mp3": "Media/Audio",
    ".zip": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".py": "Code",
    ".js": "Code",
    ".html": "Code",
}

LARGE_FILE_THRESHOLD_MB = 100


def get_file_size_mb(filepath: str) -> float:
    return round(os.path.getsize(filepath) / (1024 * 1024), 2)


def organize_directory(target_folder: str):
    if not os.path.exists(target_folder):
        print(f"Error: Target path '{target_folder}' does not exist.")
        return

    reports_dir = os.path.join(target_folder, "Automation_Reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_report = os.path.join(reports_dir, f"org_log_{timestamp}.csv")
    txt_summary = os.path.join(reports_dir, f"org_summary_{timestamp}.txt")

    moved_records = []
    skipped_count = 0
    large_files = []

    print(f"Scanning target directory: {target_folder}\n" + "-" * 50)

    for item in os.listdir(target_folder):
        item_path = os.path.join(target_folder, item)

        if os.path.isdir(item_path):
            skipped_count += 1
            continue

        file_ext = os.path.splitext(item)[1].lower()
        size_mb = get_file_size_mb(item_path)

        if size_mb > LARGE_FILE_THRESHOLD_MB:
            large_files.append((item, size_mb))

        dest_subfolder = EXTENSION_MAP.get(file_ext, "Misc_Unsorted")
        dest_dir = os.path.join(target_folder, dest_subfolder)
        os.makedirs(dest_dir, exist_ok=True)

        dest_path = os.path.join(dest_dir, item)

        if os.path.exists(dest_path):
            base, ext = os.path.splitext(item)
            dest_path = os.path.join(
                dest_dir, f"{base}_{int(datetime.now().timestamp())}{ext}"
            )

        shutil.move(item_path, dest_path)
        print(f"Moved: {item} ➔ {dest_subfolder}/")

        moved_records.append(
            {
                "Filename": item,
                "Extension": file_ext,
                "Size_MB": size_mb,
                "Destination": dest_subfolder,
                "Moved_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    if moved_records:
        with open(
            csv_report, mode="w", newline="", encoding="utf-8"
        ) as csvfile:
            writer = csv.DictWriter(
                csvfile, fieldnames=moved_records[0].keys()
            )
            writer.writeheader()
            writer.writerows(moved_records)

    summary_text = (
        f"=== FILE ORGANIZATION SUMMARY ===\n"
        f"Run Timestamp       : {timestamp}\n"
        f"Files Organized     : {len(moved_records)}\n"
        f"Directories Skipped : {skipped_count}\n"
        f"Large Files (>100MB): {len(large_files)}\n"
        f"Detailed CSV Log    : {os.path.basename(csv_report)}\n"
    )

    if large_files:
        summary_text += "\nLarge Files Flagged:\n"
        for fname, fsize in large_files:
            summary_text += f" - {fname} ({fsize} MB)\n"

    with open(txt_summary, "w", encoding="utf-8") as txtfile:
        txtfile.write(summary_text)

    print("-" * 50)
    print(summary_text)
