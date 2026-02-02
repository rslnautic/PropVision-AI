# Data Sources

Este documento describe las fuentes de datos disponibles para entrenar los modelos de Real Estate Vision AI.

## Base de Datos Existente: madrid_rooms

Tenemos acceso a una base de datos PostgreSQL con datos scrapeados de Idealista (Madrid):

- **~7,000 habitaciones** (rooms) activas
- **~9,800 pisos** (apartments) activos
- **Imágenes**: Arrays JSONB con URLs de imágenes de alta calidad
- **Actualización**: Pipeline diario a las 3-4 AM

### Conexión

```bash
# .env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/madrid_rooms
```

```python
import asyncpg

async def get_connection():
    return await asyncpg.connect(
        "postgresql://postgres:postgres@localhost:5432/madrid_rooms"
    )
```

---

## Schema: Tabla `rooms`

Habitaciones en pisos compartidos.

### Columnas relevantes para Vision AI

```sql
-- Identificación
id                  SERIAL PRIMARY KEY
idealista_id        VARCHAR(50) UNIQUE NOT NULL
url                 TEXT NOT NULL

-- Contenido
title               TEXT
description         TEXT
price               INTEGER

-- IMÁGENES (lo más importante)
images              JSONB DEFAULT '[]'      -- Array de URLs de imágenes
preview_images      JSONB DEFAULT '[]'      -- Thumbnails del listado
photo_count         INTEGER                 -- Número de fotos
floor_plans         JSONB DEFAULT '[]'      -- Planos

-- Ubicación
zone                VARCHAR(100)
district            VARCHAR(100)
neighborhood        VARCHAR(100)

-- Características
size_m2             INTEGER
floor               VARCHAR(20)
exterior            BOOLEAN
has_lift            BOOLEAN
furnished           BOOLEAN
has_heating         BOOLEAN
has_ac              BOOLEAN

-- Quality scoring existente (para validación)
text_quality_score      INTEGER             -- 0-100
vision_quality_score    INTEGER             -- 0-100 (legacy)
vision_condition        VARCHAR(4)          -- 'good' / 'bad'
quality_grade           VARCHAR(1)          -- A/B/C/D
market_grade            VARCHAR(1)          -- A/B/C/D (nuevo)
```

### Estructura del campo `images`

```json
[
    {
        "url": "https://img4.idealista.com/blur/WEB_DETAIL/0/id.../foto1.jpg",
        "tag": "livingRoom"
    },
    {
        "url": "https://img4.idealista.com/blur/WEB_DETAIL/0/id.../foto2.jpg",
        "tag": "bedroom"
    },
    {
        "url": "https://img4.idealista.com/blur/WEB_DETAIL/0/id.../foto3.jpg",
        "tag": "kitchen"
    }
]
```

**Tags comunes:**
- `livingRoom`, `bedroom`, `kitchen`, `bathroom`
- `terrace`, `exterior`, `views`
- `unknown` (sin clasificar)

---

## Schema: Tabla `apartments`

Pisos completos en alquiler.

### Columnas relevantes para Vision AI

```sql
-- Identificación
id                  SERIAL PRIMARY KEY
idealista_id        VARCHAR(50) UNIQUE NOT NULL
url                 TEXT NOT NULL

-- Contenido
title               TEXT
description         TEXT
price               INTEGER

-- IMÁGENES
images              JSONB DEFAULT '[]'      -- Array de URLs
preview_images      JSONB DEFAULT '[]'      -- Thumbnails
photo_count         INTEGER
floor_plans         JSONB DEFAULT '[]'

-- Características específicas de pisos
bedrooms            INTEGER
bathrooms           INTEGER
size_m2             INTEGER
built_year          INTEGER
energy_rating       VARCHAR(10)             -- A, B, C, D, E, F, G
condition           VARCHAR(50)             -- nuevo, buen estado, a reformar
property_subtype    VARCHAR(50)             -- piso, estudio, atico, duplex

-- Ubicación
zone                VARCHAR(100)
district            VARCHAR(100)
neighborhood        VARCHAR(100)

-- Amenities
furnished           BOOLEAN
has_heating         BOOLEAN
has_ac              BOOLEAN
has_terrace         BOOLEAN
has_pool            BOOLEAN
parking_included    BOOLEAN

-- Vision scoring existente (para validación)
vision_condition_score      INTEGER         -- 0-100
vision_walls_condition      INTEGER         -- 1-5
vision_bathroom_condition   INTEGER         -- 1-5
vision_kitchen_condition    INTEGER         -- 1-5
vision_floors_condition     INTEGER         -- 1-5
vision_reform_needed        VARCHAR(20)     -- 'none', 'minor', 'major'
vision_reform_areas         TEXT[]          -- ['bathroom', 'kitchen']
vision_red_flags            TEXT[]          -- ['humedad', 'instalación antigua']
vision_condition            VARCHAR(4)      -- 'good' / 'bad'
investment_grade            VARCHAR(1)      -- A/B/C/D
```

---

## Queries útiles para extraer datos

### 1. Obtener imágenes de rooms para dataset

```sql
-- Rooms con imágenes y quality grade para ground truth
SELECT
    r.idealista_id,
    r.url,
    r.images,
    r.photo_count,
    r.vision_condition,
    r.quality_grade,
    r.market_grade,
    r.price,
    r.zone,
    r.furnished,
    r.has_heating,
    r.has_ac
FROM rooms r
WHERE r.is_active = TRUE
  AND r.images IS NOT NULL
  AND jsonb_array_length(r.images) > 0
ORDER BY r.photo_count DESC
LIMIT 5000;
```

### 2. Obtener imágenes de apartments

```sql
-- Apartments con scoring existente para validación
SELECT
    a.idealista_id,
    a.url,
    a.images,
    a.photo_count,
    a.vision_condition,
    a.vision_reform_needed,
    a.vision_walls_condition,
    a.vision_bathroom_condition,
    a.vision_kitchen_condition,
    a.investment_grade,
    a.price,
    a.bedrooms,
    a.size_m2,
    a.zone
FROM apartments a
WHERE a.is_active = TRUE
  AND a.images IS NOT NULL
  AND jsonb_array_length(a.images) > 0
ORDER BY a.photo_count DESC
LIMIT 5000;
```

### 3. Extraer URLs de imágenes individuales

```sql
-- Expandir JSON array a filas individuales
SELECT
    r.idealista_id,
    r.zone,
    r.vision_condition,
    img->>'url' as image_url,
    img->>'tag' as room_type
FROM rooms r,
     jsonb_array_elements(r.images) as img
WHERE r.is_active = TRUE
  AND r.images IS NOT NULL
  AND jsonb_array_length(r.images) > 0
LIMIT 10000;
```

### 4. Estadísticas del dataset

```sql
-- Resumen de imágenes disponibles
SELECT
    'rooms' as table_name,
    COUNT(*) as total_records,
    SUM(photo_count) as total_images,
    ROUND(AVG(photo_count), 1) as avg_images_per_record,
    COUNT(*) FILTER (WHERE vision_condition IS NOT NULL) as with_vision_label
FROM rooms
WHERE is_active = TRUE AND images IS NOT NULL

UNION ALL

SELECT
    'apartments' as table_name,
    COUNT(*) as total_records,
    SUM(photo_count) as total_images,
    ROUND(AVG(photo_count), 1) as avg_images_per_record,
    COUNT(*) FILTER (WHERE vision_condition IS NOT NULL) as with_vision_label
FROM apartments
WHERE is_active = TRUE AND images IS NOT NULL;
```

---

## Script de descarga de imágenes

```python
"""
scripts/download_images.py
Descarga imágenes de la BD para crear dataset de entrenamiento.
"""
import asyncio
import asyncpg
import httpx
from pathlib import Path
from typing import Optional
import json

async def download_images(
    output_dir: str = "./data/images",
    table: str = "rooms",
    limit: int = 1000,
    database_url: str = "postgresql://postgres:postgres@localhost:5432/madrid_rooms"
):
    """Descarga imágenes de la base de datos."""

    output_path = Path(output_dir) / table
    output_path.mkdir(parents=True, exist_ok=True)

    conn = await asyncpg.connect(database_url)

    # Query según tabla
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
            SELECT idealista_id, images, vision_condition, investment_grade as quality_grade, zone
            FROM apartments
            WHERE is_active = TRUE
              AND images IS NOT NULL
              AND jsonb_array_length(images) > 0
            ORDER BY photo_count DESC
            LIMIT $1
        """

    rows = await conn.fetch(query, limit)
    await conn.close()

    # Metadata para el dataset
    metadata = []

    async with httpx.AsyncClient(timeout=30) as client:
        for row in rows:
            idealista_id = row['idealista_id']
            images = json.loads(row['images']) if isinstance(row['images'], str) else row['images']

            property_dir = output_path / idealista_id
            property_dir.mkdir(exist_ok=True)

            for i, img in enumerate(images):
                url = img.get('url') if isinstance(img, dict) else img
                tag = img.get('tag', 'unknown') if isinstance(img, dict) else 'unknown'

                if not url:
                    continue

                filename = f"{i:02d}_{tag}.jpg"
                filepath = property_dir / filename

                if filepath.exists():
                    continue

                try:
                    response = await client.get(url)
                    if response.status_code == 200:
                        filepath.write_bytes(response.content)

                        metadata.append({
                            "idealista_id": idealista_id,
                            "image_path": str(filepath.relative_to(output_path.parent)),
                            "room_type": tag,
                            "vision_condition": row['vision_condition'],
                            "quality_grade": row['quality_grade'],
                            "zone": row['zone']
                        })

                except Exception as e:
                    print(f"Error downloading {url}: {e}")

            print(f"Downloaded {len(images)} images for {idealista_id}")

    # Guardar metadata
    metadata_path = output_path.parent / f"{table}_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"\nTotal: {len(metadata)} images")
    print(f"Metadata saved to: {metadata_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--table", choices=["rooms", "apartments"], default="rooms")
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument("--output", default="./data/images")
    args = parser.parse_args()

    asyncio.run(download_images(
        output_dir=args.output,
        table=args.table,
        limit=args.limit
    ))
```

---

## Labels existentes para validación

La base de datos ya tiene scoring de visión que puede servir como ground truth inicial:

### Rooms

| Columna | Valores | Descripción |
|---------|---------|-------------|
| `vision_condition` | 'good', 'bad' | Clasificación binaria de condición visual |
| `quality_grade` | A, B, C, D | Grado de calidad (legacy, incluye precio) |
| `market_grade` | A, B, C, D | Grado de mercado (visual + posición de precio) |

### Apartments

| Columna | Valores | Descripción |
|---------|---------|-------------|
| `vision_condition` | 'good', 'bad' | Clasificación binaria |
| `vision_walls_condition` | 1-5 | Estado de paredes |
| `vision_bathroom_condition` | 1-5 | Estado del baño |
| `vision_kitchen_condition` | 1-5 | Estado de cocina |
| `vision_floors_condition` | 1-5 | Estado de suelos |
| `vision_reform_needed` | 'none', 'minor', 'major' | Nivel de reforma necesaria |
| `vision_reform_areas` | TEXT[] | Áreas que necesitan reforma |
| `vision_red_flags` | TEXT[] | Problemas detectados |
| `investment_grade` | A, B, C, D | Grado de inversión |

---

## Estimación de dataset

```
ROOMS:
- ~7,000 propiedades activas
- ~10 imágenes promedio por propiedad
- ~70,000 imágenes potenciales
- ~3,000 con vision_condition etiquetado

APARTMENTS:
- ~9,800 propiedades activas
- ~15 imágenes promedio por propiedad
- ~147,000 imágenes potenciales
- ~2,000 con scoring detallado

TOTAL: ~217,000 imágenes disponibles
```

---

## Mapeo a categorías de entrenamiento

### Condition Score (C1-C6)

```python
# Mapeo de vision_condition a Fannie Mae C-score
CONDITION_MAPPING = {
    # Datos existentes → Training label
    'good': 'C3',      # Good (puede refinarse con weak labeling)
    'bad': 'C5',       # Fair (puede refinarse con weak labeling)
}

# Para apartments con scoring detallado:
def map_apartment_to_condition(row):
    """Mapea scoring detallado a C-score."""
    avg_score = (
        row['vision_walls_condition'] +
        row['vision_bathroom_condition'] +
        row['vision_kitchen_condition'] +
        row['vision_floors_condition']
    ) / 4

    if avg_score >= 4.5:
        return 'C2'  # Like New
    elif avg_score >= 3.5:
        return 'C3'  # Good
    elif avg_score >= 2.5:
        return 'C4'  # Average
    elif avg_score >= 1.5:
        return 'C5'  # Fair
    else:
        return 'C6'  # Poor
```

### Room Classifier

```python
# Tags de imagen → Room type
TAG_MAPPING = {
    'livingRoom': 'living_room',
    'bedroom': 'bedroom',
    'kitchen': 'kitchen',
    'bathroom': 'bathroom',
    'terrace': 'terrace',
    'exterior': 'exterior',
    'views': 'exterior',
    'unknown': None,  # Requiere clasificación
}
```

---

## Próximos pasos

1. **Descargar subset inicial**: 5,000 propiedades (~50,000 imágenes)
2. **Weak labeling con Claude**: Etiquetar C-score automáticamente
3. **Validación manual**: Revisar 500 imágenes para accuracy
4. **Fine-tuning**: Entrenar clasificador de condición
5. **Iterar**: Expandir dataset y refinar modelo
