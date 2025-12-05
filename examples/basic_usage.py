#!/usr/bin/env python3
"""
Basic usage examples for the Mappy D&D mapping tool.
"""

from mappy import MapGenerator, MapType, MapExporter, GridStyle
from mappy.grid import GridCalculator, calculate_appropriate_grid


def example_generate_dungeon():
    """Generate a dungeon map with default settings."""
    print("=" * 50)
    print("Example 1: Generate a Dungeon Map")
    print("=" * 50)

    generator = MapGenerator(seed=42)
    image = generator.generate(
        width=1400,
        height=1000,
        map_type=MapType.DUNGEON,
        complexity=0.6,
    )

    exporter = MapExporter(output_dir="output")
    result = exporter.export_both(image, name="example_dungeon")

    print(f"Generated {result['grid_info']['num_columns']}x{result['grid_info']['num_rows']} grid")
    print(f"Cell size: {result['grid_info']['cell_size']}px")
    print("Files created:")
    for f in result['files']:
        print(f"  - {f['path']}")
    print()


def example_generate_cave():
    """Generate a cave map with custom settings."""
    print("=" * 50)
    print("Example 2: Generate a Cave Map")
    print("=" * 50)

    generator = MapGenerator(seed=123)
    image = generator.generate(
        width=1600,
        height=1200,
        map_type=MapType.CAVE,
        complexity=0.7,
    )

    exporter = MapExporter(
        output_dir="output",
        grid_style=GridStyle.DOTS,
        grid_color=(255, 255, 255, 80),  # White semi-transparent
    )
    result = exporter.export_both(image, name="example_cave")

    print(f"Generated {result['grid_info']['num_columns']}x{result['grid_info']['num_rows']} grid")
    print(f"Map represents: {result['grid_info']['map_width_feet']}ft x {result['grid_info']['map_height_feet']}ft")
    print()


def example_multiple_grid_styles():
    """Export a map with all grid style options."""
    print("=" * 50)
    print("Example 3: Multiple Grid Styles")
    print("=" * 50)

    generator = MapGenerator(seed=99)
    image = generator.generate(
        width=1000,
        height=1000,
        map_type=MapType.BLANK,
    )

    exporter = MapExporter(output_dir="output")
    result = exporter.export_with_multiple_grid_styles(
        image,
        name="example_all_styles",
        styles=[GridStyle.LINES, GridStyle.DOTS, GridStyle.CROSSES, GridStyle.DASHED],
    )

    print("Files created:")
    for f in result['files']:
        style = f.get('style', 'none')
        print(f"  - {f['type']} ({style}): {f['path']}")
    print()


def example_grid_calculation():
    """Demonstrate grid size calculation."""
    print("=" * 50)
    print("Example 4: Grid Calculation")
    print("=" * 50)

    # Get grid info for various sizes
    sizes = [(1400, 1000), (2000, 1500), (800, 600)]

    for width, height in sizes:
        info = calculate_appropriate_grid(width, height)
        print(f"\nMap size: {width}x{height}")
        print(f"  Recommended cell size: {info['cell_size']}px")
        print(f"  Grid: {info['num_columns']}x{info['num_rows']} cells")
        print(f"  D&D scale: {info['map_width_feet']}ft x {info['map_height_feet']}ft")
    print()


def example_custom_cell_size():
    """Generate a map with a specific cell size."""
    print("=" * 50)
    print("Example 5: Custom Cell Size")
    print("=" * 50)

    generator = MapGenerator()
    image = generator.generate(
        width=1400,
        height=1000,
        map_type=MapType.TERRAIN,
        complexity=0.5,
    )

    exporter = MapExporter(output_dir="output")
    result = exporter.export_both(
        image,
        name="example_custom_grid",
        cell_size=50,  # Force 50px cells
    )

    print(f"Forced cell size: 50px")
    print(f"Resulting grid: {result['grid_info']['num_columns']}x{result['grid_info']['num_rows']} cells")
    print()


def main():
    """Run all examples."""
    print("\nMappy D&D Mapping Tool - Examples\n")

    example_generate_dungeon()
    example_generate_cave()
    example_multiple_grid_styles()
    example_grid_calculation()
    example_custom_cell_size()

    print("All examples completed! Check the 'output' directory for generated maps.")


if __name__ == "__main__":
    main()
