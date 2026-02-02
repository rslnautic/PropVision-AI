#!/usr/bin/env python3
"""
Download images from PostgreSQL database for training.

Usage:
    python scripts/download_images.py --table rooms --limit 1000
    python scripts/download_images.py --table apartments --limit 5000
"""

import argparse
import asyncio
import json
from pathlib import Path

import asyncpg
import httpx


async def download_images(
    output_dir: str = "./data/images",
    table: str = "rooms",
    limit: int = 1000,
    database_url: str = "postgresql://postgres:postgres@localhost:5432/madrid_rooms",
) -> None:
    """Download images from the database."""
    output_path = Path(output_dir) / table
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"Connecting to database...")
    conn = await asyncpg.connect(database_url)

    # Query based on table
    if table == "rooms":
        query = """
            SELECT idealista_id, images, vision_condition, quality_grade, zone
            FROM rooms
            WHERE is_active = TRUE
              AND images IS NOT NULL
              AND jsonb_array_length(images) > 0
            ORDER BY photo_count DESC
            LIMIT $1
        """
    else:
        query = """
            SELECT
                idealista_id,
                images,
                vision_condition,
                investment_grade as quality_grade,
                zone,
                vision_walls_condition,
                vision_bathroom_condition,
                vision_kitchen_condition,
                vision_floors_condition
            FROM apartments
            WHERE is_active = TRUE
              AND images IS NOT NULL
              AND jsonb_array_length(images) > 0
            ORDER BY photo_count DESC
            LIMIT $1
        """

    print(f"Fetching {limit} properties from {table}...")
    rows = await conn.fetch(query, limit)
    await conn.close()

    print(f"Found {len(rows)} properties")

    # Metadata for dataset
    metadata = []
    downloaded = 0
    errors = 0

    async with httpx.AsyncClient(timeout=30) as client:
        for row_idx, row in enumerate(rows):
            idealista_id = row["idealista_id"]
            images = (
                json.loads(row["images"])
                if isinstance(row["images"], str)
                else row["images"]
            )

            property_dir = output_path / idealista_id
            property_dir.mkdir(exist_ok=True)

            # Calculate condition score for apartments
            condition_score = None
            if table == "apartments":
                scores = [
                    row.get("vision_walls_condition"),
                    row.get("vision_bathroom_condition"),
                    row.get("vision_kitchen_condition"),
                    row.get("vision_floors_condition"),
                ]
                valid_scores = [s for s in scores if s is not None]
                if valid_scores:
                    # Map 1-5 to 1-6
                    condition_score = sum(valid_scores) / len(valid_scores) * 1.2

            for i, img in enumerate(images):
                url = img.get("url") if isinstance(img, dict) else img
                tag = img.get("tag", "unknown") if isinstance(img, dict) else "unknown"

                if not url:
                    continue

                filename = f"{i:02d}_{tag}.jpg"
                filepath = property_dir / filename

                if filepath.exists():
                    # Already downloaded, just add to metadata
                    metadata.append({
                        "idealista_id": idealista_id,
                        "image_path": str(filepath.relative_to(output_path.parent)),
                        "room_type": tag,
                        "vision_condition": row["vision_condition"],
                        "quality_grade": row["quality_grade"],
                        "condition_score": condition_score,
                        "zone": row["zone"],
                    })
                    continue

                try:
                    response = await client.get(url)
                    if response.status_code == 200:
                        filepath.write_bytes(response.content)
                        downloaded += 1

                        metadata.append({
                            "idealista_id": idealista_id,
                            "image_path": str(filepath.relative_to(output_path.parent)),
                            "room_type": tag,
                            "vision_condition": row["vision_condition"],
                            "quality_grade": row["quality_grade"],
                            "condition_score": condition_score,
                            "zone": row["zone"],
                        })

                except Exception as e:
                    errors += 1
                    if errors <= 5:
                        print(f"Error downloading {url}: {e}")

            if (row_idx + 1) % 100 == 0:
                print(f"Progress: {row_idx + 1}/{len(rows)} properties, {downloaded} images downloaded")

    # Save metadata
    metadata_path = output_path.parent / f"{table}_metadata.json"
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n{'='*50}")
    print(f"Total properties: {len(rows)}")
    print(f"Total images: {len(metadata)}")
    print(f"Downloaded: {downloaded}")
    print(f"Errors: {errors}")
    print(f"Metadata saved to: {metadata_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download images from database")
    parser.add_argument(
        "--table",
        choices=["rooms", "apartments"],
        default="rooms",
        help="Table to download from",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1000,
        help="Maximum number of properties to download",
    )
    parser.add_argument(
        "--output",
        default="./data/images",
        help="Output directory for images",
    )
    parser.add_argument(
        "--database-url",
        default="postgresql://postgres:postgres@localhost:5432/madrid_rooms",
        help="Database connection URL",
    )

    args = parser.parse_args()

    asyncio.run(
        download_images(
            output_dir=args.output,
            table=args.table,
            limit=args.limit,
            database_url=args.database_url,
        )
    )


if __name__ == "__main__":
    main()
