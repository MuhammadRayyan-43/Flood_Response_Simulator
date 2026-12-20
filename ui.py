"""Member 3 (Rayyan): Pygame display. Only reads the simulation state, never changes it.

Keys: SPACE play/pause, N one step, R reset, 1-4 scenario, A routing algorithm, G allocator
"""
import pygame

from config import CELL_SIZE, FPS, PANEL_WIDTH


def draw(screen, font, sim):
    """Draw cells, water, zone borders, routes, teams and the side panel."""
    raise NotImplementedError
