"""Bouquet data model used by the simulation."""

from dataclasses import dataclass

@dataclass
class Bouquet:
    """
    Simple data class for one bouquet type in the game. It stores the recipe, preparation time, price and demand information.
    """
    name: str
    recipe: dict # Materials for making flower bouquets
    prep_time: int  # minutes
    price: float
    demand: int

    def __str__(self):
        '''Return bouquet's name and price.'''
        return f"{self.name} (£{self.price:.2f})"
