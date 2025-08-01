__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2025, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_fasta = snakemake.input.get("fasta", None)
input_biom = snakemake.input.get("biom", None)
assert input_fasta, "[frogs/remove_chimera] You must provide 'input.fasta'."
assert input_biom, "[frogs/remove_chimera] You must provide 'input.biom'."

## Output
output_fasta = snakemake.output.get("fasta", "remove_chimera.fasta")
output_biom = snakemake.output.get("biom", "remove_chimera_abundance.biom")
output_html = snakemake.output.get("html", "remove_chimera.html")

# final command
cmd = "remove_chimera.py --nb-cpus {snakemake.threads} --input-fasta {input_fasta} --input-biom {input_biom} --output-fasta {output_fasta} --output-biom {output_biom} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
