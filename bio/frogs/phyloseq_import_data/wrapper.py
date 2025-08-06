__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2025, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell
from Bio import SeqIO

## Input
input_biom = snakemake.input.get("biom", None)
input_metadata = snakemake.input.get("metadata", None)
input_tree = snakemake.input.get("tree", None)
assert input_biom, "[frogs/phyloseq_import_data] You must provide 'input.biom'."
assert input_metadata, "[frogs/phyloseq_import_data] You must provide 'input.metadata'."

## Output
output_rdata = snakemake.output.get("rdata", "asv_data.Rdata")
output_html = snakemake.output.get("html", "phyloseq_import_summary.html")

## Parameters
params = ""

normalisation = snakemake.params.get("normalisation", False)
if normalisation:
    assert isinstance(
        normalisation, bool
    ), f"[frogs/phyloseq_import_data] Invalid 'params.normalisation' {normalisation}, must be a boolean."
    params += f" --normalisation"

ranks = snakemake.params.get("ranks", None)
if ranks:
    assert isinstance(
        ranks, str
    ), f"[frogs/phyloseq_import_data] Invalid 'params.ranks' {ranks}, must string where each rank is separated by one space. "
    params += f" --ranks {ranks}"

# final command
cmd = "phyloseq_import_data.py --biomfile {input_biom} --samplefile {input_metadata} --rdata {output_rdata} --html {output_html} --log-file {snakemake.log[0]}"
if input_tree:
    cmd += " --treefile {input_tree}"

shell(cmd)
