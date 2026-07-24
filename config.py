"""Configuration values for the flower shop simulation."""

# Simulation Settings
DEFAULT_MONTHS = 6

# Financials
STARTING_CASH = 7500.00
MONTHLY_RENT = 800.00

# Staff Settings
HOURLY_WAGE = 15.50
HOURS_PER_MONTH = 80
MIN_FLORISTS = 1
MAX_FLORISTS = 4

# Greenhouse Constraints
# Capacity limits per flower type
MAX_STOCK = {
    "roses": 200,
    "daisies": 250,
    "greenery": 400
}

# Depreciation rates (applied at month end)
DEPRECIATION_RATE = {
    "roses": 0.40,
    "daisies": 0.15,
    "greenery": 0.05
}

# Maintenance costs per bunch held in stock
STOCK_COST = {
    "roses": 1.50,
    "daisies": 0.80,
    "greenery": 0.20
}

# Product Definitions
# Defines ingredients, labor time (mins), price, and max monthly demand.
BOUQUETS = {
    "Ferntastic": {
        "recipe": {"greenery": 4, "roses": 0, "daisies": 2},
        "time": 20,
        "price": 18.50,
        "demand": 175
    },
    "Be-Leaf in Yourself": {
        "recipe": {"greenery": 2, "roses": 1, "daisies": 3},
        "time": 30,
        "price": 17.75,
        "demand": 100
    },
    "You Rose to the Occasion": {
        "recipe": {"greenery": 2, "roses": 4, "daisies": 2},
        "time": 45,
        "price": 32.50,
        "demand": 250
    }
}

# Supplier Pricing
SUPPLIERS = {
    "Evergreen Essentials": {
        "roses": 2.80,
        "daisies": 1.50,
        "greenery": 0.95
    },
    "FloraGrow Distributors": {
        "roses": 1.60,
        "daisies": 1.20,
        "greenery": 1.80
    }
}
