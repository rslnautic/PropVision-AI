# Real Estate Vision AI

Sistema de análisis de imágenes inmobiliarias con IA para evaluar condición, calidad y características de propiedades.

## Objetivo

Crear una alternativa open-source a servicios como FoxyAI y Restb.ai, enfocada inicialmente en el mercado español/europeo.

## Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                     REAL ESTATE VISION AI                       │
├─────────────────────────────────────────────────────────────────┤
│  API Layer (FastAPI)                                            │
│  ├─ POST /analyze          → Análisis completo de imagen        │
│  ├─ POST /condition        → Solo score de condición            │
│  ├─ POST /quality          → Solo score de calidad              │
│  ├─ POST /detect-room      → Clasificación de habitación        │
│  ├─ POST /detect-damage    → Detección de daños                 │
│  └─ POST /batch            → Procesamiento por lotes            │
├─────────────────────────────────────────────────────────────────┤
│  Model Layer                                                    │
│  ├─ ConditionScorer        → C1-C6 (Fannie Mae standard)        │
│  ├─ QualityScorer          → Q1-Q6 (Luxury → Basic)             │
│  ├─ RoomClassifier         → 15+ tipos de habitación            │
│  ├─ DamageDetector         → Humedad, grietas, moho, etc.       │
│  └─ FeatureExtractor       → Amenities, acabados, estilo        │
├─────────────────────────────────────────────────────────────────┤
│  Inference Engine                                               │
│  ├─ Local (ONNX Runtime)   → CPU/GPU inference                  │
│  ├─ Cloud (opcional)       → AWS Lambda / GCP Cloud Run         │
│  └─ Edge (opcional)        → TensorRT para Jetson               │
├─────────────────────────────────────────────────────────────────┤
│  Training Pipeline                                              │
│  ├─ Dataset Builder        → Scraping + labeling pipeline       │
│  ├─ Weak Labeler           → LLM-assisted labeling (Claude)     │
│  ├─ Fine-tuner             → Transfer learning scripts          │
│  └─ Evaluator              → Métricas y benchmarks              │
└─────────────────────────────────────────────────────────────────┘
```

## Modelos a Desarrollar

### 1. Condition Score (C1-C6)
Evalúa el estado físico de la propiedad según estándares Fannie Mae:

| Score | Condición | Descripción |
|-------|-----------|-------------|
| C1 | Brand New | Construcción nueva, sin uso |
| C2 | Like New | Excelente estado, mínimo desgaste |
| C3 | Good | Buen mantenimiento, desgaste normal |
| C4 | Average | Mantenimiento adecuado, algunos defectos menores |
| C5 | Fair | Necesita reparaciones, desgaste visible |
| C6 | Poor | Daños significativos, necesita renovación |

**Detección específica:**
- Humedad / manchas de agua
- Grietas en paredes
- Pintura descascarada
- Suelos dañados
- Techos con problemas
- Instalaciones antiguas

### 2. Quality Score (Q1-Q6)
Evalúa la calidad de acabados y materiales:

| Score | Calidad | Descripción |
|-------|---------|-------------|
| Q1 | Luxury | Acabados premium, diseño arquitectónico |
| Q2 | High | Materiales de alta gama, buen diseño |
| Q3 | Good | Acabados de calidad, funcional |
| Q4 | Average | Estándar del mercado |
| Q5 | Basic | Acabados básicos, funcional |
| Q6 | Minimal | Mínimos acabados, muy básico |

**Features detectadas:**
- Tipo de suelo (parquet, mármol, tarima, baldosa)
- Encimeras (granito, silestone, formica)
- Electrodomésticos (gama)
- Carpintería (madera maciza, melamina)
- Iluminación (diseño, natural)
- Techos (altura, molduras)

### 3. Room Classifier
Clasifica el tipo de habitación:

```
- Salón / Living room
- Dormitorio principal / Master bedroom
- Dormitorio secundario / Bedroom
- Cocina / Kitchen
- Baño / Bathroom
- Aseo / Half bath
- Terraza / Terrace
- Balcón / Balcony
- Pasillo / Hallway
- Entrada / Entrance
- Trastero / Storage
- Garaje / Garage
- Jardín / Garden
- Piscina / Pool
- Exterior fachada / Exterior
```

### 4. Damage Detector
Detecta y localiza daños específicos:

```
- humidity_stains      → Manchas de humedad
- mold                 → Moho
- cracks               → Grietas
- peeling_paint        → Pintura descascarada
- broken_tiles         → Baldosas rotas
- damaged_flooring     → Suelo dañado
- outdated_fixtures    → Instalaciones anticuadas
- poor_lighting        → Iluminación deficiente
- clutter              → Desorden excesivo
- dirty                → Suciedad visible
```

### 5. Feature Extractor
Extrae características y amenities:

```python
{
    "kitchen": {
        "style": "modern|traditional|industrial",
        "appliances": ["oven", "dishwasher", "microwave"],
        "countertop": "granite|marble|laminate|wood",
        "condition": "new|good|fair|poor"
    },
    "bathroom": {
        "type": "full|half|ensuite",
        "fixtures": "modern|traditional|dated",
        "has_bathtub": true,
        "has_shower": true,
        "condition": "new|good|fair|poor"
    },
    "flooring": {
        "type": "hardwood|tile|carpet|laminate|marble",
        "condition": "new|good|fair|poor"
    },
    "lighting": {
        "natural_light": "abundant|moderate|limited",
        "fixtures": "modern|traditional|basic"
    },
    "special_features": [
        "high_ceilings",
        "exposed_brick",
        "fireplace",
        "built_in_storage",
        "crown_molding"
    ]
}
```

## Stack Técnico

### Backend
- **Framework**: FastAPI (async, high performance)
- **Inference**: ONNX Runtime / TorchServe
- **Queue**: Redis + Celery (batch processing)
- **Storage**: S3/MinIO (imágenes), PostgreSQL (metadata)

### ML/Training
- **Framework**: PyTorch + HuggingFace Transformers
- **Backbones**: EfficientNet-B4, ConvNeXt, ViT
- **Training**: PyTorch Lightning
- **Experiment tracking**: Weights & Biases
- **Dataset management**: DVC

### Deployment
- **Container**: Docker
- **Orchestration**: Kubernetes / Docker Compose
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana

## Estructura del Proyecto

```
real-estate-vision-ai/
├── README.md
├── pyproject.toml
├── docker-compose.yml
├── Dockerfile
│
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── routes/
│   │   │   ├── analyze.py
│   │   │   ├── condition.py
│   │   │   ├── quality.py
│   │   │   └── batch.py
│   │   └── schemas/
│   │       ├── requests.py
│   │       └── responses.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── condition_scorer.py
│   │   ├── quality_scorer.py
│   │   ├── room_classifier.py
│   │   ├── damage_detector.py
│   │   └── feature_extractor.py
│   │
│   ├── inference/
│   │   ├── __init__.py
│   │   ├── engine.py            # Unified inference
│   │   ├── onnx_runtime.py
│   │   └── preprocessing.py
│   │
│   └── utils/
│       ├── image_utils.py
│       └── config.py
│
├── training/
│   ├── datasets/
│   │   ├── __init__.py
│   │   ├── real_estate_dataset.py
│   │   └── augmentations.py
│   │
│   ├── scripts/
│   │   ├── train_condition.py
│   │   ├── train_quality.py
│   │   ├── train_room.py
│   │   └── export_onnx.py
│   │
│   └── configs/
│       ├── condition.yaml
│       ├── quality.yaml
│       └── room.yaml
│
├── labeling/
│   ├── weak_labeler.py          # LLM-assisted labeling
│   ├── scraper.py               # Image collection
│   └── label_studio_config.xml
│
├── tests/
│   ├── test_api.py
│   ├── test_models.py
│   └── fixtures/
│
└── docs/
    ├── API.md
    ├── TRAINING.md
    └── DEPLOYMENT.md
```

## Quick Start

### Instalación

```bash
# Clonar repositorio
git clone https://github.com/tuusuario/real-estate-vision-ai.git
cd real-estate-vision-ai

# Crear entorno virtual
python -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -e ".[dev]"

# Descargar modelos pre-entrenados
python scripts/download_models.py
```

### Uso básico

```python
from real_estate_vision import PropertyAnalyzer

analyzer = PropertyAnalyzer()

# Analizar una imagen
result = analyzer.analyze("path/to/image.jpg")

print(result)
# {
#     "condition_score": 3,  # C3 - Good
#     "condition_label": "Good",
#     "quality_score": 4,    # Q4 - Average
#     "quality_label": "Average",
#     "room_type": "living_room",
#     "room_confidence": 0.94,
#     "damages": [
#         {"type": "humidity_stains", "confidence": 0.87, "bbox": [100, 200, 150, 250]}
#     ],
#     "features": {
#         "flooring": "hardwood",
#         "natural_light": "abundant",
#         "special_features": ["high_ceilings"]
#     }
# }
```

### API

```bash
# Iniciar servidor
uvicorn src.api.main:app --reload

# Analizar imagen
curl -X POST "http://localhost:8000/analyze" \
  -F "image=@property.jpg"

# Batch processing
curl -X POST "http://localhost:8000/batch" \
  -H "Content-Type: application/json" \
  -d '{"image_urls": ["url1", "url2", "url3"]}'
```

## Dataset y Entrenamiento

### Fuentes de datos disponibles

**Dataset existente: madrid_rooms** (ver [docs/DATASOURCES.md](docs/DATASOURCES.md))

Tenemos acceso a una base de datos PostgreSQL con:
- **~7,000 habitaciones** con ~70,000 imágenes
- **~9,800 pisos** con ~147,000 imágenes
- Labels existentes: `vision_condition` (good/bad), `quality_grade` (A/B/C/D)
- Scoring detallado de apartments: walls, bathroom, kitchen, floors (1-5)

```bash
# Conexión a la BD
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/madrid_rooms
```

### Fuentes adicionales

1. **Scraping de portales inmobiliarios** (con permiso/términos)
   - Idealista, Fotocasa, etc.
   - Imágenes con metadatos (precio, ubicación, características)

2. **Weak labeling con LLMs**
   - Usar Claude/GPT-4V para etiquetar automáticamente
   - Revisión manual de subset para validación

3. **Label Studio**
   - Interfaz para corrección manual
   - Quality assurance del dataset

### Pipeline de entrenamiento

```bash
# 1. Recolectar imágenes
python labeling/scraper.py --source idealista --limit 10000

# 2. Weak labeling con LLM
python labeling/weak_labeler.py --model claude --batch-size 100

# 3. Entrenar modelo de condición
python training/scripts/train_condition.py --config training/configs/condition.yaml

# 4. Evaluar
python training/scripts/evaluate.py --model condition --checkpoint best.ckpt

# 5. Exportar a ONNX
python training/scripts/export_onnx.py --model condition
```

## Métricas objetivo

| Modelo | Accuracy | F1-Score | Latencia |
|--------|----------|----------|----------|
| Condition (C1-C6) | >85% | >0.82 | <100ms |
| Quality (Q1-Q6) | >80% | >0.78 | <100ms |
| Room Classifier | >95% | >0.94 | <50ms |
| Damage Detector | >90% mAP | - | <150ms |

## Roadmap

### Fase 1: MVP (4-6 semanas)
- [ ] Estructura del proyecto
- [ ] API básica con FastAPI
- [ ] Integración de modelos pre-entrenados (CLIP, ViT)
- [ ] Weak labeling pipeline con Claude
- [ ] Dataset inicial (5,000 imágenes)
- [ ] Condition Score v1

### Fase 2: Core Models (6-8 semanas)
- [ ] Fine-tuning de Condition Score
- [ ] Quality Score model
- [ ] Room Classifier
- [ ] API completa
- [ ] Docker deployment

### Fase 3: Advanced (8-12 semanas)
- [ ] Damage Detector con segmentación
- [ ] Feature Extractor
- [ ] Batch processing
- [ ] Dashboard de métricas
- [ ] Documentación completa

### Fase 4: Production (ongoing)
- [ ] Kubernetes deployment
- [ ] Auto-scaling
- [ ] A/B testing de modelos
- [ ] Continuous training pipeline
- [ ] SDK para Python/JS

## Contribuir

Ver [CONTRIBUTING.md](docs/CONTRIBUTING.md)

## Licencia

MIT License - Ver [LICENSE](LICENSE)

## Referencias

- [FoxyAI Model Library](https://foxyai.com/foxy-ai-model-library/)
- [Restb.ai](https://restb.ai/)
- [Fannie Mae Condition Ratings](https://singlefamily.fanniemae.com/media/9391/display)
