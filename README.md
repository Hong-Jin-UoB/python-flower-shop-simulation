# Flower Shop Business Simulator

A command-line business simulation of a flower shop. Each month, you decide how many florists to employ and how many bouquets to sell. The program checks whether the shop has enough flowers and working hours, then updates its stock and cash balance.

The code separates the monthly workflow from employee behaviour, bouquet data, and configuration values.

## What the simulation covers

- Hiring and removing florists within a fixed staffing limit
- Bouquet specialties that reduce preparation time
- Sales limits based on demand, stock, and available labour
- Revenue, wages, rent, greenhouse costs, and cash balance
- Stock depreciation and supplier selection
- Insolvency detection

## How a month runs

Each simulated month follows the same sequence:

1. Review the current cash balance and staffing level.
2. Hire or remove florists.
3. Enter the intended sales quantity for each bouquet.
4. Validate the order against demand, inventory, and available labour.
5. Calculate income and operating costs.
6. Depreciate remaining stock and choose suppliers for restocking.

## Files

| File | Purpose |
|---|---|
| `main.py` | Starts the command-line simulation. |
| `flowershop.py` | Coordinates monthly operations, finance, staffing, and inventory. |
| `florist.py` | Models employees and bouquet specialties. |
| `bouquet.py` | Defines the bouquet data model. |
| `config.py` | Stores simulation settings, products, and supplier prices. |
| `tests/test_flower_shop.py` | Tests core business and validation logic. |

## Requirements

- Python 3.12.10 was used for testing.
- The program only uses the Python standard library.

## Run the simulation

From the project directory, run:

```bash
python main.py
```

The program asks for the simulation length, then prompts for each decision in turn.

Example output:

```text
Welcome to the FlowerShop Simulator!

=============== Month: 1 ===============
Cash Balance, Month Start: £7500.00

Before the month starts, there are some owner actions for you to carry out.
Current number of florists: 0
  None
```

## Run the tests

The tests use Python's `unittest` module:

```bash
python -m unittest discover -s tests -v
```

They cover input validation, staff specialties, resource checks, stock updates, operating costs, and insolvency.

## Implementation notes

- `config.py` keeps the simulation values separate from the monthly workflow.
- A new shop receives its own copy of the starting inventory.
- Labour is assigned with a specialist-first strategy, so reduced preparation times are used before general assignments.
- Each run creates a fresh shop state, which makes scenarios easy to repeat and compare.
