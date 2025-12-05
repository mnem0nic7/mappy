"""
Export module for saving maps in various formats with grid options.
"""

import os
from pathlib import Path
from typing import Optional, Tuple, Union
from PIL import Image

from .grid import GridCalculator, GridRenderer, GridStyle


class MapExporter:
    """
    Export maps with optional grid overlays.

    Provides functionality to save maps as both grid and no-grid versions,
    with various format and quality options.
    """

    SUPPORTED_FORMATS = {
        "png": {"format": "PNG", "quality": None},
        "jpg": {"format": "JPEG", "quality": 95},
        "jpeg": {"format": "JPEG", "quality": 95},
        "webp": {"format": "WEBP", "quality": 90},
    }

    def __init__(
        self,
        output_dir: Union[str, Path] = "output",
        grid_style: GridStyle = GridStyle.LINES,
        grid_color: Tuple[int, int, int, int] = (0, 0, 0, 100),
        grid_line_width: int = 1,
    ):
        """
        Initialize the map exporter.

        Args:
            output_dir: Directory for saved maps.
            grid_style: Style of grid overlay.
            grid_color: RGBA color for grid lines.
            grid_line_width: Width of grid lines.
        """
        self.output_dir = Path(output_dir)
        self.grid_style = grid_style
        self.grid_color = grid_color
        self.grid_line_width = grid_line_width

        self.grid_calculator = GridCalculator()
        self.grid_renderer = GridRenderer(
            style=grid_style,
            color=grid_color,
            line_width=grid_line_width,
        )

    def export(
        self,
        image: Image.Image,
        name: str,
        format: str = "png",
        cell_size: Optional[int] = None,
        include_grid: bool = True,
        include_no_grid: bool = True,
    ) -> dict:
        """
        Export a map image with optional grid overlay.

        Args:
            image: The map image to export.
            name: Base name for output files (without extension).
            format: Output format (png, jpg, webp).
            cell_size: Grid cell size. Auto-calculated if None.
            include_grid: Whether to export a version with grid.
            include_no_grid: Whether to export a version without grid.

        Returns:
            Dictionary with export results including file paths.
        """
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        format = format.lower()
        if format not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {format}. Use: {list(self.SUPPORTED_FORMATS.keys())}")

        format_config = self.SUPPORTED_FORMATS[format]
        results = {
            "name": name,
            "format": format,
            "grid_info": None,
            "files": [],
        }

        # Calculate grid info
        width, height = image.size
        if cell_size:
            self.grid_calculator.target_cell_size = cell_size

        grid_info = self.grid_calculator.get_grid_info(width, height)
        results["grid_info"] = grid_info

        # Export no-grid version
        if include_no_grid:
            no_grid_path = self.output_dir / f"{name}_no_grid.{format}"
            self._save_image(image, no_grid_path, format_config)
            results["files"].append({
                "type": "no_grid",
                "path": str(no_grid_path),
            })

        # Export grid version
        if include_grid:
            grid_image = self.grid_renderer.render(
                image,
                cell_size=grid_info["cell_size"],
                offset_x=grid_info["margin_x"],
                offset_y=grid_info["margin_y"],
            )
            grid_path = self.output_dir / f"{name}_grid.{format}"
            self._save_image(grid_image, grid_path, format_config)
            results["files"].append({
                "type": "grid",
                "path": str(grid_path),
            })

        return results

    def export_both(
        self,
        image: Image.Image,
        name: str,
        format: str = "png",
        cell_size: Optional[int] = None,
    ) -> dict:
        """
        Convenience method to export both grid and no-grid versions.

        Args:
            image: The map image to export.
            name: Base name for output files.
            format: Output format.
            cell_size: Grid cell size (auto-calculated if None).

        Returns:
            Dictionary with export results.
        """
        return self.export(
            image=image,
            name=name,
            format=format,
            cell_size=cell_size,
            include_grid=True,
            include_no_grid=True,
        )

    def export_with_multiple_grid_styles(
        self,
        image: Image.Image,
        name: str,
        format: str = "png",
        cell_size: Optional[int] = None,
        styles: Optional[list] = None,
    ) -> dict:
        """
        Export a map with multiple grid style options.

        Args:
            image: The map image to export.
            name: Base name for output files.
            format: Output format.
            cell_size: Grid cell size (auto-calculated if None).
            styles: List of GridStyle values to export. Defaults to all.

        Returns:
            Dictionary with export results for all versions.
        """
        if styles is None:
            styles = list(GridStyle)

        self.output_dir.mkdir(parents=True, exist_ok=True)

        format = format.lower()
        format_config = self.SUPPORTED_FORMATS[format]

        width, height = image.size
        if cell_size:
            self.grid_calculator.target_cell_size = cell_size

        grid_info = self.grid_calculator.get_grid_info(width, height)

        results = {
            "name": name,
            "format": format,
            "grid_info": grid_info,
            "files": [],
        }

        # Export no-grid version
        no_grid_path = self.output_dir / f"{name}_no_grid.{format}"
        self._save_image(image, no_grid_path, format_config)
        results["files"].append({
            "type": "no_grid",
            "style": None,
            "path": str(no_grid_path),
        })

        # Export each grid style
        for style in styles:
            renderer = GridRenderer(
                style=style,
                color=self.grid_color,
                line_width=self.grid_line_width,
            )

            grid_image = renderer.render(
                image,
                cell_size=grid_info["cell_size"],
                offset_x=grid_info["margin_x"],
                offset_y=grid_info["margin_y"],
            )

            style_path = self.output_dir / f"{name}_grid_{style.value}.{format}"
            self._save_image(grid_image, style_path, format_config)
            results["files"].append({
                "type": "grid",
                "style": style.value,
                "path": str(style_path),
            })

        return results

    def _save_image(
        self,
        image: Image.Image,
        path: Path,
        format_config: dict,
    ) -> None:
        """Save an image with appropriate format settings."""
        # Convert RGBA to RGB for JPEG
        if format_config["format"] == "JPEG" and image.mode == "RGBA":
            # Create white background
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background

        save_kwargs = {"format": format_config["format"]}
        if format_config["quality"]:
            save_kwargs["quality"] = format_config["quality"]

        image.save(path, **save_kwargs)


def quick_export(
    image: Image.Image,
    name: str,
    output_dir: str = "output",
    format: str = "png",
) -> dict:
    """
    Quick function to export a map with default settings.

    Creates both grid and no-grid versions with auto-calculated grid size.

    Args:
        image: Map image to export.
        name: Base filename.
        output_dir: Output directory.
        format: Image format.

    Returns:
        Export results dictionary.
    """
    exporter = MapExporter(output_dir=output_dir)
    return exporter.export_both(image, name, format=format)
