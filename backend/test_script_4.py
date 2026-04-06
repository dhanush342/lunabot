import unittest
from backend.script_4 import BatteryManager

class TestBatteryManager(unittest.TestCase):
    def setUp(self):
        self.capacity = 100
        self.battery = BatteryManager(capacity=self.capacity)

    def test_initial_level(self):
        """Verify initial battery level is equal to capacity."""
        self.assertEqual(self.battery.get_level(), self.capacity)

    def test_charge_normal(self):
        """Verify battery charges correctly within capacity limits."""
        self.battery.drain(50)
        self.assertEqual(self.battery.get_level(), 50)
        self.battery.charge(30)
        self.assertEqual(self.battery.get_level(), 80)

    def test_charge_max_capacity(self):
        """Verify battery level is capped at maximum capacity when overcharged."""
        self.battery.drain(20)
        self.battery.charge(50)
        self.assertEqual(self.battery.get_level(), self.capacity)

    def test_charge_at_full_capacity(self):
        """Verify battery level remains at capacity when charged at full."""
        self.battery.charge(10)
        self.assertEqual(self.battery.get_level(), self.capacity)

if __name__ == '__main__':
    unittest.main()
