# Mappy - D&D Mapping Tool

A Python tool for creating battle maps with customizable grid overlays for tabletop gaming.

## Features

- **Map Generation**: Create procedural dungeon, cave, terrain, or blank maps
- **Smart Grid Calculation**: Automatically determines appropriate grid size based on map dimensions
- **Multiple Grid Styles**: Lines, dots, crosses, or dashed patterns
- **Dual Export**: Generates both grid and no-grid versions of every map
- **Existing Image Support**: Add grids to any existing artwork or map image

## Installation

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install -r requirements.txt
```

## Quick Start

### Generate a Map

```bash
# Generate a dungeon map with default settings
mappy generate --type dungeon

# Generate a larger cave map with custom settings
mappy generate --type cave --width 2000 --height 1500 --name my_cave

# Generate terrain with specific seed for reproducibility
mappy generate --type terrain --seed 42 --complexity 0.8
```

### Add Grid to Existing Image

```bash
# Add grid to an existing map image
mappy add-grid my_artwork.png

# Customize grid style and size
mappy add-grid map.jpg --cell-size 70 --grid-style dots

# Export all grid styles at once
mappy add-grid background.png --all-styles
```

### Get Grid Information

```bash
# See recommended grid settings for dimensions
mappy grid-info --width 1400 --height 1000

# Get suggested dimensions for a specific grid layout
mappy suggest-size --cols 20 --rows 15
```

## Python API

```python
from mappy import MapGenerator, MapType, MapExporter, GridStyle

# Generate a map
generator = MapGenerator(seed=42)
image = generator.generate(
    width=1400,
    height=1000,
    map_type=MapType.DUNGEON,
    complexity=0.6
)

# Export with grid
exporter = MapExporter(
    output_dir="output",
    grid_style=GridStyle.LINES,
    grid_color=(0, 0, 0, 100)
)

result = exporter.export_both(image, name="my_dungeon")
print(f"Grid: {result['grid_info']['num_columns']}x{result['grid_info']['num_rows']} cells")
```

## Map Types

| Type | Description |
|------|-------------|
| `dungeon` | Rooms connected by corridors with stone textures |
| `cave` | Organic cave systems using cellular automata |
| `terrain` | Outdoor terrain with grass, water, and rocks |
| `blank` | Parchment-style blank canvas |

## Grid Styles

| Style | Description |
|-------|-------------|
| `lines` | Traditional square grid lines |
| `dots` | Dots at grid intersections |
| `crosses` | Small crosses at intersections |
| `dashed` | Dashed line grid |

## Grid Calculation

Mappy automatically calculates appropriate grid sizes based on:

- Map dimensions
- Standard D&D cell sizes (32, 40, 50, 64, 70, 100, 140 pixels)
- Target of ~20 cells along the shortest dimension
- Each cell represents a 5-foot square in D&D

## Output

Maps are exported to the `output/` directory with naming:

- `{name}_no_grid.{format}` - Clean version without grid
- `{name}_grid.{format}` - Version with grid overlay

## License

MIT License
