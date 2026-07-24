"""Core flower shop simulation and command-line workflow."""

import math
import config
from bouquet import Bouquet
from florist import Florist

class FlowerShop:
    """
    Main class that controls the flower shop simulation. It manages cash, stock and staff, and runs the game month by month.
    """

    def __init__(self):
        '''Initialises shop state, sets up cash, stock, staff list, bouquet offerings from config.'''
        self.cash = config.STARTING_CASH
        self.stock = config.MAX_STOCK.copy() # Must use .copy()
        self.staff = []
        self.is_bankrupt = False
        
        # Load bouquet objects from config
        self.offerings = {}
        for name, data in config.BOUQUETS.items():
            self.offerings[name] = Bouquet(
                name=name,
                recipe=data["recipe"],
                prep_time=data["time"],
                price=data["price"],
                demand=data["demand"]
            )

    def start(self):
        """Ask the user for the number of months and then run the simulation loop."""
        print("Welcome to the FlowerShop Simulator!")

        try:
            response = input(
                "How many months would you like to run the game for? "
                f"(Default {config.DEFAULT_MONTHS}): "
            )
            months = int(response) if response else config.DEFAULT_MONTHS
            if months < 1:
                raise ValueError
        except ValueError:
            print(f"Invalid duration. Using the default of {config.DEFAULT_MONTHS} months.")
            months = config.DEFAULT_MONTHS

        for i in range(1, months + 1):
            if self.is_bankrupt:
                break
            self.run_month(i)
            
        if not self.is_bankrupt:
            print("\n" + "*" * 60)
            print(f"*** Congratulations! Simulation Complete. Final Cash: £{self.cash:.2f} ***")
            print("*" * 60)

    def run_month(self, month_num):
        """
        Run all steps for a single month. This includes staff management, taking orders, updating finances, applying depreciation to stock and restocking the greenhouse.
        """
        print(f"\n{'='*15} Month: {month_num} {'='*15}")
        print(f"Cash Balance, Month Start: £{self.cash:.2f}")

        # 1. Staff Management
        self.manage_hiring()
        
        if not self.staff:
            print(f"Requirement: You must have at least {config.MIN_FLORISTS} florist.") 
            self.hire_florist()

        # 2. Sales & Operations
        orders = self.process_orders()
        
        # 3. Financials - Income
        income = sum(qty * self.offerings[name].price for name, qty in orders.items())
        self.cash += income
        
        print("\nEnd of month calculations:")
        print(f"Income: £ {income:.2f}")
        print("Outgoings:")

        # 4. Financials - Expenses
        self.pay_wages()
        if self.check_insolvency(): return

        self.pay_storage_costs()
        if self.check_insolvency(): return

        self.cash -= config.MONTHLY_RENT
        print(f"Rent: £ {config.MONTHLY_RENT:.2f}")
        if self.check_insolvency(): return

        # 5. Inventory Updates
        self.depreciate_stock()
        self.print_status()
        
        # 6. Restocking
        self.restock_inventory()

        if not self.is_bankrupt:
            print(f"End of month Cash Balance: £{self.cash:.2f}")

    # === Interaction Methods ===

    def manage_hiring(self):
        """Handle the player's decisions about hiring and removing florists before the month begins."""
        print("\nBefore the month starts, there are some owner actions for you to carry out.")
        print(f"Current number of florists: {len(self.staff)}")
        self.print_staff()

        # Hiring
        slots = config.MAX_FLORISTS - len(self.staff)
        if slots > 0:
            count = self._input_int(f"How many florists would you like to hire? (Max {slots}): ", 0, slots)
            for _ in range(count):
                self.hire_florist()

        # Firing
        excess = len(self.staff) - config.MIN_FLORISTS
        if excess > 0:
            count = self._input_int(f"How many florists would you like to remove? (Max {excess}): ", 0, excess)
            for _ in range(count):
                self.fire_florist()
        
        print("Current staff:")
        self.print_staff()

    def hire_florist(self):
        '''Add the florist to staff list'''
        while True:
            name = input("Please input florist name (one at a time): ").strip().title()
            if not any(f.name == name for f in self.staff) and name:
                break
            print("Invalid name or name already taken.")

        # Extension: Specialization
        spec = None
        if input(f"Does {name} have a specialty? (y/n): ").lower().startswith('y'):
            print("Which bouquet type do they specialise in?")
            opts = list(self.offerings.keys())
            for idx, b in enumerate(opts, 1):
                print(f"  {idx}: {b}")
            
            choice = self._input_int("Enter choice number: ", 1, len(opts))
            spec = opts[choice-1]
            print(f"{name} specializes in {spec}.")

        self.staff.append(Florist(name, spec))

    def fire_florist(self):
        '''Remove the florist from staff list'''
        print("Select florist to remove:")
        for idx, f in enumerate(self.staff, 1):
            print(f"  {idx}: {f.name}")
        choice = self._input_int("Enter number: ", 1, len(self.staff))
        removed = self.staff.pop(choice-1)
        print(f"{removed.name} has left.")

    def process_orders(self):
        """
        Ask the user how many of each bouquet they plan to sell this month. Check the plan against demand, stock and available labour hours. If everything is acceptable, update the stock and return the order data.
        """
        print("\nHow much of each bouquet would you like to sell?")
        
        while True:
            cart = {}
            # Collect input per bouquet
            for name, bouquet in self.offerings.items():
                while True:
                    qty = self._input_int(f"{name}: ", 0)
                    if qty <= bouquet.demand:
                        cart[name] = qty
                        break
                    print(f"This exceeds demand ({bouquet.demand}). Try again.")

            # Global validation (Stock & Labor)
            if self.validate_resources(cart):
                print("Month in progress.")
                self.deduct_stock(cart)
                return cart
            else:
                print("This exceeds the supplies, and labour constraints.")
                print("Please enter your desired sales again.")

    def validate_resources(self, cart):
        """Checks if we have enough flowers and man-hours."""
        # 1. Check Stock
        needed = {k: 0 for k in config.MAX_STOCK} # needed = {'roses':0, 'daisies':0, 'greenery':0}
        for name, qty in cart.items():
            for ing, count in self.offerings[name].recipe.items():
                needed[ing] += count * qty
        for k, v in needed.items():
            if v > self.stock[k]: return False

        # 2. Check Labor
        labor_pool = [config.HOURS_PER_MONTH * 60 for _ in self.staff]# A list of all available minutes for each florist

        # Match bouquets to specialists first to optimize time
        for name, qty in cart.items():
            if qty == 0: continue
            
            base_time = self.offerings[name].prep_time
            remaining_qty = qty
            
            # Separate into specialists for this bouquet and others
            specialist_indices = [i for i, f in enumerate(self.staff) if f.specialty == name]
            other_indices = [i for i, f in enumerate(self.staff) if f.specialty != name]
            
            # Specialists first
            for i in specialist_indices + other_indices:
                if remaining_qty <= 0: break # Check first if met demand
                
                time_per_unit = self.staff[i].calculate_prep_time(name, base_time)
                
                can_make = labor_pool[i] // time_per_unit
                made = min(remaining_qty, can_make)
                
                labor_pool[i] -= made * time_per_unit
                remaining_qty -= made
            
            if remaining_qty > 0:
                return False # Not enough labor

        return True

    def deduct_stock(self, cart):
        '''Subtract flower for sold bouquets.'''
        for name, qty in cart.items():
            for ing, count in self.offerings[name].recipe.items():
                self.stock[ing] -= count * qty

    # === Financial & Stock Methods ===

    def pay_wages(self):
        """Calculate wages for all florists and deduct from cash balance."""
        cost = len(self.staff) * config.HOURS_PER_MONTH * config.HOURLY_WAGE
        self.cash -= cost
        print(f"Employee costs: £ {cost:.2f}")

    def pay_storage_costs(self):
        '''Calculate costs for stock and deduct the cash balance.'''
        cost = sum(self.stock[k] * config.STOCK_COST[k] for k in self.stock)
        self.cash -= cost
        print(f"Greenhouse costs: £ {cost:.2f}")

    def depreciate_stock(self):
        '''Apply depreciation rates to the inventory'''
        for k in self.stock:
            loss = math.ceil(self.stock[k] * config.DEPRECIATION_RATE[k])
            self.stock[k] = max(0, self.stock[k] - loss)

    def restock_inventory(self):
        '''Updates stock to maximum capacity, deducts cost, and checks if bankrupt.'''
        print("\nThe greenhouse has spare capacity and needs to be restocked...")
        total_cost = 0
        suppliers = list(config.SUPPLIERS.keys())

        for item, max_cap in config.MAX_STOCK.items():
            needed = max_cap - self.stock[item]
            if needed <= 0: continue

            # Build prompt
            options = " or ".join([f"{s} ({i})" for i, s in enumerate(suppliers)])
            print(f"Do you want to purchase {item} from {options}?")
            
            choice_idx = -1
            while True:
                print("Press (i) if you would like to see price information from either supplier.")
                val = input("Input: ").strip().lower()
                if val == 'i':
                    print(f"--- {item.capitalize()} Prices ---")
                    for s in suppliers:
                        print(f"{s}: £{config.SUPPLIERS[s][item]:.2f}")
                    continue
                
                if val.isdigit() and 0 <= int(val) < len(suppliers):
                    choice_idx = int(val)
                    break
                print("Invalid selection.")

            vendor = suppliers[choice_idx]
            cost = needed * config.SUPPLIERS[vendor][item]
            self.cash -= cost
            total_cost += cost
            self.stock[item] = max_cap
            
            if self.check_insolvency(): return

        print(f"+ Flower restock costs: £{total_cost:.2f}")

    def print_status(self):
        '''Display staff list and greenhouse inventory.'''
        print("\nCurrent shop status:")
        print("Current staff:")
        self.print_staff()
        print("Greenhouse quantity:")
        for k, v in self.stock.items():
            print(f"  {k.capitalize()}: {v:.1f}")

    def print_staff(self):
        '''Display staff list.'''
        names = [str(f) for f in self.staff] if self.staff else ["None"]
        print(f"  {', '.join(names)}")

    def check_insolvency(self):
        '''Check whether cash balance is below zero. If so, set is_bankrupt = True and return True.'''
        if self.cash < 0:
            print(f"\n!!! BANKRUPTCY !!! Cash is £{self.cash:.2f}")
            self.is_bankrupt = True
            return True
        return False

    def _input_int(self, prompt, min_val=None, max_val=None):
        """Helper for integer input with range checking. It keeps asking until the input is a valid number."""
        while True:
            try:
                val = int(input(prompt))
                if (min_val is not None and val < min_val) or (max_val is not None and val > max_val):
                    if min_val is not None and max_val is not None:
                        print(f"Input must be between {min_val} and {max_val}.")
                    elif min_val is not None:
                        print(f"Input must be at least {min_val}.")
                    else:
                        print(f"Input must be at most {max_val}.")
                    continue
                return val
            except ValueError:
                print("Please enter a valid number.")
