__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell
from Bio import SeqIO

## Input
input_fasta = snakemake.input.get("fasta", None)
input_biom = snakemake.input.get("biom", None)
assert input_fasta, "[frogs/tree] You must provide 'input.fasta'."
seq_count = sum(1 for _ in SeqIO.parse(input_fasta, "fasta"))
assert (
    seq_count < 10000
), f"[frogs/tree] FROGS Tree only works with less than 10000 sequences. Your input.fasta contains {seq_count} sequences."
assert input_biom, "[frogs/tree] You must provide 'input.biom'."

## Output
output_tree = snakemake.output.get("tree", "tree.nwk")
output_html = snakemake.output.get("html", "tree.html")

# final command
cmd = "tree.py --nb-cpus {snakemake.threads} --input-fasta {input_fasta} --input-biom {input_biom} --output-tree {output_tree} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
