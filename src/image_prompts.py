"""
Style constants for image prompts, read from style/style_config.yaml.

AI generates scene-only images. Text and borders are rendered by Card Designer (React).
System constants (style, safety, composition) are layered by build_generation_prompt()
in generate_images.py at generation time.
"""

import style_config

# All style text now lives in style/style_config.yaml (one source shared by the
# prompt builder, the Visual Director and Image QA). These names are kept so
# existing imports keep working.
_cfg = style_config.load()

# Base style anchors for all images (unchanged Purim look)
STYLE_ANCHORS_V2 = _cfg["style_anchors"]

# Modern world (connection + tradition cards). Story world comes from deck.json "story_world".
MODERN_WORLD_STYLE = _cfg["modern_world"]

# Per-card-type composition block, built from the config
COMPOSITION_GUIDANCE = {card_type: style_config.composition_for(card_type)
                        for card_type in _cfg["composition"]}

# Shared suffix appended to all prompts at generation time (no text, no borders)
COMPOSITION_SUFFIX = _cfg["composition_suffix"]

# Safety rules as one prompt-ready string
IMAGE_SAFETY_RULES = style_config.safety_rules()
SAFETY_PROMPT = "\n".join(f"- {rule}" for rule in IMAGE_SAFETY_RULES)
