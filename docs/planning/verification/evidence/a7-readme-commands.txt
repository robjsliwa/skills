$ python3 docs/agents/checks/feature_map_check.py
checked 3 features, 2 stories covered, 0 failures
exit 0
$ python3 docs/agents/checks/proof_check.py
checked 4 stories, 2 covered, 0 not run rows, 0 failures
exit 0
$ python3 docs/agents/checks/proof_check.py stamp shop/02-01
stamped docs/planning/shop/proof/02-01.md: 6 files, 2 acceptance lines, commit eab5011+dirty, base eab5011
exit 0
$ python3 docs/agents/checks/feature_map_check.py touching cart.py
discount-code  docs/features/discount-code.md  (cart.py)
gift-note  docs/features/gift-note.md  (cart.py)
order-total  docs/features/order-total.md  (cart.py)
exit 0
$ check line from the profile
checked 3 features, 2 stories covered, 0 failures
FAIL 02-01: A1 has no observed value
FAIL 02-01: A2 has no observed value
checked 4 stories, 2 covered, 0 not run rows, 2 failures
exit 1
