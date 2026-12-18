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
reference = snakemake.input.get("reference", None)
assert input_fasta, "[frogs/affiliation_postprocess] You must provide 'input.fasta'."
assert input_biom, "[frogs/affiliation_postprocess] You must provide 'input.biom'."

## Output
output_biom = snakemake.output.get("biom", "affiliation_postprocess_abundance.biom")
output_compo = snakemake.output.get(
    "compo", "affiliation_postprocess_asv_composition.tsv"
)
output_fasta = snakemake.output.get("fasta", "affiliation_postprocess_ASV.fasta")

## Parameters
params = ""

identity = snakemake.params.get("identity", None)
if identity:
    assert (
        isinstance(identity, (int, float)) and 0 <= identity <= 100
    ), f"[frogs/affiliation_postprocess] 'params.identity' {identity}, must be a percentage between 0 and 100"
    params += f" --identity {identity}"

coverage = snakemake.params.get("coverage", None)
if coverage:
    assert (
        isinstance(coverage, (int, float)) and 0 <= coverage <= 100
    ), f"[frogs/affiliation_postprocess] 'params.coverage' {coverage}, must be a percentage between 0 and 100"
    params += f" --coverage {coverage}"

taxon_ignored = snakemake.params.get("taxon_ignored", None)
if taxon_ignored:
    assert isinstance(
        taxon_ignored, str
    ), f"[frogs/affiliation_postprocess] 'params.taxon_ignored' {taxon_ignored}, must be a string space-separated taxon list"
    params += f" --taxon-ignored {taxon_ignored}"

# final command
cmd = "affiliation_postprocess.py {params} --input-biom {input_biom} --input-fasta {input_fasta} --output-biom {output_biom} --output-compo {output_compo} --output-fasta {output_fasta} --log-file {snakemake.log[0]}"
if reference:
    cmd += f" --reference {reference}"

shell(cmd)
