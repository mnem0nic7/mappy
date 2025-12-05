"""
Command-line interface for the Mappy D&D mapping tool.
"""

import click
from pathlib import Path

from .generator import MapGenerator, MapType
from .grid import GridCalculator, GridStyle
from .exporter import MapExporter


@click.group()
@click.version_option(version="0.1.0", prog_name="mappy")
def main():
    """
    Mappy - A D&D Mapping Tool

    Generate battle maps with customizable grid overlays for tabletop gaming.
    """
    pass


@main.command()
@click.option(
    "--width", "-w",
    default=1400,
    help="Map width in pixels (default: 1400)",
)
@click.option(
    "--height", "-h",
    default=1000,
    help="Map height in pixels (default: 1000)",
)
@click.option(
    "--type", "-t",
    "map_type",
    type=click.Choice(["dungeon", "cave", "terrain", "blank"]),
    default="dungeon",
    help="Type of map to generate",
)
@click.option(
    "--complexity", "-c",
    default=0.5,
    type=float,
    help="Map complexity from 0.0 to 1.0 (default: 0.5)",
)
@click.option(
    "--seed", "-s",
    default=None,
    type=int,
    help="Random seed for reproducible generation",
)
@click.option(
    "--name", "-n",
    default="map",
    help="Base name for output files (default: map)",
)
@click.option(
    "--output", "-o",
    default="output",
    help="Output directory (default: output)",
)
@click.option(
    "--format", "-f",
    type=click.Choice(["png", "jpg", "webp"]),
    default="png",
    help="Output format (default: png)",
)
@click.option(
    "--cell-size",
    default=None,
    type=int,
    help="Grid cell size in pixels (auto-calculated if not specified)",
)
@click.option(
    "--grid-style",
    type=click.Choice(["lines", "dots", "crosses", "dashed"]),
    default="lines",
    help="Style of grid overlay (default: lines)",
)
@click.option(
    "--grid-opacity",
    default=100,
    type=int,
    help="Grid opacity from 0-255 (default: 100)",
)
@click.option(
    "--no-grid",
    is_flag=True,
    help="Only export the no-grid version",
)
@click.option(
    "--grid-only",
    is_flag=True,
    help="Only export the grid version",
)
def generate(
    width,
    height,
    map_type,
    complexity,
    seed,
    name,
    output,
    format,
    cell_size,
    grid_style,
    grid_opacity,
    no_grid,
    grid_only,
):
    """
    Generate a new D&D battle map.

    Creates both grid and no-grid versions by default.

    Examples:

        mappy generate --type dungeon --width 1400 --height 1000

        mappy generate -t cave -w 2000 -h 1500 --name my_cave

        mappy generate --type terrain --seed 42 --complexity 0.8
    """
    click.echo(f"Generating {map_type} map ({width}x{height})...")

    # Convert map type string to enum
    type_map = {
        "dungeon": MapType.DUNGEON,
        "cave": MapType.CAVE,
        "terrain": MapType.TERRAIN,
        "blank": MapType.BLANK,
    }
    mt = type_map[map_type]

    # Generate the map
    generator = MapGenerator(seed=seed)
    image = generator.generate(
        width=width,
        height=height,
        map_type=mt,
        complexity=complexity,
    )

    # Convert grid style
    style_map = {
        "lines": GridStyle.LINES,
        "dots": GridStyle.DOTS,
        "crosses": GridStyle.CROSSES,
        "dashed": GridStyle.DASHED,
    }
    gs = style_map[grid_style]

    # Export
    exporter = MapExporter(
        output_dir=output,
        grid_style=gs,
        grid_color=(0, 0, 0, grid_opacity),
    )

    include_grid = not no_grid
    include_no_grid = not grid_only

    result = exporter.export(
        image=image,
        name=name,
        format=format,
        cell_size=cell_size,
        include_grid=include_grid,
        include_no_grid=include_no_grid,
    )

    # Display results
    grid_info = result["grid_info"]
    click.echo(f"\nGrid Configuration:")
    click.echo(f"  Cell size: {grid_info['cell_size']}px")
    click.echo(f"  Grid: {grid_info['num_columns']} x {grid_info['num_rows']} cells")
    click.echo(f"  Map scale: {grid_info['map_width_feet']}ft x {grid_info['map_height_feet']}ft")

    click.echo(f"\nExported files:")
    for file_info in result["files"]:
        click.echo(f"  {file_info['type']}: {file_info['path']}")

    click.echo("\nDone!")


@main.command()
@click.argument("image_path", type=click.Path(exists=True))
@click.option(
    "--name", "-n",
    default=None,
    help="Base name for output files (defaults to input filename)",
)
@click.option(
    "--output", "-o",
    default="output",
    help="Output directory (default: output)",
)
@click.option(
    "--cell-size",
    default=None,
    type=int,
    help="Grid cell size in pixels (auto-calculated if not specified)",
)
@click.option(
    "--grid-style",
    type=click.Choice(["lines", "dots", "crosses", "dashed"]),
    default="lines",
    help="Style of grid overlay (default: lines)",
)
@click.option(
    "--grid-opacity",
    default=100,
    type=int,
    help="Grid opacity from 0-255 (default: 100)",
)
@click.option(
    "--format", "-f",
    type=click.Choice(["png", "jpg", "webp"]),
    default="png",
    help="Output format (default: png)",
)
@click.option(
    "--all-styles",
    is_flag=True,
    help="Export all grid styles",
)
def add_grid(
    image_path,
    name,
    output,
    cell_size,
    grid_style,
    grid_opacity,
    format,
    all_styles,
):
    """
    Add a grid overlay to an existing image.

    Takes any image file and creates grid and no-grid versions.

    Examples:

        mappy add-grid my_map.png

        mappy add-grid artwork.jpg --cell-size 70 --grid-style dots

        mappy add-grid map.png --all-styles
    """
    from PIL import Image

    click.echo(f"Loading image: {image_path}")
    image = Image.open(image_path)

    # Determine output name
    if name is None:
        name = Path(image_path).stem

    # Convert grid style
    style_map = {
        "lines": GridStyle.LINES,
        "dots": GridStyle.DOTS,
        "crosses": GridStyle.CROSSES,
        "dashed": GridStyle.DASHED,
    }
    gs = style_map[grid_style]

    # Export
    exporter = MapExporter(
        output_dir=output,
        grid_style=gs,
        grid_color=(0, 0, 0, grid_opacity),
    )

    if all_styles:
        result = exporter.export_with_multiple_grid_styles(
            image=image,
            name=name,
            format=format,
            cell_size=cell_size,
        )
    else:
        result = exporter.export_both(
            image=image,
            name=name,
            format=format,
            cell_size=cell_size,
        )

    # Display results
    grid_info = result["grid_info"]
    click.echo(f"\nImage size: {image.size[0]}x{image.size[1]}")
    click.echo(f"\nGrid Configuration:")
    click.echo(f"  Cell size: {grid_info['cell_size']}px")
    click.echo(f"  Grid: {grid_info['num_columns']} x {grid_info['num_rows']} cells")
    click.echo(f"  Map scale: {grid_info['map_width_feet']}ft x {grid_info['map_height_feet']}ft")

    click.echo(f"\nExported files:")
    for file_info in result["files"]:
        style_info = f" ({file_info['style']})" if file_info.get('style') else ""
        click.echo(f"  {file_info['type']}{style_info}: {file_info['path']}")

    click.echo("\nDone!")


@main.command()
@click.option(
    "--width", "-w",
    default=1400,
    type=int,
    help="Map width in pixels",
)
@click.option(
    "--height", "-h",
    default=1000,
    type=int,
    help="Map height in pixels",
)
@click.option(
    "--cell-size",
    default=None,
    type=int,
    help="Specific cell size to analyze (auto if not specified)",
)
def grid_info(width, height, cell_size):
    """
    Display grid information for given dimensions.

    Shows recommended cell sizes and grid configurations.

    Examples:

        mappy grid-info --width 1400 --height 1000

        mappy grid-info -w 2000 -h 1500 --cell-size 50
    """
    calc = GridCalculator()

    if cell_size:
        calc.target_cell_size = cell_size

    info = calc.get_grid_info(width, height)

    click.echo(f"\nGrid Analysis for {width}x{height} map:")
    click.echo(f"{'='*40}")
    click.echo(f"  Recommended cell size: {info['cell_size']}px")
    click.echo(f"  Grid dimensions: {info['num_columns']} x {info['num_rows']} cells")
    click.echo(f"  Total cells: {info['total_cells']}")
    click.echo(f"  Grid coverage: {info['grid_width']}x{info['grid_height']}px")
    click.echo(f"  Margins: {info['margin_x']}px horizontal, {info['margin_y']}px vertical")
    click.echo(f"\nD&D Scale (5ft per cell):")
    click.echo(f"  Map represents: {info['map_width_feet']}ft x {info['map_height_feet']}ft")

    # Show alternative sizes
    click.echo(f"\nAlternative cell sizes:")
    for alt_size in GridCalculator.STANDARD_CELL_SIZES:
        cols = width // alt_size
        rows = height // alt_size
        if 5 <= cols <= 60 and 5 <= rows <= 60:
            marker = " <-- selected" if alt_size == info['cell_size'] else ""
            click.echo(f"  {alt_size}px: {cols}x{rows} cells ({cols*5}ft x {rows*5}ft){marker}")


@main.command()
@click.option(
    "--cols", "-c",
    default=20,
    type=int,
    help="Desired number of columns",
)
@click.option(
    "--rows", "-r",
    default=15,
    type=int,
    help="Desired number of rows",
)
@click.option(
    "--cell-size",
    default=70,
    type=int,
    help="Cell size in pixels (default: 70)",
)
def suggest_size(cols, rows, cell_size):
    """
    Suggest map dimensions for a desired grid layout.

    Examples:

        mappy suggest-size --cols 20 --rows 15

        mappy suggest-size -c 30 -r 20 --cell-size 50
    """
    calc = GridCalculator()
    width, height = calc.suggest_map_size(cols, rows, cell_size)

    click.echo(f"\nSuggested map dimensions:")
    click.echo(f"  For {cols}x{rows} grid with {cell_size}px cells:")
    click.echo(f"  Width: {width}px")
    click.echo(f"  Height: {height}px")
    click.echo(f"\nD&D Scale:")
    click.echo(f"  Map represents: {cols*5}ft x {rows*5}ft")


if __name__ == "__main__":
    main()
