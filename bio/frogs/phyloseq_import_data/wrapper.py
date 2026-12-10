__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
input_metadata = snakemake.input.get("metadata", None)
input_tree = snakemake.input.get("tree", None)
assert input_biom, "[frogs/phyloseq_import_data] You must provide 'input.biom'."
assert input_metadata, "[frogs/phyloseq_import_data] You must provide 'input.metadata'."

## Output
output_rdata = snakemake.output.get("rdata", "phyloseq_asv.Rdata")
output_html = snakemake.output.get("html", "phyloseq_import_summary.nb.html")
assert output_html.endswith(
    ".nb.html"
), f"[frogs/phyloseq_import_data] 'output.html' {output_html} must end with `.nb.html`."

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
cmd = "phyloseq_import_data.py {params} --input-biom {input_biom} --sample-metadata-tsv {input_metadata} --output-phyloseq-rdata {output_rdata} --html {output_html} --log-file {snakemake.log[0]}"
if input_tree:
    cmd += " --tree-nwk {input_tree}"

shell(cmd)
