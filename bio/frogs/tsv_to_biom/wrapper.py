__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2025, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_tsv = snakemake.input.get("tsv", None)
input_multiaffi = snakemake.input.get("multiaffi", None)
assert input_tsv, "[frogs/tsv_to_biom] You must provide 'input.tsv'."

## Output
output_biom = snakemake.output.get("biom", "abundance.biom")
output_fasta = snakemake.output.get("fasta", None)

# final command
cmd = "tsv_to_biom.py --input-tsv {input_tsv} --output-biom {output_biom} --log-file {snakemake.log[0]}"
if input_multiaffi:
    cmd += " --input-multi-affi {input_multiaffi}"
if output_fasta:
    cmd += " --output-fasta {output_fasta}"

shell(cmd)
