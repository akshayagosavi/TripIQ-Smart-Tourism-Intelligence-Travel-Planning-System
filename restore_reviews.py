"""Convert CMU's zipped JSON-lines reviews into data_raw/reviews.csv."""

import csv
import json
import zipfile
from pathlib import Path


RAW = Path(__file__).parent / "data_raw"
ARCHIVE = RAW / "review.txt.zip"
OUTPUT = RAW / "reviews.csv"
TEMP_OUTPUT = RAW / "reviews.csv.tmp"


def csv_value(value):
    """Keep nested fields as Python-style text for the existing cleaner."""
    if isinstance(value, (dict, list)):
        return repr(value)
    return value


def main():
    rows_written = 0
    with zipfile.ZipFile(ARCHIVE) as archive:
        review_file = next(name for name in archive.namelist() if name.endswith("review.txt"))
        with archive.open(review_file) as source, TEMP_OUTPUT.open("w", encoding="utf-8", newline="") as output:
            writer = None
            for line in source:
                review = json.loads(line)
                if writer is None:
                    writer = csv.DictWriter(output, fieldnames=review.keys())
                    writer.writeheader()
                writer.writerow({key: csv_value(value) for key, value in review.items()})
                rows_written += 1
                if rows_written % 100_000 == 0:
                    print(f"Converted {rows_written:,} reviews")

    TEMP_OUTPUT.replace(OUTPUT)
    print(f"Saved {rows_written:,} reviews to {OUTPUT}")


if __name__ == "__main__":
    main()
