import unittest

from blocker_check import parse_rows, sort_items, observations


def row(id, severity="High", days="3", sla="2", status="Open", owner="DevOps"):
    return {
        "id": id,
        "title": "something",
        "category": "Test",
        "severity": severity,
        "owner": owner,
        "days_open": days,
        "sla_days": sla,
        "status": status,
    }


class ParseTest(unittest.TestCase):
    def test_resolved_items_are_left_out(self):
        items, warnings = parse_rows([row("A1", status="Resolved"), row("A2")])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], "A2")

    def test_overdue_only_when_days_are_more_than_sla(self):
        items, _ = parse_rows([row("A1", days="2", sla="2"), row("A2", days="3", sla="2")])
        self.assertFalse(items[0]["overdue"])
        self.assertTrue(items[1]["overdue"])

    def test_bad_number_gives_a_warning(self):
        items, warnings = parse_rows([row("A1", days="two")])
        self.assertEqual(items, [])
        self.assertEqual(len(warnings), 1)

    def test_blank_owner(self):
        items, _ = parse_rows([row("A1", owner="")])
        self.assertEqual(items[0]["owner"], "nobody yet")


class SortTest(unittest.TestCase):
    def test_overdue_first_then_severity(self):
        items, _ = parse_rows([
            row("LOW_OVER", severity="Low", days="9", sla="2"),
            row("HIGH_OK", severity="High", days="1", sla="5"),
            row("HIGH_OVER", severity="High", days="4", sla="2"),
        ])
        order = [i["id"] for i in sort_items(items)]
        self.assertEqual(order, ["HIGH_OVER", "LOW_OVER", "HIGH_OK"])


class ObservationTest(unittest.TestCase):
    def test_two_in_same_category_is_a_pattern(self):
        items, _ = parse_rows([row("A1"), row("A2")])
        notes = observations(items)
        self.assertEqual(len(notes), 1)
        self.assertTrue("Test has 2" in notes[0])

    def test_waiting_and_overdue_gets_a_note(self):
        items, _ = parse_rows([row("A1", status="Waiting", days="6", sla="5")])
        notes = observations(items)
        self.assertTrue("waiting" in notes[0])


if __name__ == "__main__":
    unittest.main()
