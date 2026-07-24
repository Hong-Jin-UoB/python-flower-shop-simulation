"""Tests for the flower shop simulation."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import config
import main
from florist import Florist
from flowershop import FlowerShop


class SimulationInputTests(unittest.TestCase):
    def test_negative_months_use_default_duration(self):
        shop = FlowerShop()

        with (
            patch("builtins.input", return_value="-2"),
            patch.object(shop, "run_month") as run_month,
            redirect_stdout(io.StringIO()),
        ):
            shop.start()

        self.assertEqual(run_month.call_count, config.DEFAULT_MONTHS)

    def test_minimum_only_validation_has_clear_feedback(self):
        shop = FlowerShop()
        output = io.StringIO()

        with (
            patch("builtins.input", side_effect=["-1", "0"]),
            redirect_stdout(output),
        ):
            result = shop._input_int("Quantity: ", min_val=0)

        self.assertEqual(result, 0)
        self.assertEqual(output.getvalue(), "Input must be at least 0.\n")


class MainEntryPointTests(unittest.TestCase):
    def test_unexpected_errors_are_not_suppressed(self):
        with patch.object(main.FlowerShop, "start", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                main.main()


class StaffDisplayTests(unittest.TestCase):
    def test_staff_display_does_not_show_python_list_syntax(self):
        shop = FlowerShop()
        shop.staff = [Florist("Alex", "Ferntastic")]

        output = io.StringIO()
        with redirect_stdout(output):
            shop.print_staff()

        self.assertEqual(output.getvalue(), "  Alex (Specialty: Ferntastic)\n")


class FloristTests(unittest.TestCase):
    def test_specialty_halves_preparation_time(self):
        florist = Florist("Alex", "Ferntastic")

        self.assertEqual(florist.calculate_prep_time("Ferntastic", 20), 10)
        self.assertEqual(
            florist.calculate_prep_time("Be-Leaf in Yourself", 30), 30
        )


class InventoryTests(unittest.TestCase):
    def test_deduct_stock_uses_bouquet_recipes(self):
        shop = FlowerShop()

        shop.deduct_stock({"Ferntastic": 2, "Be-Leaf in Yourself": 1})

        self.assertEqual(
            shop.stock,
            {"roses": 199, "daisies": 243, "greenery": 390},
        )

    def test_depreciation_rounds_loss_up(self):
        shop = FlowerShop()

        shop.depreciate_stock()

        self.assertEqual(
            shop.stock,
            {"roses": 120, "daisies": 212, "greenery": 380},
        )


class ResourceValidationTests(unittest.TestCase):
    def setUp(self):
        self.shop = FlowerShop()
        self.shop.staff = [Florist("Alex")]

    def test_feasible_order_is_accepted(self):
        self.assertTrue(self.shop.validate_resources({"Ferntastic": 10}))

    def test_order_exceeding_stock_is_rejected(self):
        self.assertFalse(self.shop.validate_resources({"Ferntastic": 101}))


class FinancialTests(unittest.TestCase):
    def test_wages_are_deducted_from_cash(self):
        shop = FlowerShop()
        shop.staff = [Florist("Alex"), Florist("Sam")]
        expected_cost = 2 * config.HOURS_PER_MONTH * config.HOURLY_WAGE

        with redirect_stdout(io.StringIO()):
            shop.pay_wages()

        self.assertEqual(shop.cash, config.STARTING_CASH - expected_cost)

    def test_storage_costs_are_deducted_from_cash(self):
        shop = FlowerShop()
        expected_cost = sum(
            shop.stock[item] * config.STOCK_COST[item] for item in shop.stock
        )

        with redirect_stdout(io.StringIO()):
            shop.pay_storage_costs()

        self.assertEqual(shop.cash, config.STARTING_CASH - expected_cost)

    def test_negative_cash_marks_shop_as_bankrupt(self):
        shop = FlowerShop()
        shop.cash = -0.01

        with redirect_stdout(io.StringIO()):
            result = shop.check_insolvency()

        self.assertTrue(result)
        self.assertTrue(shop.is_bankrupt)


if __name__ == "__main__":
    unittest.main()
