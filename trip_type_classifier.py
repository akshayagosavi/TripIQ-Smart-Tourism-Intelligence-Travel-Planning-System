"""Infer likely hotel-review trip types from explicit text clues."""

from collections import defaultdict
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).parent
PROCESSED = ROOT / "data_processed"
INPUT_FILE = PROCESSED / "fact_reviews.parquet"
OUTPUT_FILE = PROCESSED / "fact_reviews_with_trip_type.parquet"
SUMMARY_FILE = PROCESSED / "agg_trip_type_ratings.parquet"
CHUNK_SIZE = 50_000

CLUES = {
    "Business": ("business trip", "work trip", "conference", "work travel", "business travel"),
    "Family": ("family", "families", "kids", "children", "my son", "my daughter", "with our children"),
    "Couple": ("couple", "my wife", "my husband", "my partner", "honeymoon", "anniversary"),
    "Friends": ("with friends", "my friends", "group of friends", "girls trip", "guys trip", "bachelor party"),
    "Solo": ("solo", "by myself", "traveling alone", "travelling alone", "on my own"),
}


def infer_trip_type(title, text):
    """Return a type only when the review text contains a clear clue."""
    review_text = f"{title or ''} {text or ''}".lower()
    for trip_type, phrases in CLUES.items():
        if any(phrase in review_text for phrase in phrases):
            return trip_type
    return "Unspecified"


def main():
    source = pq.ParquetFile(INPUT_FILE)
    temporary_output = OUTPUT_FILE.with_suffix(".tmp")
    writer = None
    totals = defaultdict(lambda: [0, 0.0, 0])
    rows_written = 0

    try:
        for batch in source.iter_batches(batch_size=CHUNK_SIZE):
            reviews = batch.to_pandas()
            reviews["trip_type"] = [
                infer_trip_type(title, text)
                for title, text in zip(reviews["title"], reviews["text"])
            ]

            table = pa.Table.from_pandas(reviews, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(temporary_output, table.schema, compression="snappy")
            writer.write_table(table)

            grouped = reviews.groupby(["hotel_id", "trip_type"], dropna=False)
            for (hotel_id, trip_type), group in grouped:
                key = (int(hotel_id), trip_type)
                ratings = pd.to_numeric(group["rating_overall"], errors="coerce")
                totals[key][0] += len(group)
                totals[key][1] += ratings.sum()
                totals[key][2] += ratings.notna().sum()

            rows_written += len(reviews)
            print(f"Classified {rows_written:,} of {source.metadata.num_rows:,} reviews")
    finally:
        if writer is not None:
            writer.close()

    temporary_output.replace(OUTPUT_FILE)
    summary = pd.DataFrame([
        {
            "hotel_id": hotel_id,
            "trip_type": trip_type,
            "review_count": count,
            "avg_rating_overall": rating_sum / rated_count if rated_count else None,
        }
        for (hotel_id, trip_type), (count, rating_sum, rated_count) in totals.items()
    ])
    summary.to_parquet(SUMMARY_FILE, index=False)
    print(f"Saved inferred review types to {OUTPUT_FILE}")
    print(f"Saved hotel ratings by inferred type to {SUMMARY_FILE}")
    print("Types are inferred from review text; Unspecified means no clear keyword was found.")


if __name__ == "__main__":
    main()
