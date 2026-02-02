# Model Architecture

Technical architecture for Real Estate Vision AI, based on industry patterns from FoxyAI, Restb.ai, and Zillow.

## Model Catalog

| Model | Type | Output | Purpose |
|-------|------|--------|---------|
| **Room Classifier** | Classification | 15+ room types | Route images to correct analysis |
| **Image Quality Filter** | Regression 1-6 | Photo quality score | Discard blurry/bad photos |
| **Condition Score** | Regression 1-6 | Physical condition (C1-C6) | Damage, wear, maintenance |
| **Quality Score** | Regression 1-6 | Finish quality (Q1-Q6) | Luxury → Basic |
| **Finish Detection** | Object Detection | Material labels + bboxes | Identify specific materials |
| **Damage Detector** | Segmentation | Damage masks + labels | Locate specific defects |

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         INFERENCE PIPELINE                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   INPUT: Property photos (15-20 images)                                  │
│                                                                          │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 1: FILTERING                                                │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │                                                                    │  │
│   │   Photo ──► [Image Quality Model] ──► Score                       │  │
│   │                                          │                         │  │
│   │                              ┌───────────┴───────────┐            │  │
│   │                              ▼                       ▼            │  │
│   │                         Score < 3.0            Score >= 3.0       │  │
│   │                              │                       │            │  │
│   │                              ▼                       ▼            │  │
│   │                         ❌ DISCARD              ✓ CONTINUE        │  │
│   │                         (blurry, bad angle,                       │  │
│   │                          too close, etc.)                         │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 2: CLASSIFICATION                                           │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │                                                                    │  │
│   │   Photo ──► [Room Classifier] ──► Room Type                       │  │
│   │                                                                    │  │
│   │   Output: kitchen | bathroom | bedroom | living_room |            │  │
│   │           exterior | terrace | hallway | ...                      │  │
│   │                                                                    │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 3: SCORING (per image)                                      │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │                                                                    │  │
│   │   Photo ──► [Condition Regressor] ──► 1.0 - 6.0                   │  │
│   │         ──► [Quality Regressor]   ──► 1.0 - 6.0                   │  │
│   │                                                                    │  │
│   │   Condition: Physical state (damage, wear, maintenance)           │  │
│   │   Quality: Finish level (materials, design, luxury)               │  │
│   │                                                                    │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 4: AGGREGATION (per property)                               │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │                                                                    │  │
│   │   Group by room type:                                             │  │
│   │   ├── Bathrooms:  [1.9, 1.8, 2.0] ──► avg ──► 1.9                │  │
│   │   ├── Kitchen:    [2.0, 2.1]      ──► avg ──► 2.0                │  │
│   │   ├── Interior:   [2.0, 2.2, 1.9] ──► avg ──► 2.0                │  │
│   │   └── Exterior:   [2.1]           ──► avg ──► 2.1                │  │
│   │                                                                    │  │
│   │   Overall: weighted_avg(room_scores) ──► 2.0                      │  │
│   │                                                                    │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│   OUTPUT:                                                                │
│   {                                                                      │
│       "overall_condition": 2.0,                                         │
│       "overall_quality": 2.3,                                           │
│       "condition_label": "Like New",                                    │
│       "by_room": {                                                      │
│           "bathroom": {"condition": 1.9, "quality": 2.1},              │
│           "kitchen": {"condition": 2.0, "quality": 2.4},               │
│           "interior": {"condition": 2.0, "quality": 2.2},              │
│           "exterior": {"condition": 2.1, "quality": 2.5}               │
│       },                                                                 │
│       "images_analyzed": 12,                                            │
│       "images_discarded": 3                                             │
│   }                                                                      │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Scoring Scales

### Condition Score (C1-C6) - Fannie Mae UAD Standard

| Score | Label | Description |
|-------|-------|-------------|
| 1.0 | Brand New | New construction, no wear |
| 2.0 | Like New | Excellent condition, minimal wear |
| 3.0 | Good | Well maintained, normal wear |
| 4.0 | Average | Adequate maintenance, minor defects |
| 5.0 | Fair | Needs repairs, visible wear |
| 6.0 | Poor | Significant damage, needs renovation |

### Quality Score (Q1-Q6) - Finish Quality

| Score | Label | Description |
|-------|-------|-------------|
| 1.0 | Luxury | Premium finishes, architectural design |
| 2.0 | High | High-end materials, good design |
| 3.0 | Good | Quality finishes, functional |
| 4.0 | Average | Market standard |
| 5.0 | Basic | Basic finishes, functional |
| 6.0 | Minimal | Minimum finishes, very basic |

### Image Quality (Filter)

| Score | Action | Reason |
|-------|--------|--------|
| 1.0 - 2.9 | ✓ Use | Sharp, well-lit, good angle |
| 3.0 - 4.0 | ⚠ Review | Acceptable but not ideal |
| 4.1 - 6.0 | ❌ Discard | Blurry, too close, bad lighting |

---

## Model Architectures

### Shared Backbone

All models use **EfficientNet-B0** pretrained on ImageNet as the feature extractor:

- **Parameters**: 5.3M (vs 19M for B4)
- **Input size**: 224x224 RGB
- **Output features**: 1280-dimensional vector

```python
import timm

backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
# Output: (batch, 1280)
```

### Room Classifier

```python
class RoomClassifier(nn.Module):
    """
    Multiclass classification for room types.
    """
    def __init__(self, num_classes=15):
        super().__init__()
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
        self.classifier = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(1280, num_classes)
        )

    def forward(self, x):
        features = self.backbone(x)
        logits = self.classifier(features)
        return logits  # Apply softmax in loss function

# Loss: CrossEntropyLoss
# Labels: 0-14 (kitchen, bathroom, bedroom, ...)
```

### Image Quality Filter

```python
class ImageQualityScorer(nn.Module):
    """
    Regression model to score photo quality 1-6.
    Filters out blurry, poorly lit, or badly framed photos.
    """
    def __init__(self):
        super().__init__()
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
        self.regressor = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(1280, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid()  # Output 0-1
        )

    def forward(self, x):
        features = self.backbone(x)
        score = self.regressor(features)
        return score * 5 + 1  # Scale to 1-6

# Loss: MSELoss or L1Loss (MAE)
# Labels: 1.0 - 6.0 continuous
```

### Condition Scorer

```python
class ConditionScorer(nn.Module):
    """
    Regression model for physical condition (C1-C6).
    Evaluates: damage, wear, maintenance level.
    """
    def __init__(self):
        super().__init__()
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
        self.regressor = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(1280, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        features = self.backbone(x)
        score = self.regressor(features)
        return score * 5 + 1  # Scale to 1-6

# Loss: MSELoss or L1Loss
# Labels: 1.0 - 6.0 continuous (from existing vision_*_condition columns)
```

### Quality Scorer

```python
class QualityScorer(nn.Module):
    """
    Regression model for finish quality (Q1-Q6).
    Evaluates: materials, design, luxury level.
    """
    def __init__(self):
        super().__init__()
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)
        self.regressor = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(1280, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        features = self.backbone(x)
        score = self.regressor(features)
        return score * 5 + 1

# Loss: MSELoss or L1Loss
# Labels: 1.0 - 6.0 continuous
```

---

## Multi-Task Alternative

Instead of separate models, a single backbone with multiple heads:

```python
class PropertyAnalyzer(nn.Module):
    """
    Multi-task model: shared backbone, task-specific heads.
    More efficient inference (single forward pass).
    """
    def __init__(self, num_room_classes=15):
        super().__init__()
        self.backbone = timm.create_model('efficientnet_b0', pretrained=True, num_classes=0)

        # Task-specific heads
        self.room_head = nn.Linear(1280, num_room_classes)
        self.image_quality_head = nn.Sequential(
            nn.Linear(1280, 256), nn.ReLU(), nn.Linear(256, 1), nn.Sigmoid()
        )
        self.condition_head = nn.Sequential(
            nn.Linear(1280, 256), nn.ReLU(), nn.Linear(256, 1), nn.Sigmoid()
        )
        self.quality_head = nn.Sequential(
            nn.Linear(1280, 256), nn.ReLU(), nn.Linear(256, 1), nn.Sigmoid()
        )

    def forward(self, x):
        features = self.backbone(x)
        return {
            'room_logits': self.room_head(features),
            'image_quality': self.image_quality_head(features) * 5 + 1,
            'condition': self.condition_head(features) * 5 + 1,
            'quality': self.quality_head(features) * 5 + 1
        }
```

**Trade-offs**:
- Multi-task: Faster inference, shared features, regularization
- Separate models: Easier to train/debug, can use different backbones

---

## Training Data Mapping

### From existing database labels:

```python
# Room Classifier
# Source: images[].tag field
TAG_TO_ROOM = {
    'livingRoom': 'living_room',
    'bedroom': 'bedroom',
    'kitchen': 'kitchen',
    'bathroom': 'bathroom',
    'terrace': 'terrace',
    'exterior': 'exterior',
    'unknown': None  # Needs labeling
}

# Condition Score
# Source: apartments.vision_*_condition (1-5 scale)
def map_condition_to_score(row):
    """Map existing 1-5 scores to 1-6 Fannie Mae scale."""
    scores = [
        row.get('vision_walls_condition'),
        row.get('vision_bathroom_condition'),
        row.get('vision_kitchen_condition'),
        row.get('vision_floors_condition')
    ]
    valid_scores = [s for s in scores if s is not None]
    if not valid_scores:
        return None

    avg = sum(valid_scores) / len(valid_scores)
    # Map 1-5 to 1-6: score_6 = score_5 * 1.2
    return min(avg * 1.2, 6.0)

# Quality Score
# Source: rooms.quality_grade / apartments.investment_grade (A-D)
GRADE_TO_QUALITY = {
    'A': 1.5,  # High quality
    'B': 2.5,  # Good quality
    'C': 4.0,  # Average
    'D': 5.5   # Basic
}
```

---

## Development Roadmap

### Phase 1: MVP
1. **Room Classifier** - Labels available from image tags
2. **Image Quality Filter** - Weak labeling with Claude/Ollama

### Phase 2: Core Scoring
3. **Condition Score** - Labels from vision_*_condition columns
4. **Quality Score** - Labels from quality_grade columns

### Phase 3: Advanced
5. **Finish Detection** - Requires bounding box annotations
6. **Damage Detector** - Requires segmentation masks

---

## References

- [FoxyAI Model Library](https://foxyai.com/foxy-ai-model-library/)
- [Fannie Mae UAD Condition Ratings](https://singlefamily.fanniemae.com/media/9391/display)
- [EfficientNet Paper](https://arxiv.org/abs/1905.11946)
- [Zillow Engineering Blog](https://www.zillow.com/tech/)
