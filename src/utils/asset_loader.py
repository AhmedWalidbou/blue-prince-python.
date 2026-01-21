"""Asset loading and caching utilities for the game (improved version).

Points clés:
- Chargement *robuste* des polices: bascule automatique vers la police par défaut
  si la police personnalisée n'est pas disponible.
- Gestion *sûre* des sons: initialisation conditionnelle du mixer et fallback gracieux
  (clé présente dans le dict mais valeur None si indisponible).
- Cache d'images clé→surface + sous-cache pour les versions redimensionnées.
- Placeholder réutilisable (par taille) pour les images manquantes.
- API pratique: get_font(), get_sound(), play(), get_image(), preload_images(), clear_cache().
- Journalisation via logging (évite les prints bruyants en prod/test).
"""
from __future__ import annotations

import os
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

import pygame

from src.constants import (
    FONT_PATH, FONT_SIZE_S, FONT_SIZE_M, FONT_SIZE_L, FONT_SIZE_XL,
    SOUND_MOVE, SOUND_COLLECT, SOUND_DOOR_OPEN, SOUND_GAME_OVER,
    SOUND_WIN, SOUND_ACHIEVEMENT, SOUND_EAT, SOUND_SHOP,
    UI_BG_COLOR, TEXT_COLOR, CELL_SIZE,
)

logger = logging.getLogger(__name__)


class AssetLoader:
    """Centralise le chargement et la mise en cache des assets (fonts, sons, images).

    Cette classe est *agnostique* de l'UI: elle n'impose pas d'initialiser l'écran
    avant son usage. Elle s'adapte aux environnements sans audio.
    """

    # Clés standardisées
    FONT_KEYS = ("s", "m", "l", "xl")

    def __init__(self, base_path: Optional[str | os.PathLike] = None):
        # Racine projet (.. depuis ce fichier par défaut)
        self.base_path = Path(base_path) if base_path else Path(__file__).resolve().parent.parent

        # Caches
        self.fonts: Dict[str, pygame.font.Font] = {}
        self.sounds: Dict[str, Optional[pygame.mixer.Sound]] = {}
        self.images: Dict[str, pygame.Surface] = {}
        self._placeholders: Dict[Tuple[int, int], pygame.Surface] = {}

        # État audio
        self._mixer_ok: bool = False

        # Placeholder par défaut (CELL_SIZE)
        self.placeholder_image = self._get_or_create_placeholder(CELL_SIZE, CELL_SIZE)

        # Chargements de base
        self._load_fonts()
        self._init_mixer_and_load_sounds()

    # --------------------------- Fonts ---------------------------------
    def _load_fonts(self) -> None:
        """Charge les polices en essayant la police custom puis fallback sur default.
        On active le *gras* par rendu (via pygame ne change pas l'objet font),
        mais on conserve la même instance par taille pour profiter du cache.
        """
        pygame.font.init()

        def load_one(size: int) -> pygame.font.Font:
            # Essaye la police custom puis fallback vers la police par défaut
            try:
                return pygame.font.Font(FONT_PATH, size)
            except Exception as e:
                logger.warning("Font at %s unavailable (%s) → fallback to default font.", FONT_PATH, e)
                return pygame.font.Font(None, size)

        sizes = {
            "s": FONT_SIZE_S,
            "m": FONT_SIZE_M,
            "l": FONT_SIZE_L,
            "xl": FONT_SIZE_XL,
        }
        for key, sz in sizes.items():
            self.fonts[key] = load_one(sz)

    def get_font(self, size_key: str) -> pygame.font.Font:
        """Récupère une police par clé ('s','m','l','xl'). Fallback → 'm'."""
        font = self.fonts.get(size_key)
        if font is None:
            logger.warning("Font key '%s' not found. Falling back to 'm'.", size_key)
            font = self.fonts["m"]
        return font

    # --------------------------- Sounds --------------------------------
    def _init_mixer_and_load_sounds(self) -> None:
        """Initialise le mixer si possible puis tente de charger les sons.
        En cas d'échec (environnement sans audio), *ne lève pas* et garde les
        clés dans le dict avec valeur None (API stable).
        """
        sound_dir = self.base_path / "assets" / "sounds"

        # Essaye d'initialiser le mixer si pas déjà fait
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._mixer_ok = True
        except Exception as e:
            self._mixer_ok = False
            logger.warning("Audio mixer unavailable: %s", e)

        sound_files = {
            "move": SOUND_MOVE,
            "collect": SOUND_COLLECT,
            "door_open": SOUND_DOOR_OPEN,
            "game_over": SOUND_GAME_OVER,
            "win": SOUND_WIN,
            "achievement": SOUND_ACHIEVEMENT,
            "eat": SOUND_EAT,
            "shop": SOUND_SHOP,
        }

        for name, filename in sound_files.items():
            path = sound_dir / filename
            if not self._mixer_ok or not path.exists():
                if not path.exists():
                    logger.info("Sound file not found: %s", path)
                self.sounds[name] = None
                continue
            try:
                self.sounds[name] = pygame.mixer.Sound(str(path))
            except Exception as e:
                logger.warning("Could not load sound '%s' (%s).", name, e)
                self.sounds[name] = None

    def get_sound(self, sound_name: str) -> Optional[pygame.mixer.Sound]:
        """Retourne l'objet Sound (ou None) sans lancer d'exception."""
        if sound_name not in self.sounds:
            logger.info("Sound key '%s' not found in cache.", sound_name)
        return self.sounds.get(sound_name)

    def play(self, sound_name: str, *, volume: Optional[float] = None) -> None:
        """Joue un son s'il est disponible. `volume` ∈ [0,1]."""
        snd = self.get_sound(sound_name)
        if snd is None:
            return
        if volume is not None:
            try:
                snd.set_volume(max(0.0, min(1.0, float(volume))))
            except Exception:  # garde silencieux
                pass
        try:
            snd.play()
        except Exception as e:
            logger.debug("Sound '%s' could not play: %s", sound_name, e)

    # --------------------------- Images --------------------------------
    def _get_or_create_placeholder(self, width: int, height: int) -> pygame.Surface:
        key = (int(width), int(height))
        if key in self._placeholders:
            return self._placeholders[key]

        surf = pygame.Surface(key, pygame.SRCALPHA)
        surf.fill(UI_BG_COLOR)
        pygame.draw.rect(surf, TEXT_COLOR, surf.get_rect(), 2)

        try:
            font = pygame.font.Font(None, max(12, min(width, height)//3))
            txt = font.render("?", True, TEXT_COLOR)
            rect = txt.get_rect(center=surf.get_rect().center)
            surf.blit(txt, rect)
        except Exception as e:
            logger.debug("Placeholder text render failed: %s", e)

        self._placeholders[key] = surf
        return surf

    def _safe_convert(self, img: pygame.Surface) -> pygame.Surface:
        """Convertit l'image pour accélérer le blit si un display existe.
        Utilise convert_alpha si possible, sinon retourne l'original.
        """
        try:
            if pygame.get_init() and pygame.display.get_surface() is not None:
                # On présume PNG/with alpha → convert_alpha
                return img.convert_alpha()
        except Exception:
            pass
        return img

    def get_image(self, relative_path: str, scale_to: Optional[Tuple[int, int]] = None) -> pygame.Surface:
        """Retourne une image chargée et mise en cache.

        - `relative_path` est relatif à `base_path`.
        - `scale_to` permet d'obtenir une version redimensionnée (mise en cache sous une clé composée).
        - Retourne un *placeholder* en cas d'erreur (et le met en cache pour éviter
          un flood d'exceptions).
        """
        cache_key = f"{relative_path}::{scale_to}"
        if cache_key in self.images:
            return self.images[cache_key]

        try:
            # Cache brut du chemin original
            if relative_path in self.images:
                img = self.images[relative_path]
            else:
                full_path = (self.base_path / relative_path).resolve()
                if not full_path.exists():
                    raise FileNotFoundError(f"Image file not found: {full_path}")
                img = pygame.image.load(str(full_path))
                img = self._safe_convert(img)
                self.images[relative_path] = img

            if scale_to:
                img = pygame.transform.smoothscale(img, (int(scale_to[0]), int(scale_to[1])))

            self.images[cache_key] = img
            return img
        except Exception as e:
            logger.warning("Error loading image '%s': %s. Using placeholder.", relative_path, e)
            ph = self._get_or_create_placeholder(*(scale_to if scale_to else (CELL_SIZE, CELL_SIZE)))
            self.images[cache_key] = ph
            return ph

    # --------------------------- Utils ---------------------------------
    def preload_images(self, entries: list[Tuple[str, Optional[Tuple[int, int]]]]) -> None:
        """Précharge en masse des images (chemin relatif, taille optionnelle)."""
        for rel, size in entries:
            self.get_image(rel, size)

    def clear_cache(self, *, images: bool = True, fonts: bool = False, sounds: bool = False) -> None:
        """Vide tout ou partie des caches (utile pour hot-reload d'assets)."""
        if images:
            self.images.clear()
        if fonts:
            self.fonts.clear()
        if sounds:
            self.sounds.clear()
