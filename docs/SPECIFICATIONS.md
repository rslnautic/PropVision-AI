# Real Estate Vision AI - Especificaciones Técnicas

## 1. Visión del Producto

### 1.1 Qué es
Sistema de análisis de imágenes inmobiliarias que extrae automáticamente:
- **Tipo de habitación** (22 categorías)
- **Score de condición** (C1-C6): Estado físico de la propiedad
- **Score de calidad** (Q1-Q6): Nivel de acabados y materiales
- **Características** (features): Piscina, terraza, vistas, parking, etc.
- **Problemas** (issues): Humedades, grietas, suciedad, desorden

### 1.2 Por qué existe
Alternativa open-source a FoxyAI y Restb.ai, enfocada en:
- Mercado español/europeo
- Precios competitivos para volumen español
- Particularidades locales (pisos vs casas, terrazas, etc.)

### 1.3 Usuarios objetivo
1. **Portales inmobiliarios**: Auto-clasificación de fotos
2. **Agencias inmobiliarias**: Valoración automática
3. **Tasadores**: Apoyo a informes de tasación
4. **Inversores/Fondos**: Análisis masivo de portfolios
5. **Propietarios**: Apps de valoración instantánea

---

## 2. Taxonomía de Clasificación

### 2.1 Tipos de Habitación (Room Types)

| ID | Código | Español | Descripción |
|----|--------|---------|-------------|
| 1 | `living_room` | Salón | Sala de estar principal |
| 2 | `bedroom` | Dormitorio | Habitación para dormir |
| 3 | `master_bedroom` | Dormitorio principal | Con baño en suite o mayor tamaño |
| 4 | `kitchen` | Cocina | Zona de cocinar |
| 5 | `bathroom` | Baño | Baño completo con ducha/bañera |
| 6 | `toilet` | Aseo | Baño sin ducha/bañera |
| 7 | `dining_room` | Comedor | Zona de comer separada |
| 8 | `office` | Despacho | Zona de trabajo |
| 9 | `hallway` | Pasillo/Recibidor | Zonas de paso |
| 10 | `terrace` | Terraza | Exterior cubierto o descubierto |
| 11 | `balcony` | Balcón | Exterior pequeño |
| 12 | `garden` | Jardín | Zona verde exterior |
| 13 | `pool` | Piscina | Zona de piscina |
| 14 | `garage` | Garaje | Parking cubierto |
| 15 | `storage` | Trastero | Zona de almacenamiento |
| 16 | `laundry` | Lavadero | Zona de lavadora/secadora |
| 17 | `stairs` | Escaleras | Zonas de escalera |
| 18 | `exterior_building` | Exterior edificio | Fachada, portal |
| 19 | `exterior_house` | Exterior casa | Fachada vivienda unifamiliar |
| 20 | `view` | Vistas | Foto de vistas desde la propiedad |
| 21 | `floorplan` | Plano | Plano de la vivienda |
| 22 | `other` | Otro | No clasificable |

### 2.2 Score de Condición (C1-C6)

Basado en Fannie Mae UAD, adaptado al mercado español:

| Score | Nombre | Descripción | Ejemplos |
|-------|--------|-------------|----------|
| **C1** | Nuevo/Impecable | Construcción nueva o reforma integral. Sin uso visible. | Obra nueva, reforma recién terminada |
| **C2** | Excelente | Muy bien mantenido. Mínimos signos de uso. | Vivienda 5-10 años muy cuidada |
| **C3** | Bueno | Bien mantenido con desgaste normal. | Vivienda típica bien cuidada |
| **C4** | Regular | Desgaste evidente. Necesita actualizaciones. | Vivienda 20+ años sin reformar |
| **C5** | Necesita reforma | Desgaste significativo. Requiere reformas. | Vivienda antigua, obsoleta |
| **C6** | Ruinoso | Daños estructurales o inhabitabilidad. | Abandono, daños graves |

**Criterios de evaluación:**
- Estado de paredes (grietas, humedades, desconchones)
- Estado de suelos (desgaste, roturas, manchas)
- Estado de carpintería (puertas, ventanas, armarios)
- Instalaciones visibles (radiadores, enchufes, tuberías)
- Limpieza y mantenimiento general

### 2.3 Score de Calidad (Q1-Q6)

| Score | Nombre | Descripción | Ejemplos |
|-------|--------|-------------|----------|
| **Q1** | Lujo | Diseño de autor. Materiales premium. Domótica. | Áticos de lujo, villas de diseño |
| **Q2** | Alta | Materiales de alta gama. Diseño cuidado. | Zonas prime, promociones de lujo |
| **Q3** | Media-Alta | Buenos materiales. Por encima de la media. | Obra nueva de calidad |
| **Q4** | Media | Materiales estándar. Construcción típica. | Vivienda típica española |
| **Q5** | Media-Baja | Materiales básicos. Acabados sencillos. | Vivienda económica, VPO |
| **Q6** | Baja | Materiales de mínima calidad. Muy básico. | Autoconstrucción |

**Criterios de evaluación:**
- Calidad de materiales (mármol vs gres vs vinilo)
- Electrodomésticos (integrados, marca, gama)
- Carpintería (madera maciza vs melamina vs PVC)
- Iluminación (diseño, calidad)
- Sanitarios (diseño, marca)
- Detalles arquitectónicos (molduras, techos, distribución)

### 2.4 Características Detectables (Features)

#### Interior
| Código | Español |
|--------|---------|
| `air_conditioning` | Aire acondicionado |
| `heating_radiator` | Calefacción radiadores |
| `underfloor_heating` | Suelo radiante |
| `fireplace` | Chimenea |
| `built_in_wardrobes` | Armarios empotrados |
| `walk_in_closet` | Vestidor |
| `bathtub` | Bañera |
| `shower` | Ducha |
| `double_sink` | Doble lavabo |
| `bidet` | Bidé |
| `kitchen_island` | Isla cocina |
| `open_kitchen` | Cocina abierta |
| `laundry_room` | Lavadero |
| `home_office` | Zona trabajo |
| `smart_home` | Domótica |
| `high_ceilings` | Techos altos |
| `exposed_brick` | Ladrillo visto |
| `wooden_beams` | Vigas madera |
| `parquet` | Parquet |
| `marble` | Mármol |

#### Exterior
| Código | Español |
|--------|---------|
| `private_pool` | Piscina privada |
| `community_pool` | Piscina comunitaria |
| `private_garden` | Jardín privado |
| `community_garden` | Jardín comunitario |
| `terrace` | Terraza |
| `balcony` | Balcón |
| `rooftop` | Azotea |
| `parking_garage` | Garaje |
| `parking_outdoor` | Parking exterior |
| `storage_room` | Trastero |
| `elevator` | Ascensor |
| `concierge` | Portero/Conserjería |
| `security` | Seguridad |
| `sea_view` | Vistas mar |
| `mountain_view` | Vistas montaña |
| `city_view` | Vistas ciudad |

### 2.5 Problemas Detectables (Issues)

| Código | Español | Severidad |
|--------|---------|-----------|
| `humidity_stains` | Manchas humedad | Alta |
| `mold` | Moho | Alta |
| `cracks_structural` | Grietas estructurales | Crítica |
| `cracks_superficial` | Grietas superficiales | Media |
| `peeling_paint` | Pintura descascarillada | Media |
| `damaged_floor` | Suelo dañado | Media |
| `outdated_fixtures` | Instalaciones obsoletas | Baja |
| `poor_lighting` | Mala iluminación | Baja |
| `clutter` | Desorden | Baja |
| `dirty` | Suciedad | Media |
| `water_damage` | Daños por agua | Alta |
| `broken_windows` | Ventanas rotas | Alta |
| `damaged_doors` | Puertas dañadas | Media |
| `rust` | Óxido | Media |
| `missing_fixtures` | Elementos faltantes | Media |

---

## 3. Arquitectura Técnica

### 3.1 Pipeline de Inferencia

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         INFERENCE PIPELINE                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   INPUT: Property photos (15-20 images)                                  │
│                                                                          │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 1: IMAGE QUALITY FILTER                                     │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │   Photo ──► [ImageQualityModel] ──► Score 1-6                    │  │
│   │                                         │                         │  │
│   │                             Score >= 3.0 ? ──► ✓ CONTINUE         │  │
│   │                             Score < 3.0  ? ──► ❌ DISCARD          │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 2: ROOM CLASSIFICATION                                      │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │   Photo ──► [RoomClassifier] ──► Room Type + Confidence          │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 3: SCORING (per image)                                      │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │   Photo ──► [ConditionScorer] ──► 1.0 - 6.0 + Confidence         │  │
│   │         ──► [QualityScorer]   ──► 1.0 - 6.0 + Confidence         │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 4: FEATURE & ISSUE DETECTION (optional)                     │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │   Photo ──► [FeatureDetector] ──► Features[] + Confidences       │  │
│   │         ──► [IssueDetector]   ──► Issues[] + Severities          │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                      │                                   │
│                                      ▼                                   │
│   ┌──────────────────────────────────────────────────────────────────┐  │
│   │ STAGE 5: AGGREGATION (per property)                               │  │
│   ├──────────────────────────────────────────────────────────────────┤  │
│   │   Group by room type ──► Weighted average ──► Overall scores     │  │
│   └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Arquitectura de Modelos

Todos los modelos usan **EfficientNet-B0** como backbone:
- **Parámetros**: 5.3M
- **Input**: 224x224 RGB
- **Features**: 1280-dimensional vector
- **Inferencia**: ONNX Runtime (CPU/GPU)

| Modelo | Tipo | Output | Latencia objetivo |
|--------|------|--------|-------------------|
| ImageQualityFilter | Regresión | 1-6 score | <30ms |
| RoomClassifier | Clasificación | 22 clases | <30ms |
| ConditionScorer | Regresión | 1-6 score | <30ms |
| QualityScorer | Regresión | 1-6 score | <30ms |
| FeatureDetector | Multi-label | 36 features | <50ms |
| IssueDetector | Multi-label | 15 issues | <50ms |

### 3.3 Stack Tecnológico

#### Backend
| Componente | Tecnología |
|------------|------------|
| Runtime | Python 3.11+ |
| Framework API | FastAPI |
| Task Queue | Celery + Redis |
| Database | PostgreSQL |
| Cache | Redis |
| Storage | S3/MinIO |

#### ML/Training
| Componente | Tecnología |
|------------|------------|
| Framework | PyTorch + timm |
| Training | PyTorch Lightning |
| Inference | ONNX Runtime |
| Experiment tracking | Weights & Biases |
| Dataset management | DVC |
| Weak labeling | Claude API (futuro) |

#### DevOps
| Componente | Tecnología |
|------------|------------|
| Containers | Docker |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus + Grafana |

---

## 4. API Specification

### 4.1 Endpoints

#### POST /v1/analyze/image
Analiza una única imagen.

**Request:**
```json
{
  "image": {
    "url": "https://...",
    "base64": "data:image/..."
  },
  "options": {
    "room_type": true,
    "condition_score": true,
    "quality_score": true,
    "features": false,
    "issues": false
  }
}
```

**Response:**
```json
{
  "id": "img_abc123",
  "status": "completed",
  "processing_time_ms": 127,

  "results": {
    "room_type": {
      "primary": "living_room",
      "confidence": 0.94,
      "secondary": "dining_room",
      "secondary_confidence": 0.23
    },
    "condition": {
      "score": 3.2,
      "label": "C3",
      "name": "Bueno",
      "confidence": 0.87
    },
    "quality": {
      "score": 3.8,
      "label": "Q4",
      "name": "Media",
      "confidence": 0.82
    },
    "features": {
      "detected": [
        {"code": "air_conditioning", "confidence": 0.96},
        {"code": "parquet", "confidence": 0.91}
      ]
    },
    "issues": {
      "detected": [
        {"code": "cracks_superficial", "severity": "medium", "confidence": 0.67}
      ]
    }
  },

  "metadata": {
    "image_quality_score": 2.1,
    "dimensions": {"width": 1920, "height": 1080}
  }
}
```

#### POST /v1/analyze/batch
Analiza múltiples imágenes.

**Request:**
```json
{
  "images": [
    {"url": "https://..."},
    {"url": "https://..."}
  ],
  "options": { ... },
  "webhook_url": "https://your-server.com/webhook"
}
```

**Response:**
```json
{
  "batch_id": "batch_xyz789",
  "status": "processing",
  "total_images": 15,
  "results_url": "/v1/results/batch_xyz789"
}
```

#### POST /v1/analyze/property
Analiza todas las imágenes de una propiedad con agregación.

**Request:**
```json
{
  "property_id": "external_123",
  "images": [
    {"url": "https://...", "hint": "living_room"},
    {"url": "https://..."}
  ],
  "property_type": "apartment"
}
```

**Response:**
```json
{
  "property_id": "external_123",
  "analysis_id": "prop_abc456",

  "summary": {
    "overall_condition": {"score": 3.2, "label": "C3"},
    "overall_quality": {"score": 3.8, "label": "Q4"},
    "key_features": ["air_conditioning", "terrace", "parquet"],
    "key_issues": ["outdated_fixtures"],
    "images_analyzed": 12,
    "images_discarded": 3
  },

  "room_breakdown": {
    "living_room": {"condition": 3.3, "quality": 4.0, "image_count": 3},
    "kitchen": {"condition": 2.8, "quality": 3.5, "image_count": 2},
    "bathroom": {"condition": 3.5, "quality": 3.8, "image_count": 2}
  },

  "individual_results": [ ... ]
}
```

### 4.2 Autenticación

```
Authorization: Bearer rev_live_xxxxxxxxxxxx
```

### 4.3 Rate Limits

| Plan | Requests/min | Images/día |
|------|--------------|------------|
| Free | 10 | 100 |
| Starter | 60 | 5,000 |
| Pro | 300 | 50,000 |

---

## 5. Training Pipeline

### 5.1 Datos Disponibles

Base de datos PostgreSQL `madrid_rooms`:
- **~7,000 rooms** con ~70,000 imágenes
- **~9,800 apartments** con ~147,000 imágenes
- **Total**: ~217,000 imágenes

Labels existentes:
- `images[].tag`: Room type (livingRoom, bedroom, kitchen, etc.)
- `vision_condition`: good/bad
- `vision_*_condition`: 1-5 por área (walls, bathroom, kitchen, floors)
- `quality_grade`: A/B/C/D

### 5.2 Mapeo de Labels

```python
# Room type
TAG_TO_ROOM = {
    'livingRoom': 'living_room',
    'bedroom': 'bedroom',
    'kitchen': 'kitchen',
    'bathroom': 'bathroom',
    'terrace': 'terrace',
    'exterior': 'exterior_building',
    'unknown': None  # Weak labeling
}

# Condition (apartments con scoring detallado)
def map_condition(row):
    avg = mean([
        row['vision_walls_condition'],
        row['vision_bathroom_condition'],
        row['vision_kitchen_condition'],
        row['vision_floors_condition']
    ])
    # 1-5 scale → 1-6 scale
    return avg * 1.2

# Quality
GRADE_TO_QUALITY = {'A': 1.5, 'B': 2.5, 'C': 4.0, 'D': 5.5}
```

### 5.3 Weak Labeling (Futuro)

Para expandir el dataset, usar Claude API para etiquetar imágenes sin labels:

```python
# Solo cuando sea necesario expandir dataset
async def weak_label_batch(images: list[str]) -> list[dict]:
    """Usa Claude API para etiquetar imágenes."""
    # Implementar cuando se necesite
    pass
```

### 5.4 Comandos de Training

```bash
# Descargar imágenes
python scripts/download_images.py --table rooms --limit 5000

# Entrenar room classifier
python training/scripts/train_room.py --config training/configs/room.yaml

# Entrenar condition scorer
python training/scripts/train_condition.py --config training/configs/condition.yaml

# Exportar a ONNX
python training/scripts/export_onnx.py --model condition --checkpoint best.ckpt
```

---

## 6. Métricas Objetivo

| Modelo | Accuracy | Latencia P95 |
|--------|----------|--------------|
| Room Classifier | >92% | <50ms |
| Condition (±1) | >85% | <50ms |
| Quality (±1) | >80% | <50ms |
| Image Quality | >90% | <30ms |

---

## 7. Roadmap

### Fase 1: MVP (2-3 semanas)
- [ ] Estructura del proyecto
- [ ] API básica con FastAPI
- [ ] Room Classifier (datos existentes)
- [ ] Condition Scorer básico
- [ ] ONNX export

### Fase 2: Core (3-4 semanas)
- [ ] Quality Scorer
- [ ] Image Quality Filter
- [ ] Batch processing
- [ ] Property aggregation
- [ ] Docker deployment

### Fase 3: Advanced (4-6 semanas)
- [ ] Feature Detector
- [ ] Issue Detector
- [ ] Webhooks
- [ ] Dashboard métricas
- [ ] Documentación API

### Fase 4: Scale (ongoing)
- [ ] Weak labeling con Claude API
- [ ] Fine-tuning con más datos
- [ ] A/B testing de modelos
- [ ] SDK Python/JS
