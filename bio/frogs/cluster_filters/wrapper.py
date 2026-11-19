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
input_contaminant = snakemake.input.get("contaminant", None)
input_replicate = snakemake.input.get("replicate", None)
assert input_fasta, "[frogs/cluster_filters] You must provide 'input.fasta'."
assert input_biom, "[frogs/cluster_filters] You must provide 'input.biom'."

## Output
output_fasta = snakemake.output.get("fasta", "cluster_filters.fasta")
output_biom = snakemake.output.get("biom", "cluster_filters_abundance.biom")
output_html = snakemake.output.get("html", "cluster_filters.html")
output_excluded = snakemake.output.get("excluded", "cluster_filters_excluded.tsv")

## Parameters
nb_biggest_clusters = snakemake.params.get("nb_biggest_clusters", None)
min_sample_presence = snakemake.params.get("min_sample_presence", None)
min_replicate_presence = snakemake.params.get("min_replicate_presence", None)
min_abundance = snakemake.params.get("min_abundance", None)

params_filter = ""
if nb_biggest_clusters:
    assert (
        isinstance(nb_biggest_clusters, int) and nb_biggest_clusters > 0
    ), f"[frogs/cluster_filters] Invalide 'params.nb_biggest_clusters' {nb_biggest_clusters},  must be a positive integer."
    params_filter += f" --nb-biggest-clusters {nb_biggest_clusters}"
if min_sample_presence:
    assert (
        isinstance(min_sample_presence, int) and min_sample_presence > 0
    ), f"[frogs/cluster_filters] Invalid 'params.min_sample_presence' {min_sample_presence}, must be a positive integer."
    params_filter += f" --min-sample-presence {min_sample_presence}"
if min_replicate_presence or input_replicate:
    assert (
        min_replicate_presence and input_replicate
    ), f"[frogs/cluster_filters] 'params.min_replicate_presence' and 'input.replicate' must be provided together."
    assert (
        isinstance(min_replicate_presence, float) and 0 < min_replicate_presence <= 1
    ), f"[frogs/cluster_filters] Invalid 'params.min_replicate_presence' {min_replicate_presence}, must be a float between 0 and 1."
    params_filter += f" --replicate-tsv {input_replicate} --min-replicate-presence {min_replicate_presence}"
if min_abundance:
    assert (
        (isinstance(min_abundance, float) and 0 < min_abundance <= 1) or (isinstance(min_abundance, int) and 1 < min_abundance)
    ), f"[frogs/cluster_filters] Invalid 'params.min_abundance' {min_abundance}, must be a float between 0 and 1 or a positive integer."
    params_filter += f" --min-abundance {min_abundance}"

# final command
cmd = "cluster_filters.py --nb-cpus {snakemake.threads} {params_filter} --input-biom {input_biom} --input-fasta {input_fasta} --output-biom {output_biom} --output-fasta {output_fasta} --html {output_html} --excluded {output_excluded} --log-file {snakemake.log[0]}"
if input_contaminant:
    cmd += f" --contaminant {input_contaminant}"

shell(cmd)
