"""
Image generation settings shared by the Python scripts.

Art style lives in style/style_config.yaml; print sizes in card-designer/print_formats.json;
card rules in schemas/deck.v3.schema.json.
"""

# =============================================================================
# IMAGE GENERATION
# =============================================================================

# Default image model: Nano Banana 2. Override with GEMINI_IMAGE_MODEL in .env
# (e.g. GEMINI_IMAGE_MODEL=gemini-3-pro-image for Nano Banana Pro).
DEFAULT_IMAGE_MODEL = "gemini-3.1-flash-image"

# Output resolution sent as imageConfig.imageSize. Must be exactly one of these
# (uppercase K). The API rejects lowercase like "2k".
VALID_IMAGE_SIZES = ("512", "1K", "2K", "4K")
DEFAULT_IMAGE_SIZE = "2K"

# Expected pixel dimensions (width, height) for 3:4 images at each size.
# Used only to log a warning if the API returns something unexpected.
# Source: Google's resolution table for Gemini 3.1 Flash Image
# (ai.google.dev/gemini-api/docs/image-generation). Note "1K" is NOT 768x1024 —
# the short side is 896, not a power of two.
#   512 and 4K: documented only (not yet seen in a real call)
#   1K and 2K: documented AND observed in real API calls (Oct 2026)
EXPECTED_DIMENSIONS_3_4 = {
    "512": (448, 600),
    "1K": (896, 1200),
    "2K": (1792, 2400),
    "4K": (3584, 4800),
}

# Price in USD per generated image, by imageSize (Nano Banana 2, standard, Oct 2026).
# Used by the spend ledger (src/spend_ledger.py).
IMAGE_PRICE_USD = {
    "512": 0.045,
    "1K": 0.067,
    "2K": 0.101,
    "4K": 0.151,
}

# Sizes for the draft -> final flow (generate_images.py --draft / --final)
DRAFT_IMAGE_SIZE = "1K"
FINAL_IMAGE_SIZE = "2K"
DEFAULT_DRAFT_VARIANTS = 2

ASPECT_RATIOS = {
    "card": "5:7",
    "identity": "16:9",
    "square": "1:1",
}
