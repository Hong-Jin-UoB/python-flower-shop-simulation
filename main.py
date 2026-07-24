"""Entry point for the flower shop simulation."""

from flowershop import FlowerShop


def main():
    """
    Main function for starting the FlowerShop program. Creates one FlowerShop object and runs the simulation.
    """
    try:
        shop = FlowerShop()
        shop.start()
    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")


if __name__ == "__main__":
    main()
