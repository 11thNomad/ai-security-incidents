"""The validator and the command line of the study.

`SPEC.md` is the source of truth for everything here. This package holds only
what the build steps done so far have built. Step E2 built the validator's
frame: the `validate` and `planted` commands, the checks every data file must
pass, and the checks on a register's file. Step E3 built the formats of a
count file and of the fetch log, and the checks on them.

No model takes part in a check. No module here imports a module that opens
network connections, and CK-48 refuses one that does.

Written by an AI builder session (Claude) in step E2, and in step E3.
"""
