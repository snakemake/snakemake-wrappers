__author__ = "Alessandro Leone"
__copyright__ = "Copyright 2026, Alessandro Leone"
__email__ = "alessandro.leone@unito.it"
__license__ = "MIT"

import os
import shlex
from snakemake.shell import shell

db = snakemake.input.get("db")
assert db is not None, "Input -> db is a required input parameter"

fasta = snakemake.input.get("fasta")
assert fasta is not None, "Input -> fasta is a required input parameter"

out_db = snakemake.output.get("db")
assert out_db is not None, "Output -> db is a required output parameter"

expected_out = os.path.join(os.path.realpath(db), "library", "added")
actual_out = os.path.realpath(out_db)
assert (
    actual_out == expected_out
), f"Output -> db must be '{expected_out}', got '{actual_out}'"

fasta = [fasta] if isinstance(fasta, str) else list(fasta)
fasta_str = " ".join(shlex.quote(f) for f in fasta)

extra = snakemake.params.get("extra", "")
log = snakemake.log_fmt_shell(stdout=True, stderr=True)

shell(
    "k2 add-to-library"
    " --db {db:q}"
    " --file {fasta_str}"
    " --threads {snakemake.threads}"
    " {extra}"
    " {log}"
)
