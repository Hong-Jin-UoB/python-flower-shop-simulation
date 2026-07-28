# Flower Shop Business Simulator

A tested, object-oriented Python simulation of monthly flower-shop operations. It connects staffing, production capacity, inventory and cash flow in one command-line workflow, with a specialist-first allocation rule for assigning bouquet work.

The project turns a set of business rules into small domain classes and predictable state changes. An order is accepted only when demand, stock and labour constraints can all be met. The simulation then updates revenue, operating costs, depreciation, supplier purchases and insolvency status in sequence.

## Engineering highlights

### Constraint-aware order processing

Every sales plan is checked against three limits before stock is deducted:

- maximum demand for each bouquet;
- the flowers required by each recipe;
- the preparation time available across the current workforce.

This keeps the operational and financial state consistent when a proposed order is not feasible.

### Specialist-first labour allocation

Florists can specialise in one bouquet and prepare it in half the standard time. The allocation routine uses a greedy specialist-first strategy: qualified florists are assigned before general staff, while each employee's remaining minutes are tracked throughout the order.

This converts the staffing rule into an explicit scheduling decision rather than applying a single shop-wide capacity estimate.

### Monthly business state

Each month links operational choices to their financial consequences. The shop records sales income, deducts wages, greenhouse costs and rent, applies stock depreciation, replenishes inventory from a selected supplier and checks for insolvency after each major outgoing.

### Small, focused object model

The implementation separates the main responsibilities across:

- `FlowerShop`, which coordinates the monthly workflow and business state;
- `Florist`, which owns employee and specialty behaviour;
- `Bouquet`, which represents product recipes, preparation times, prices and demand;
- `config.py`, which keeps business parameters outside the workflow code.

Each simulation starts with its own inventory copy, so repeated scenarios do not share mutable stock.

### Input handling and tests

The command-line interface rejects invalid ranges, non-integer values, empty names and duplicate staff names without ending the simulation. Eleven `unittest` cases check input handling, specialty timing, resource validation, inventory changes, operating costs, display output and insolvency behaviour.

## Monthly workflow

Each simulated month follows the same sequence:

1. Review the current cash balance and staffing level.
2. Hire or remove florists.
3. Enter the intended sales quantity for each bouquet.
4. Validate the order against demand, inventory and available labour.
5. Add sales income and deduct operating costs.
6. Apply stock depreciation and select suppliers for restocking.
7. Continue to the next month or stop if the shop becomes insolvent.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Starts the command-line simulation. |
| `flowershop.py` | Coordinates monthly operations, finance, staffing and inventory. |
| `florist.py` | Models employees and bouquet specialties. |
| `bouquet.py` | Defines the bouquet data model. |
| `config.py` | Stores simulation settings, products and supplier prices. |
| `tests/test_flower_shop.py` | Tests the main business rules and validation paths. |

## Requirements

- Python 3.12.10 was used for testing.
- The project uses only the Python standard library.

## Run the simulation

From the project directory, run:

```bash
python main.py
```

The program asks for the simulation length and then prompts for each monthly decision.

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

The test suite uses Python's built-in `unittest` module:

```bash
python -m unittest discover -s tests -v
```
