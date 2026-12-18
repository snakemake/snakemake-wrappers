__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
input_fasta = snakemake.input.get("fasta", None)
assert input_biom, "[frogs/normalisation] You must provide 'input.biom'."
assert input_fasta, "[frogs/normalisation] You must provide 'input.fasta'."

## Output
output_fasta = snakemake.output.get("fasta", "normalisation.fasta")
output_biom = snakemake.output.get("biom", "normalisation_abundance.biom")
output_html = snakemake.output.get("html", "normalisation.html")

## Parameters
params = ""

num_reads = snakemake.params.get("num_reads", None)
if num_reads:
    assert (
        isinstance(num_reads, int) and 0 < num_reads
    ), f"[frogs/normalisation] Invalid 'params.num_reads' {num_reads}, must be a positive integer."
    params += f" --num-reads {num_reads}"

sampling_by_min = snakemake.params.get("sampling_by_min", False)
if sampling_by_min:
    assert isinstance(
        sampling_by_min, bool
    ), f"[frogs/normalisation] Invalid 'params.sampling_by_min' {sampling_by_min}, must be a boolean."
    params += f" --sampling-by-min"

delete_samples = snakemake.params.get("delete_samples", False)
if delete_samples:
    assert isinstance(
        delete_samples, bool
    ), f"[frogs/normalisation] Invalid 'params.delete_samples' {delete_samples}, must be a boolean."
    params += f" --delete-samples"

assert (
    num_reads or sampling_by_min
), "[frogs/normalisation] 'params.num_reads' or 'params.sampling_by_min' must be provided."

# final command
cmd = "normalisation.py {params} --input-biom {input_biom} --input-fasta {input_fasta} --output-biom {output_biom} --output-fasta {output_fasta} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
