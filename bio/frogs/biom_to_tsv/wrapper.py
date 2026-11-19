__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_fasta = snakemake.input.get("fasta", None)
input_biom = snakemake.input.get("biom", None)
assert input_biom, "[frogs/biom_to_tsv] You must provide 'input.biom'."

## Output
output_tsv = snakemake.output.get("tsv", "abundance.tsv")
output_multiaffi = snakemake.output.get("multiaffi", "multihits.tsv")

# final command
cmd = "biom_to_tsv.py --input-biom {input_biom} --output-tsv {output_tsv} --output-multi-affi {output_multiaffi} --log-file {snakemake.log[0]}"
if input_fasta:
    cmd += " --input-fasta {input_fasta}"

header = snakemake.params.get("header", False)
if header:
    assert isinstance(
        header, bool
    ), f"[frogs/biom_to_tsv] Invalid 'params.header' {header}, must be a boolean."
    cmd += " --header"

shell(cmd)
