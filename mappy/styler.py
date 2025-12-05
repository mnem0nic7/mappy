"""
AI-powered map styling using Hugging Face Inference API.

This module provides functionality to generate stylized D&D battle maps
using text-to-image AI models.
"""

import io
import os
from enum import Enum
from pathlib import Path
from typing import Optional

from PIL import Image

try:
    from huggingface_hub import InferenceClient
    HAS_HF = True
except ImportError:
    HAS_HF = False

# Load .env file manually to avoid frame issues
def _load_env():
    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key and key not in os.environ:
                    os.environ[key] = value

_load_env()


class MapStyle(Enum):
    """Available art styles for map generation."""

    HAND_DRAWN = "hand_drawn"
    REALISTIC = "realistic"
    WATERCOLOR = "watercolor"
    PIXEL_ART = "pixel_art"
    DARK_FANTASY = "dark_fantasy"
    ANCIENT_PARCHMENT = "ancient_parchment"
    COMIC_BOOK = "comic_book"
    OIL_PAINTING = "oil_painting"


# Base prompt to enforce top-down perspective
TOP_DOWN_PROMPT = (
    "perfectly flat top-down view, 90 degree overhead angle, "
    "2D floor plan, orthographic projection, no perspective, "
    "bird's eye view looking straight down, flat map layout"
)

# Base prompts for each map type
MAP_TYPE_PROMPTS = {
    "dungeon": "dungeon floor plan with stone rooms and corridors, multiple chambers connected by hallways, dungeon layout",
    "cave": "cave system floor plan with organic rock formations, cavern layout with winding passages",
    "terrain": "outdoor terrain map from above, forests and rivers, natural environment aerial view",
    "blank": "empty parchment background, clean surface, blank map",
}

# Style prompts for text-to-image generation
STYLE_PROMPTS = {
    MapStyle.HAND_DRAWN: (
        "hand-drawn map, ink sketch style, pen and paper RPG map, "
        "detailed line art, crosshatching, tabletop gaming map, parchment texture, "
        "top-down view, battle map for D&D"
    ),
    MapStyle.REALISTIC: (
        "photorealistic top-down view, stone walls and floors, "
        "dramatic lighting, torchlight, realistic textures, high detail, "
        "3D rendered battle map, atmospheric, D&D map"
    ),
    MapStyle.WATERCOLOR: (
        "watercolor painting style, soft edges, flowing colors, "
        "artistic fantasy map, pastel tones, painterly style, beautiful illustration, "
        "top-down battle map"
    ),
    MapStyle.PIXEL_ART: (
        "pixel art style, 16-bit retro game aesthetic, crisp pixels, "
        "nostalgic video game look, top-down RPG tileset, battle map"
    ),
    MapStyle.DARK_FANTASY: (
        "dark fantasy style, gothic architecture, ominous atmosphere, "
        "dramatic shadows, grimdark aesthetic, detailed stonework, "
        "mysterious and foreboding, top-down battle map"
    ),
    MapStyle.ANCIENT_PARCHMENT: (
        "ancient treasure map on aged parchment, sepia tones, worn edges, "
        "medieval cartography style, ornate details, old world map aesthetic, "
        "top-down view"
    ),
    MapStyle.COMIC_BOOK: (
        "comic book style, bold outlines, cel shading, "
        "vibrant colors, dynamic illustration, graphic novel art style, "
        "top-down battle map"
    ),
    MapStyle.OIL_PAINTING: (
        "oil painting style, classical art aesthetic, "
        "rich colors, visible brushstrokes, renaissance painting look, "
        "top-down fantasy map"
    ),
}

# Negative prompts to avoid common issues and enforce top-down view
NEGATIVE_PROMPT = (
    "blurry, low quality, distorted, deformed, ugly, "
    "text, watermark, signature, out of frame, cropped, "
    "3d perspective, isometric view, isometric projection, dimetric, "
    "side view, diagonal view, angled view, tilted angle, "
    "first person, third person, characters, people, figures, "
    "horizon line, vanishing point, depth, 3D render, "
    "raised perspective, oblique view, axonometric"
)


class MapStyler:
    """
    Generate stylized D&D battle maps using Hugging Face.

    Uses the Hugging Face Inference API for text-to-image generation.
    Requires HF_TOKEN environment variable to be set.
    """

    # Default model for text-to-image generation
    DEFAULT_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"

    def __init__(
        self,
        hf_token: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Initialize the MapStyler.

        Args:
            hf_token: Hugging Face API token. If not provided, reads from
                     HF_TOKEN environment variable.
            model: Model ID to use for image generation. Defaults to
                  stabilityai/stable-diffusion-xl-base-1.0
        """
        if not HAS_HF:
            raise ImportError(
                "huggingface_hub is required for AI styling. "
                "Install it with: pip install huggingface_hub"
            )

        self.token = hf_token or os.getenv("HF_TOKEN")
        if not self.token:
            raise ValueError(
                "Hugging Face token not found. Set HF_TOKEN environment variable "
                "or pass hf_token parameter."
            )

        self.model = model or self.DEFAULT_MODEL
        self.client = InferenceClient(token=self.token)

    def get_available_styles(self) -> list[str]:
        """Return list of available style names."""
        return [style.value for style in MapStyle]

    def stylize(
        self,
        image: Image.Image,
        style: MapStyle,
        strength: float = 0.7,
        guidance_scale: float = 7.5,
        custom_prompt: Optional[str] = None,
        map_type: str = "dungeon",
    ) -> Image.Image:
        """
        Generate a stylized map based on the input image dimensions.

        Note: Due to API limitations, this generates a new image in the
        specified style rather than transforming the input image. The
        input image's dimensions are used for the output.

        Args:
            image: Reference image (used for dimensions).
            style: The MapStyle to apply.
            strength: Unused (kept for API compatibility).
            guidance_scale: How closely to follow the prompt (1.0-20.0).
            custom_prompt: Optional custom prompt to append to style prompt.
            map_type: Type of map ("dungeon", "cave", "terrain", "blank").

        Returns:
            Stylized PIL Image.
        """
        width, height = image.size

        # Build the prompt combining map type, style, and top-down enforcement
        map_base = MAP_TYPE_PROMPTS.get(map_type, MAP_TYPE_PROMPTS["dungeon"])
        style_prompt = STYLE_PROMPTS[style]
        prompt = f"{TOP_DOWN_PROMPT}, {map_base}, {style_prompt}"

        if custom_prompt:
            prompt = f"{prompt}, {custom_prompt}"

        # Generate the styled map
        result = self.client.text_to_image(
            prompt=prompt,
            negative_prompt=NEGATIVE_PROMPT,
            guidance_scale=guidance_scale,
            width=self._normalize_dimension(width),
            height=self._normalize_dimension(height),
            model=self.model,
        )

        # Resize to match original dimensions if needed
        if result.size != (width, height):
            result = result.resize((width, height), Image.Resampling.LANCZOS)

        return result

    def generate_styled_map(
        self,
        width: int,
        height: int,
        style: MapStyle,
        map_type: str = "dungeon",
        guidance_scale: float = 7.5,
        custom_prompt: Optional[str] = None,
    ) -> Image.Image:
        """
        Generate a new stylized map from scratch.

        Args:
            width: Width of the output image.
            height: Height of the output image.
            style: The MapStyle to apply.
            map_type: Type of map ("dungeon", "cave", "terrain", "blank").
            guidance_scale: How closely to follow the prompt (1.0-20.0).
            custom_prompt: Optional custom prompt to append.

        Returns:
            Generated PIL Image.
        """
        # Build the prompt with top-down enforcement
        map_base = MAP_TYPE_PROMPTS.get(map_type, MAP_TYPE_PROMPTS["dungeon"])
        style_prompt = STYLE_PROMPTS[style]
        prompt = f"{TOP_DOWN_PROMPT}, {map_base}, {style_prompt}"

        if custom_prompt:
            prompt = f"{prompt}, {custom_prompt}"

        # Generate the map
        result = self.client.text_to_image(
            prompt=prompt,
            negative_prompt=NEGATIVE_PROMPT,
            guidance_scale=guidance_scale,
            width=self._normalize_dimension(width),
            height=self._normalize_dimension(height),
            model=self.model,
        )

        # Resize to exact requested dimensions if needed
        if result.size != (width, height):
            result = result.resize((width, height), Image.Resampling.LANCZOS)

        return result

    def stylize_with_prompt(
        self,
        image: Image.Image,
        prompt: str,
        strength: float = 0.7,
        guidance_scale: float = 7.5,
    ) -> Image.Image:
        """
        Generate a map using a completely custom prompt.

        Note: Top-down perspective is automatically enforced.

        Args:
            image: Reference image (used for dimensions).
            prompt: Custom prompt describing the desired map.
            strength: Unused (kept for API compatibility).
            guidance_scale: How closely to follow the prompt (1.0-20.0).

        Returns:
            Generated PIL Image.
        """
        width, height = image.size

        # Prepend top-down enforcement to custom prompt
        full_prompt = f"{TOP_DOWN_PROMPT}, {prompt}"

        result = self.client.text_to_image(
            prompt=full_prompt,
            negative_prompt=NEGATIVE_PROMPT,
            guidance_scale=guidance_scale,
            width=self._normalize_dimension(width),
            height=self._normalize_dimension(height),
            model=self.model,
        )

        if result.size != (width, height):
            result = result.resize((width, height), Image.Resampling.LANCZOS)

        return result

    def _normalize_dimension(self, dim: int) -> int:
        """Normalize dimension to be compatible with SDXL (multiple of 8)."""
        # SDXL works best with dimensions that are multiples of 8
        # Also cap at 1024 for API limits
        normalized = min(dim, 1024)
        return (normalized // 8) * 8


def list_styles() -> dict[str, str]:
    """
    Get a dictionary of available styles and their descriptions.

    Returns:
        Dict mapping style names to their prompt descriptions.
    """
    return {
        style.value: STYLE_PROMPTS[style]
        for style in MapStyle
    }
