"""Property-level result aggregation."""

from collections import defaultdict
from typing import Any

from src.api.schemas.responses import (
    AnalyzeImageResponse,
    ConditionResult,
    PropertySummary,
    QualityResult,
    RoomBreakdown,
)


def aggregate_property_results(
    results: list[AnalyzeImageResponse],
) -> tuple[PropertySummary, dict[str, RoomBreakdown]]:
    """
    Aggregate individual image results into property-level scores.

    Groups results by room type and calculates:
    - Overall condition score (weighted average)
    - Overall quality score (weighted average)
    - Key features across all images
    - Key issues across all images

    Args:
        results: List of individual image analysis results

    Returns:
        Tuple of (PropertySummary, room_breakdown dict)
    """
    # Separate acceptable images from discarded
    acceptable_results = [
        r for r in results if r.metadata.image_quality_score < 3.0
    ]
    discarded_count = len(results) - len(acceptable_results)

    if not acceptable_results:
        # All images were discarded, return empty summary
        return _empty_summary(len(results), discarded_count), {}

    # Group by room type
    by_room: dict[str, list[AnalyzeImageResponse]] = defaultdict(list)
    for result in acceptable_results:
        if result.results.room_type:
            room = result.results.room_type.primary
            by_room[room].append(result)
        else:
            by_room["unknown"].append(result)

    # Calculate room breakdown
    room_breakdown: dict[str, RoomBreakdown] = {}
    all_features: set[str] = set()
    all_issues: set[str] = set()

    for room_type, room_results in by_room.items():
        condition_scores = []
        quality_scores = []
        features = []
        issues = []

        for r in room_results:
            if r.results.condition:
                condition_scores.append(r.results.condition.score)
            if r.results.quality:
                quality_scores.append(r.results.quality.score)
            if r.results.features:
                features.extend(f.code for f in r.results.features.detected)
            if r.results.issues:
                issues.extend(i.code for i in r.results.issues.detected)

        avg_condition = sum(condition_scores) / len(condition_scores) if condition_scores else 3.5
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 3.5

        unique_features = list(set(features))
        unique_issues = list(set(issues))

        all_features.update(unique_features)
        all_issues.update(unique_issues)

        room_breakdown[room_type] = RoomBreakdown(
            condition=round(avg_condition, 2),
            quality=round(avg_quality, 2),
            image_count=len(room_results),
            features=unique_features,
            issues=unique_issues,
        )

    # Calculate overall scores (weighted by image count per room)
    total_images = sum(rb.image_count for rb in room_breakdown.values())
    overall_condition = sum(
        rb.condition * rb.image_count for rb in room_breakdown.values()
    ) / total_images
    overall_quality = sum(
        rb.quality * rb.image_count for rb in room_breakdown.values()
    ) / total_images

    # Create summary
    summary = PropertySummary(
        overall_condition=ConditionResult(
            score=round(overall_condition, 2),
            label=_score_to_condition_label(overall_condition),
            name=_score_to_condition_name(overall_condition),
            confidence=0.85,  # Aggregate confidence is typically high
        ),
        overall_quality=QualityResult(
            score=round(overall_quality, 2),
            label=_score_to_quality_label(overall_quality),
            name=_score_to_quality_name(overall_quality),
            confidence=0.85,
        ),
        key_features=list(all_features)[:10],  # Top 10 features
        key_issues=list(all_issues)[:5],  # Top 5 issues
        images_analyzed=len(acceptable_results),
        images_discarded=discarded_count,
    )

    return summary, room_breakdown


def _empty_summary(total: int, discarded: int) -> PropertySummary:
    """Create an empty summary when no acceptable images."""
    return PropertySummary(
        overall_condition=ConditionResult(
            score=3.5, label="C4", name="Regular", confidence=0.0
        ),
        overall_quality=QualityResult(
            score=3.5, label="Q4", name="Media", confidence=0.0
        ),
        key_features=[],
        key_issues=[],
        images_analyzed=0,
        images_discarded=discarded,
    )


def _score_to_condition_label(score: float) -> str:
    """Convert score to C1-C6 label."""
    rounded = max(1, min(6, round(score)))
    return f"C{rounded}"


def _score_to_condition_name(score: float) -> str:
    """Convert score to condition name."""
    names = {1: "Nuevo/Impecable", 2: "Excelente", 3: "Bueno", 4: "Regular", 5: "Necesita reforma", 6: "Ruinoso"}
    rounded = max(1, min(6, round(score)))
    return names[rounded]


def _score_to_quality_label(score: float) -> str:
    """Convert score to Q1-Q6 label."""
    rounded = max(1, min(6, round(score)))
    return f"Q{rounded}"


def _score_to_quality_name(score: float) -> str:
    """Convert score to quality name."""
    names = {1: "Lujo", 2: "Alta", 3: "Media-Alta", 4: "Media", 5: "Media-Baja", 6: "Baja"}
    rounded = max(1, min(6, round(score)))
    return names[rounded]
