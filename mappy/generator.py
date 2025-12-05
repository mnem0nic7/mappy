"""
Map generation module for creating various types of D&D maps.
"""

from enum import Enum
from typing import Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

try:
    import noise
    HAS_NOISE = True
except ImportError:
    HAS_NOISE = False


class MapType(Enum):
    """Types of maps that can be generated."""
    DUNGEON = "dungeon"
    CAVE = "cave"
    TERRAIN = "terrain"
    BLANK = "blank"


class ColorPalette:
    """Color palettes for different map types."""

    DUNGEON = {
        "floor": (139, 119, 101),      # Tan stone
        "wall": (64, 64, 64),           # Dark gray
        "accent": (101, 67, 33),        # Dark brown
        "highlight": (169, 149, 131),   # Light stone
    }

    CAVE = {
        "floor": (128, 128, 112),       # Gray-green stone
        "wall": (48, 48, 48),           # Dark rock
        "accent": (96, 96, 80),         # Mid stone
        "highlight": (160, 160, 144),   # Light stone
    }

    TERRAIN = {
        "grass": (76, 141, 72),         # Green grass
        "dirt": (139, 119, 101),        # Brown dirt
        "water": (64, 164, 223),        # Blue water
        "rock": (128, 128, 128),        # Gray rock
    }


class MapGenerator:
    """
    Generate procedural maps for D&D encounters.

    Supports dungeon rooms, cave systems, and terrain maps.
    """

    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the map generator.

        Args:
            seed: Random seed for reproducible generation.
        """
        self.seed = seed
        if seed is not None:
            np.random.seed(seed)

    def generate(
        self,
        width: int,
        height: int,
        map_type: MapType = MapType.DUNGEON,
        complexity: float = 0.5,
    ) -> Image.Image:
        """
        Generate a map of the specified type and size.

        Args:
            width: Width of the map in pixels.
            height: Height of the map in pixels.
            map_type: Type of map to generate.
            complexity: Value from 0-1 controlling map detail level.

        Returns:
            PIL Image containing the generated map.
        """
        if map_type == MapType.DUNGEON:
            return self._generate_dungeon(width, height, complexity)
        elif map_type == MapType.CAVE:
            return self._generate_cave(width, height, complexity)
        elif map_type == MapType.TERRAIN:
            return self._generate_terrain(width, height, complexity)
        else:
            return self._generate_blank(width, height)

    def _generate_dungeon(
        self, width: int, height: int, complexity: float
    ) -> Image.Image:
        """Generate a dungeon-style map with rooms and corridors."""
        img = Image.new("RGB", (width, height), ColorPalette.DUNGEON["wall"])
        draw = ImageDraw.Draw(img)

        # Calculate number of rooms based on complexity
        min_rooms = 3
        max_rooms = int(5 + complexity * 10)
        num_rooms = np.random.randint(min_rooms, max_rooms + 1)

        rooms = []
        margin = 20

        # Generate rooms
        for _ in range(num_rooms * 3):  # Try multiple times to place rooms
            if len(rooms) >= num_rooms:
                break

            room_w = np.random.randint(80, min(200, width // 3))
            room_h = np.random.randint(80, min(200, height // 3))
            room_x = np.random.randint(margin, max(margin + 1, width - room_w - margin))
            room_y = np.random.randint(margin, max(margin + 1, height - room_h - margin))

            # Check for overlap
            new_room = (room_x, room_y, room_x + room_w, room_y + room_h)
            overlap = False
            for existing in rooms:
                if self._rooms_overlap(new_room, existing, margin=10):
                    overlap = True
                    break

            if not overlap:
                rooms.append(new_room)
                # Draw room floor
                draw.rectangle(new_room, fill=ColorPalette.DUNGEON["floor"])
                # Add subtle texture
                self._add_stone_texture(img, new_room, ColorPalette.DUNGEON)

        # Connect rooms with corridors
        for i in range(len(rooms) - 1):
            self._draw_corridor(draw, rooms[i], rooms[i + 1], ColorPalette.DUNGEON)

        # Add some details
        self._add_dungeon_details(img, rooms, complexity)

        return img

    def _generate_cave(
        self, width: int, height: int, complexity: float
    ) -> Image.Image:
        """Generate a cave-style map using cellular automata."""
        # Initialize with noise
        cave_map = np.random.random((height, width)) < (0.45 + complexity * 0.1)

        # Apply cellular automata rules
        iterations = int(4 + complexity * 4)
        for _ in range(iterations):
            cave_map = self._cellular_automata_step(cave_map)

        # Convert to image
        img = Image.new("RGB", (width, height), ColorPalette.CAVE["wall"])
        pixels = img.load()

        for y in range(height):
            for x in range(width):
                if cave_map[y, x]:
                    # Add some color variation
                    variation = np.random.randint(-10, 10)
                    color = tuple(
                        max(0, min(255, c + variation))
                        for c in ColorPalette.CAVE["floor"]
                    )
                    pixels[x, y] = color

        # Smooth the result
        img = img.filter(ImageFilter.SMOOTH)

        return img

    def _generate_terrain(
        self, width: int, height: int, complexity: float
    ) -> Image.Image:
        """Generate outdoor terrain using Perlin noise."""
        img = Image.new("RGB", (width, height), ColorPalette.TERRAIN["grass"])
        pixels = img.load()

        if HAS_NOISE:
            scale = 100.0 / (1 + complexity)
            octaves = int(4 + complexity * 4)

            for y in range(height):
                for x in range(width):
                    # Generate noise value
                    n = noise.pnoise2(
                        x / scale,
                        y / scale,
                        octaves=octaves,
                        persistence=0.5,
                        lacunarity=2.0,
                        repeatx=width,
                        repeaty=height,
                        base=self.seed or 0,
                    )

                    # Map noise to terrain types
                    if n < -0.2:
                        color = ColorPalette.TERRAIN["water"]
                    elif n < 0.0:
                        color = ColorPalette.TERRAIN["dirt"]
                    elif n < 0.3:
                        color = ColorPalette.TERRAIN["grass"]
                    else:
                        color = ColorPalette.TERRAIN["rock"]

                    # Add variation
                    variation = int(n * 20)
                    color = tuple(
                        max(0, min(255, c + variation))
                        for c in color
                    )
                    pixels[x, y] = color
        else:
            # Fallback without noise library
            self._generate_simple_terrain(img, width, height)

        return img

    def _generate_blank(self, width: int, height: int) -> Image.Image:
        """Generate a blank parchment-style map."""
        # Create base parchment color
        base_color = (245, 235, 220)
        img = Image.new("RGB", (width, height), base_color)
        pixels = img.load()

        # Add subtle texture
        for y in range(height):
            for x in range(width):
                variation = np.random.randint(-8, 8)
                color = tuple(
                    max(0, min(255, c + variation))
                    for c in base_color
                )
                pixels[x, y] = color

        return img

    def _rooms_overlap(
        self,
        room1: Tuple[int, int, int, int],
        room2: Tuple[int, int, int, int],
        margin: int = 0,
    ) -> bool:
        """Check if two rooms overlap (with optional margin)."""
        x1, y1, x2, y2 = room1
        x3, y3, x4, y4 = room2

        return not (
            x2 + margin < x3 or
            x4 + margin < x1 or
            y2 + margin < y3 or
            y4 + margin < y1
        )

    def _draw_corridor(
        self,
        draw: ImageDraw.Draw,
        room1: Tuple[int, int, int, int],
        room2: Tuple[int, int, int, int],
        palette: dict,
    ) -> None:
        """Draw a corridor connecting two rooms."""
        # Get center points
        cx1 = (room1[0] + room1[2]) // 2
        cy1 = (room1[1] + room1[3]) // 2
        cx2 = (room2[0] + room2[2]) // 2
        cy2 = (room2[1] + room2[3]) // 2

        corridor_width = 30

        # Draw L-shaped corridor
        if np.random.random() < 0.5:
            # Horizontal first, then vertical
            draw.rectangle(
                [min(cx1, cx2), cy1 - corridor_width // 2,
                 max(cx1, cx2), cy1 + corridor_width // 2],
                fill=palette["floor"]
            )
            draw.rectangle(
                [cx2 - corridor_width // 2, min(cy1, cy2),
                 cx2 + corridor_width // 2, max(cy1, cy2)],
                fill=palette["floor"]
            )
        else:
            # Vertical first, then horizontal
            draw.rectangle(
                [cx1 - corridor_width // 2, min(cy1, cy2),
                 cx1 + corridor_width // 2, max(cy1, cy2)],
                fill=palette["floor"]
            )
            draw.rectangle(
                [min(cx1, cx2), cy2 - corridor_width // 2,
                 max(cx1, cx2), cy2 + corridor_width // 2],
                fill=palette["floor"]
            )

    def _add_stone_texture(
        self,
        img: Image.Image,
        bounds: Tuple[int, int, int, int],
        palette: dict,
    ) -> None:
        """Add subtle stone texture to a rectangular area."""
        pixels = img.load()
        x1, y1, x2, y2 = bounds

        for y in range(y1, y2):
            for x in range(x1, x2):
                if np.random.random() < 0.3:
                    variation = np.random.randint(-15, 15)
                    current = pixels[x, y]
                    new_color = tuple(
                        max(0, min(255, c + variation))
                        for c in current
                    )
                    pixels[x, y] = new_color

    def _add_dungeon_details(
        self,
        img: Image.Image,
        rooms: list,
        complexity: float,
    ) -> None:
        """Add details like pillars and alcoves to dungeon rooms."""
        draw = ImageDraw.Draw(img)

        for room in rooms:
            x1, y1, x2, y2 = room
            room_w = x2 - x1
            room_h = y2 - y1

            # Add pillars to larger rooms
            if room_w > 120 and room_h > 120 and np.random.random() < complexity:
                pillar_size = 15
                margin = 25

                # Corner pillars
                pillar_positions = [
                    (x1 + margin, y1 + margin),
                    (x2 - margin - pillar_size, y1 + margin),
                    (x1 + margin, y2 - margin - pillar_size),
                    (x2 - margin - pillar_size, y2 - margin - pillar_size),
                ]

                for px, py in pillar_positions:
                    draw.rectangle(
                        [px, py, px + pillar_size, py + pillar_size],
                        fill=ColorPalette.DUNGEON["accent"]
                    )

    def _cellular_automata_step(self, grid: np.ndarray) -> np.ndarray:
        """Perform one step of cellular automata for cave generation."""
        new_grid = np.copy(grid)
        height, width = grid.shape

        for y in range(1, height - 1):
            for x in range(1, width - 1):
                # Count neighbors
                neighbors = np.sum(grid[y-1:y+2, x-1:x+2]) - grid[y, x]

                # Apply rules
                if grid[y, x]:
                    new_grid[y, x] = neighbors >= 4
                else:
                    new_grid[y, x] = neighbors >= 5

        return new_grid

    def _generate_simple_terrain(
        self,
        img: Image.Image,
        width: int,
        height: int,
    ) -> None:
        """Generate simple terrain without noise library."""
        pixels = img.load()

        # Create some random patches
        num_patches = 20
        for _ in range(num_patches):
            px = np.random.randint(0, width)
            py = np.random.randint(0, height)
            radius = np.random.randint(30, 100)

            terrain_type = np.random.choice(["dirt", "water", "rock"])
            color = ColorPalette.TERRAIN[terrain_type]

            for y in range(max(0, py - radius), min(height, py + radius)):
                for x in range(max(0, px - radius), min(width, px + radius)):
                    dist = ((x - px) ** 2 + (y - py) ** 2) ** 0.5
                    if dist < radius:
                        variation = np.random.randint(-10, 10)
                        pixels[x, y] = tuple(
                            max(0, min(255, c + variation))
                            for c in color
                        )
