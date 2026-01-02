"""Tests for locations data (Step 2)."""

import pytest

from locations import LOCATIONS, get_location
from models import Location


class TestLocationsData:
    """2.1 All locations defined tests."""

    def test_locations_is_list(self):
        """LOCATIONS should be a list."""
        assert isinstance(LOCATIONS, list)

    def test_locations_count(self):
        """LOCATIONS should contain 28 locations (from RULES.md, excluding incomplete Dublin Anime Meetup)."""
        assert len(LOCATIONS) == 28

    def test_all_locations_are_location_type(self):
        """Each item in LOCATIONS should be a Location instance."""
        for loc in LOCATIONS:
            assert isinstance(loc, Location)

    def test_each_location_has_seven_roles(self):
        """Each location should have exactly 7 roles."""
        for loc in LOCATIONS:
            assert len(loc.roles) == 7, f"{loc.name} has {len(loc.roles)} roles, expected 7"

    def test_each_location_has_name(self):
        """Each location should have a non-empty name."""
        for loc in LOCATIONS:
            assert loc.name
            assert isinstance(loc.name, str)

    def test_each_role_is_string(self):
        """Each role should be a non-empty string."""
        for loc in LOCATIONS:
            for role in loc.roles:
                assert role
                assert isinstance(role, str)

    def test_no_duplicate_location_names(self):
        """Location names should be unique."""
        names = [loc.name for loc in LOCATIONS]
        assert len(names) == len(set(names))

    def test_specific_locations_exist(self):
        """Key locations from the game should exist."""
        location_names = {loc.name for loc in LOCATIONS}
        expected = {
            "Airplane",
            "Bank",
            "Beach",
            "Casino",
            "Hospital",
            "Hotel",
            "Restaurant",
            "School",
            "Submarine",
            "Space Station",
        }
        for name in expected:
            assert name in location_names, f"Missing location: {name}"

    def test_airplane_has_correct_roles(self):
        """Airplane should have specific roles from RULES.md."""
        airplane = next((loc for loc in LOCATIONS if loc.name == "Airplane"), None)
        assert airplane is not None
        expected_roles = {
            "First Class Passenger",
            "Air Marshall",
            "Mechanic",
            "Air Hostess",
            "Co-Pilot",
            "Captain",
            "Economy Class Passenger",
        }
        assert set(airplane.roles) == expected_roles

    def test_bank_has_correct_roles(self):
        """Bank should have specific roles from RULES.md."""
        bank = next((loc for loc in LOCATIONS if loc.name == "Bank"), None)
        assert bank is not None
        expected_roles = {
            "Armored Car Driver",
            "Manager",
            "Consultant",
            "Robber",
            "Security Guard",
            "Teller",
            "Customer",
        }
        assert set(bank.roles) == expected_roles


class TestGetLocation:
    """2.2 Location lookup tests."""

    def test_get_location_returns_location(self):
        """get_location should return a Location instance."""
        loc = get_location("Bank")
        assert isinstance(loc, Location)

    def test_get_location_by_name(self):
        """get_location should find location by exact name."""
        loc = get_location("Hospital")
        assert loc.name == "Hospital"

    def test_get_location_has_roles(self):
        """Returned location should have roles."""
        loc = get_location("Casino")
        assert len(loc.roles) == 7

    def test_get_location_invalid_raises(self):
        """get_location should raise ValueError for unknown location."""
        with pytest.raises(ValueError):
            get_location("Nonexistent Location")

    def test_get_location_case_sensitive(self):
        """get_location should be case-sensitive."""
        with pytest.raises(ValueError):
            get_location("bank")  # lowercase should fail

    def test_get_location_all_locations_findable(self):
        """All locations in LOCATIONS should be findable via get_location."""
        for loc in LOCATIONS:
            found = get_location(loc.name)
            assert found.name == loc.name
            assert found.roles == loc.roles
