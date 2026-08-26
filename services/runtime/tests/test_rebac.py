"""ReBAC ethical wall tests — TDD Red then Green.

These tests encode the requirement that ethical wall groups are enforced:
users outside the wall group cannot access the matter's data.
"""

import pytest


class TestEthicalWallDeny:
    def test_wall_deny_user_outside_group(self):
        """User not in wall group EW-7 → deny access to matter M-2026-0412."""
        from src.policy.rebac import ReBAC

        rebac = ReBAC()
        rebac.add_relation("associate.ew7", "member", "wall:EW-7")
        rebac.add_relation("matter:M-2026-0412", "protected_by", "wall:EW-7")

        assert rebac.check("associate.other", "access", "matter:M-2026-0412") is False

    def test_wall_allow_user_in_group(self):
        """User in wall group EW-7 → allow access to matter M-2026-0412."""
        from src.policy.rebac import ReBAC

        rebac = ReBAC()
        rebac.add_relation("associate.ew7", "member", "wall:EW-7")
        rebac.add_relation("matter:M-2026-0412", "protected_by", "wall:EW-7")

        assert rebac.check("associate.ew7", "access", "matter:M-2026-0412") is True

    def test_wall_no_wall_group_allows_all(self):
        """Matter without a wall group → allow any user."""
        from src.policy.rebac import ReBAC

        rebac = ReBAC()

        assert rebac.check("anyone", "access", "matter:M-2026-0099") is True

    def test_multiple_walls(self):
        """User in EW-7 but matter protected by EW-3 → deny."""
        from src.policy.rebac import ReBAC

        rebac = ReBAC()
        rebac.add_relation("associate.ew7", "member", "wall:EW-7")
        rebac.add_relation("matter:M-2026-0388", "protected_by", "wall:EW-3")

        assert rebac.check("associate.ew7", "access", "matter:M-2026-0388") is False
