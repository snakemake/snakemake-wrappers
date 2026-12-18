__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
assert input_biom, "[frogs/biom_to_stdBiom] You must provide 'input.biom'."

## Output
output_biom = snakemake.output.get("biom", "abundance.std.biom")
output_metadata = snakemake.output.get("metadata", "blast_informations.std.tsv")

# final command
cmd = "biom_to_stdBiom.py --input-biom {input_biom} --output-biom {output_biom} --output-metadata {output_metadata} --log-file {snakemake.log[0]}"

shell(cmd)
