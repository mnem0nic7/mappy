"""
Grid calculation and rendering module for D&D maps.
"""

from enum import Enum
from typing import Tuple, Optional
from PIL import Image, ImageDraw


class GridStyle(Enum):
    """Visual styles for grid overlays."""
    LINES = "lines"           # Simple line grid
    DOTS = "dots"             # Dots at intersections
    CROSSES = "crosses"       # Small crosses at intersections
    DASHED = "dashed"         # Dashed line grid


class GridCalculator:
    """
    Calculate appropriate grid sizes for D&D battle maps.

    Standard D&D uses 5-foot squares. This calculator helps determine
    optimal grid cell sizes based on map dimensions and desired scale.
    """

    # Common D&D grid scales (pixels per 5-foot square)
    STANDARD_CELL_SIZES = [32, 40, 50, 64, 70, 100, 140]

    # Target cells for different map sizes
    MIN_CELLS = 8
    MAX_CELLS = 50
    OPTIMAL_CELLS = 20

    def __init__(
        self,
        target_cell_size: Optional[int] = None,
        min_cells: int = MIN_CELLS,
        max_cells: int = MAX_CELLS,
    ):
        """
        Initialize the grid calculator.

        Args:
            target_cell_size: Preferred cell size in pixels. If None, auto-calculated.
            min_cells: Minimum number of cells along any dimension.
            max_cells: Maximum number of cells along any dimension.
        """
        self.target_cell_size = target_cell_size
        self.min_cells = min_cells
        self.max_cells = max_cells

    def calculate_grid_size(
        self,
        width: int,
        height: int,
    ) -> Tuple[int, int, int]:
        """
        Calculate optimal grid dimensions for a map.

        Args:
            width: Map width in pixels.
            height: Map height in pixels.

        Returns:
            Tuple of (cell_size, num_columns, num_rows).
        """
        if self.target_cell_size:
            cell_size = self.target_cell_size
        else:
            cell_size = self._auto_calculate_cell_size(width, height)

        num_cols = width // cell_size
        num_rows = height // cell_size

        return cell_size, num_cols, num_rows

    def _auto_calculate_cell_size(self, width: int, height: int) -> int:
        """
        Automatically determine the best cell size for given dimensions.

        Tries to achieve a reasonable number of cells while using
        a standard cell size when possible.
        """
        min_dimension = min(width, height)

        best_size = 50  # Default fallback
        best_score = float('inf')

        for cell_size in self.STANDARD_CELL_SIZES:
            num_cells = min_dimension // cell_size

            if num_cells < self.min_cells or num_cells > self.max_cells:
                continue

            # Score based on how close to optimal number of cells
            score = abs(num_cells - self.OPTIMAL_CELLS)

            # Prefer standard sizes (lower index = more standard)
            standard_bonus = self.STANDARD_CELL_SIZES.index(cell_size) * 0.5
            score += standard_bonus

            if score < best_score:
                best_score = score
                best_size = cell_size

        # If no standard size works, calculate a custom size
        if best_score == float('inf'):
            best_size = min_dimension // self.OPTIMAL_CELLS
            best_size = max(20, min(200, best_size))  # Clamp to reasonable range

        return best_size

    def suggest_map_size(
        self,
        num_cols: int,
        num_rows: int,
        cell_size: int = 70,
    ) -> Tuple[int, int]:
        """
        Suggest map dimensions for a desired grid layout.

        Args:
            num_cols: Desired number of columns.
            num_rows: Desired number of rows.
            cell_size: Cell size in pixels.

        Returns:
            Tuple of (width, height) in pixels.
        """
        width = num_cols * cell_size
        height = num_rows * cell_size
        return width, height

    def get_grid_info(self, width: int, height: int) -> dict:
        """
        Get detailed grid information for a map.

        Returns a dictionary with all grid-related calculations.
        """
        cell_size, num_cols, num_rows = self.calculate_grid_size(width, height)

        # Calculate actual map area covered by grid
        grid_width = num_cols * cell_size
        grid_height = num_rows * cell_size

        # Margins (space not covered by complete cells)
        margin_x = (width - grid_width) // 2
        margin_y = (height - grid_height) // 2

        # Scale information (assuming 5ft per cell)
        feet_per_cell = 5
        total_width_feet = num_cols * feet_per_cell
        total_height_feet = num_rows * feet_per_cell

        return {
            "cell_size": cell_size,
            "num_columns": num_cols,
            "num_rows": num_rows,
            "total_cells": num_cols * num_rows,
            "grid_width": grid_width,
            "grid_height": grid_height,
            "margin_x": margin_x,
            "margin_y": margin_y,
            "scale_feet_per_cell": feet_per_cell,
            "map_width_feet": total_width_feet,
            "map_height_feet": total_height_feet,
        }


class GridRenderer:
    """
    Render grid overlays on map images.
    """

    def __init__(
        self,
        style: GridStyle = GridStyle.LINES,
        color: Tuple[int, int, int, int] = (0, 0, 0, 128),
        line_width: int = 1,
    ):
        """
        Initialize the grid renderer.

        Args:
            style: Visual style for the grid.
            color: Grid color as RGBA tuple.
            line_width: Width of grid lines in pixels.
        """
        self.style = style
        self.color = color
        self.line_width = line_width

    def render(
        self,
        image: Image.Image,
        cell_size: int,
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> Image.Image:
        """
        Render a grid overlay on an image.

        Args:
            image: Base image to add grid to.
            cell_size: Size of each grid cell in pixels.
            offset_x: Horizontal offset for grid start.
            offset_y: Vertical offset for grid start.

        Returns:
            New image with grid overlay (original unchanged).
        """
        # Convert to RGBA for transparency support
        if image.mode != "RGBA":
            result = image.convert("RGBA")
        else:
            result = image.copy()

        # Create transparent overlay for the grid
        overlay = Image.new("RGBA", result.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        width, height = result.size

        if self.style == GridStyle.LINES:
            self._draw_line_grid(draw, width, height, cell_size, offset_x, offset_y)
        elif self.style == GridStyle.DOTS:
            self._draw_dot_grid(draw, width, height, cell_size, offset_x, offset_y)
        elif self.style == GridStyle.CROSSES:
            self._draw_cross_grid(draw, width, height, cell_size, offset_x, offset_y)
        elif self.style == GridStyle.DASHED:
            self._draw_dashed_grid(draw, width, height, cell_size, offset_x, offset_y)

        # Composite overlay onto result
        result = Image.alpha_composite(result, overlay)

        return result

    def _draw_line_grid(
        self,
        draw: ImageDraw.Draw,
        width: int,
        height: int,
        cell_size: int,
        offset_x: int,
        offset_y: int,
    ) -> None:
        """Draw a simple line grid."""
        # Vertical lines
        x = offset_x
        while x <= width:
            draw.line([(x, 0), (x, height)], fill=self.color, width=self.line_width)
            x += cell_size

        # Horizontal lines
        y = offset_y
        while y <= height:
            draw.line([(0, y), (width, y)], fill=self.color, width=self.line_width)
            y += cell_size

    def _draw_dot_grid(
        self,
        draw: ImageDraw.Draw,
        width: int,
        height: int,
        cell_size: int,
        offset_x: int,
        offset_y: int,
    ) -> None:
        """Draw dots at grid intersections."""
        dot_radius = max(2, self.line_width)

        y = offset_y
        while y <= height:
            x = offset_x
            while x <= width:
                draw.ellipse(
                    [x - dot_radius, y - dot_radius,
                     x + dot_radius, y + dot_radius],
                    fill=self.color
                )
                x += cell_size
            y += cell_size

    def _draw_cross_grid(
        self,
        draw: ImageDraw.Draw,
        width: int,
        height: int,
        cell_size: int,
        offset_x: int,
        offset_y: int,
    ) -> None:
        """Draw small crosses at grid intersections."""
        cross_size = max(4, cell_size // 10)

        y = offset_y
        while y <= height:
            x = offset_x
            while x <= width:
                # Horizontal part of cross
                draw.line(
                    [(x - cross_size, y), (x + cross_size, y)],
                    fill=self.color,
                    width=self.line_width
                )
                # Vertical part of cross
                draw.line(
                    [(x, y - cross_size), (x, y + cross_size)],
                    fill=self.color,
                    width=self.line_width
                )
                x += cell_size
            y += cell_size

    def _draw_dashed_grid(
        self,
        draw: ImageDraw.Draw,
        width: int,
        height: int,
        cell_size: int,
        offset_x: int,
        offset_y: int,
    ) -> None:
        """Draw a dashed line grid."""
        dash_length = max(4, cell_size // 8)
        gap_length = dash_length

        # Vertical dashed lines
        x = offset_x
        while x <= width:
            y = 0
            while y < height:
                end_y = min(y + dash_length, height)
                draw.line([(x, y), (x, end_y)], fill=self.color, width=self.line_width)
                y += dash_length + gap_length
            x += cell_size

        # Horizontal dashed lines
        y = offset_y
        while y <= height:
            x = 0
            while x < width:
                end_x = min(x + dash_length, width)
                draw.line([(x, y), (end_x, y)], fill=self.color, width=self.line_width)
                x += dash_length + gap_length
            y += cell_size


def calculate_appropriate_grid(
    width: int,
    height: int,
    target_cells: Optional[int] = None,
) -> dict:
    """
    Convenience function to calculate appropriate grid for any map size.

    Args:
        width: Map width in pixels.
        height: Map height in pixels.
        target_cells: Optional target number of cells along shortest dimension.

    Returns:
        Dictionary with grid information.
    """
    calc = GridCalculator()
    if target_cells:
        # Calculate cell size to achieve target
        min_dim = min(width, height)
        calc.target_cell_size = min_dim // target_cells

    return calc.get_grid_info(width, height)
