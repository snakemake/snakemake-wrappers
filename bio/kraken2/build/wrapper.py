__author__ = "Alessandro Leone"
__copyright__ = "Copyright 2026, Alessandro Leone"
__email__ = "alessandro.leone@unito.it"
__license__ = "MIT"

import os
from snakemake.shell import shell

extra = snakemake.params.get("extra", "")
log = snakemake.log_fmt_shell(stdout=True, stderr=True)

db = snakemake.input.get("db")
assert db is not None, "Input -> db is a required input parameter"

assert snakemake.output.get("hash") is not None, "Output -> hash is required"
assert snakemake.output.get("opts") is not None, "Output -> opts is required"
assert snakemake.output.get("taxo") is not None, "Output -> taxo is required"

db_dir = os.path.realpath(db)
for key in ("hash", "opts", "taxo"):
    out_path = snakemake.output[key]
    expected_name = f"{key}.k2d"
    assert (
        os.path.basename(out_path) == expected_name
    ), f"Output -> {key} must be named '{expected_name}', got '{os.path.basename(out_path)}'"
    out_dir = os.path.dirname(os.path.realpath(out_path))
    assert out_dir == db_dir, (
        f"Output -> {key} must be in the same directory as the input database "
        f"({db_dir}), but it is in {out_dir}"
    )

shell("k2 build --threads {snakemake.threads} --db {db:q} {extra} {log}")
