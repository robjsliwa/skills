## Acceptance

- [ ] A story finished with `tdd` has a proof record with one row per acceptance line, and the check passes. (R9, R12)
- [ ] Every observed value in the record is copied from a saved output file, and the check fails when it is not found there or the file is missing. (R10, R13)
- [ ] A story marked done with no record, a line with no row, and a story with no acceptance lines are each reported by name. (R13)
- [ ] A row whose observed value differs from its expected value is reported. (R13)
- [ ] A check the agent could not do here reads `not run: <reason>`, with the step and expected result for a person, and the check accepts it. (R10)
- [ ] When observed differs from expected while the tests pass, `tdd` writes the missing test first, then fixes, then records again. (R12)
