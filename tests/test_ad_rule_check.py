import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/ad-rule-check"


class AdRuleCheck(unittest.TestCase):
    def test_every_rule_has_a_failing_line_a_fix_and_three_policy_links(self):
        rules = re.split(r"\n## ", (HERE / "references/rules.md").read_text())[1:]
        self.assertEqual(len(rules), 11)
        for rule in rules:
            self.assertIn("- Fails: ", rule, rule)
            self.assertIn("- Fixed: ", rule, rule)
            links = re.findall(r"\]\((https://[^)]+)\)", rule)
            self.assertEqual(len(links), 3, rule)
            for link, host in zip(links, ["meta.com", "support.google.com", "ads.tiktok.com"]):
                self.assertIn(host, link)

    def test_skill_states_the_limits(self):
        skill = (HERE / "SKILL.md").read_text()
        for phrase in ("likely fine", "risky", "will likely be rejected", "only the platform decides", "not legal advice"):
            self.assertIn(phrase, skill.lower())
        self.assertLess(len(skill.splitlines()), 120)


if __name__ == "__main__":
    unittest.main()
