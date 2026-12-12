"""The two check scripts share their profile and story parsing by copy.

Skills install one at a time, so neither script can import the other. This
test keeps the copied block identical, and runs both copies on the same
fixtures as a second line of defence.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import FEATURE_MAP_CHECK, PROOF_CHECK, RepoCase, load_module  # noqa: E402

START = "# ---------------------------------------------------------------- shared helpers"
END = "# ------------------------------------------------------------ end shared helpers"


def shared_block(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    return text[text.index(START):text.index(END)]


class Parity(RepoCase):
    def test_SharedHelpers_InBothScripts_AreIdentical(self):
        self.assertEqual(shared_block(PROOF_CHECK), shared_block(FEATURE_MAP_CHECK))

    def test_Baseline_SameProfile_SameCoverageInBothScripts(self):
        proof = load_module(PROOF_CHECK, "proof_check_parity")
        fmap = load_module(FEATURE_MAP_CHECK, "feature_map_check_parity")
        self.repo.profile(since="shop/02-04, pairing/0007", exempt="shop/02-06")
        self.repo.story(sid="02-03")
        self.repo.story(sid="02-04")
        self.repo.story(sid="02-06")
        self.repo.story(slug="billing", sid="01-01")
        self.repo.slice(num="0006")
        self.repo.slice(num="0007")
        seen = []
        for mod in (proof, fmap):
            profile = mod.load_profile(self.repo.root)
            since, exempt = mod.parse_baseline(profile)
            seen.append([(s.ref, s.status, mod.is_covered(since, exempt, s.slug, s.sid))
                         for s in mod.find_stories(self.repo.root, profile)])
        self.assertEqual(seen[0], seen[1])
        self.assertEqual([ref for ref, _, covered in seen[0] if covered],
                         ["billing/01-01", "shop/02-04", "pairing/0007"])


if __name__ == "__main__":
    unittest.main()
