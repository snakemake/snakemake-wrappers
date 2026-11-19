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
assert input_fasta, "[frogs/affiliation_filters] You must provide 'input.fasta'."
assert input_biom, "[frogs/affiliation_filters] You must provide 'input.biom'."

## Output
output_fasta = snakemake.output.get("fasta", "affiliation-filtered.fasta")
output_biom = snakemake.output.get("biom", "affiliation-filtered.biom")
output_html = snakemake.output.get("html", "summary.html")
output_impacted = snakemake.output.get("impacted", "impacted_clusters.tsv")
output_impacted_multihit = snakemake.output.get(
    "impacted_multihit", "impacted_clusters_multihit.tsv"
)

## Parameters
# Filters an abundance biom file on affiliations metrics
params_multihit = ""

taxonomy_ranks = snakemake.params.get("taxonomy_ranks", None)
if taxonomy_ranks:
    assert isinstance(
        taxonomy_ranks, str
    ), f"[frogs/affiliation_filters] Invalid 'params.taxonomy_ranks' {taxonomy_ranks}, must be a non-empty string."
    params_multihit += f" --taxonomy-ranks {taxonomy_ranks}"

taxonomy_tag = snakemake.params.get("taxonomy_tag", None)
tax_consensus_tag = snakemake.params.get("tax_consensus_tag", "blast_taxonomy")
if taxonomy_tag:
    assert (
        tax_consensus_tag != "blast_taxonomy" and tax_consensus_tag is not None
    ), f"[frogs/affiliation_filters] 'params.taxonomy_tag' {taxonomy_tag} and 'params.tax_consensus_tag' {tax_consensus_tag} cannot be used together."
    assert isinstance(
        taxonomy_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.taxonomy_tag' {taxonomy_tag}, must be a non-empty string."
    params_multihit += f" --taxonomy-tag {taxonomy_tag}"

if tax_consensus_tag and tax_consensus_tag != "blast_taxonomy":
    assert isinstance(
        tax_consensus_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.tax_consensus_tag' {tax_consensus_tag}, must be a non-empty string."
    params_multihit += f" --tax-consensus-tag {tax_consensus_tag}"

multiple_tag = snakemake.params.get("multiple_tag", None)
if multiple_tag:
    assert isinstance(
        multiple_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.multiple_tag' {multiple_tag}, must be a non-empty string."
    params_multihit += f" --multiple-tag {multiple_tag}"

bootstrap_tag = snakemake.params.get("bootstrap_tag", None)
if bootstrap_tag:
    assert isinstance(
        bootstrap_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.bootstrap_tag' {bootstrap_tag}, must be a non-empty string."
    params_multihit += f" --bootstrap-tag {bootstrap_tag}"

identity_tag = snakemake.params.get("identity_tag", None)
if identity_tag:
    assert isinstance(
        identity_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.identity_tag' {identity_tag}, must be a non-empty string."
    params_multihit += f" --identity-tag {identity_tag}"

coverage_tag = snakemake.params.get("coverage_tag", None)
if coverage_tag:
    assert isinstance(
        coverage_tag, str
    ), f"[frogs/affiliation_filters] Invalid 'params.coverage_tag' {coverage_tag}, must be a non-empty string."
    params_multihit += f" --coverage-tag {coverage_tag}"

# Filters behavior:

mask = snakemake.params.get("mask", False)
delete = snakemake.params.get("delete", False)

assert not (
    mask and delete
), "[frogs/affiliation_filters] 'params.mask' and 'params.delete' cannot be used together."
if mask:
    params_behavior = " --mask"
elif delete:
    params_behavior = " --delete"
else:
    params_behavior = ""

# Filters
params_filters = ""

ignore_blast_taxa = snakemake.params.get("ignore_blast_taxa", None)
if ignore_blast_taxa:
    assert isinstance(
        ignore_blast_taxa, str
    ), f"[frogs/affiliation_filters] Invalid 'params.ignore_blast_taxa' {ignore_blast_taxa}, must be a space-separated list of taxa in a string."
    params_filters += f" --ignore-blast-taxa {ignore_blast_taxa}"

keep_blast_taxa = snakemake.params.get("keep_blast_taxa", None)
if keep_blast_taxa:
    assert isinstance(
        keep_blast_taxa, str
    ), f"[frogs/affiliation_filters] Invalid 'params.keep_blast_taxa' {keep_blast_taxa}, must be a space-separated list of taxa in a string."
    params_filters += f" --keep-blast-taxa {keep_blast_taxa}"

min_rdp_bootstrap = snakemake.params.get("min_rdp_bootstrap", None)
if min_rdp_bootstrap:
    assert (
        isinstance(min_rdp_bootstrap, str)
        and min_rdp_bootstrap != ""
        and len(min_rdp_bootstrap.split(":")) == 2
        and isinstance(min_rdp_bootstrap.split(":")[0], str)
        and min_rdp_bootstrap.split(":")[0] != ""
        and isinstance(min_rdp_bootstrap.split(":")[1], str)
        and 0 < float(min_rdp_bootstrap.split(":")[1]) < 1
    ), f"[frogs/affiliation_filters] Invalid 'params.min_rdp_bootstrap' {min_rdp_bootstrap}, must be a string like 'TAXONOMIC_LEVEL:MIN_BOOTSTRAP'."
    params_filters += f" --min-rdp-bootstrap {min_rdp_bootstrap}"

min_blast_identity = snakemake.params.get("min_blast_identity", None)
if min_blast_identity:
    assert isinstance(
        min_blast_identity, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.min_blast_identity' {min_blast_identity}, must be a number between 0 and 100."
    assert (
        0 <= min_blast_identity <= 100
    ), f"[frogs/affiliation_filters] 'params.min_blast_identity' {min_blast_identity}, must be a percentage between 0 and 100"
    params_filters += f" --min-blast-identity {min_blast_identity}"

min_blast_coverage = snakemake.params.get("min_blast_coverage", None)
if min_blast_coverage:
    assert isinstance(
        min_blast_coverage, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.min_blast_coverage' {min_blast_coverage}, must be a number between 0 and 100."
    assert (
        0 <= min_blast_coverage <= 100
    ), f"[frogs/affiliation_filters] 'params.min_blast_coverage' {min_blast_coverage}, must be a percentage between 0 and 100"
    params_filters += f" --min-blast-coverage {min_blast_coverage}"

min_blast_subject_coverage = snakemake.params.get("min_blast_subject_coverage", None)
if min_blast_subject_coverage:
    assert isinstance(
        min_blast_subject_coverage, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.min_blast_subject_coverage' {min_blast_subject_coverage}, must be a number."
    assert (
        0 <= min_blast_subject_coverage <= 100
    ), f"[frogs/affiliation_filters] 'params.min_blast_subject_coverage' {min_blast_subject_coverage}, must be a percentage between 0 and 100"
    params_filters += f" --min-blast-subject-coverage {min_blast_subject_coverage}"

max_blast_subject_coverage = snakemake.params.get("max_blast_subject_coverage", None)
if max_blast_subject_coverage:
    assert isinstance(
        max_blast_subject_coverage, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.max_blast_subject_coverage' {max_blast_subject_coverage}, must be a number."
    assert (
        0 <= max_blast_subject_coverage <= 100
    ), f"[frogs/affiliation_filters] 'params.max_blast_subject_coverage' {max_blast_subject_coverage}, must be a percentage between 0 and 100"
    params_filters += f" --max-blast-subject-coverage {max_blast_subject_coverage}"

max_blast_evalue = snakemake.params.get("max_blast_evalue", None)
if max_blast_evalue:
    assert isinstance(
        max_blast_evalue, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.max_blast_evalue' {max_blast_evalue}, must be a number e-value 0 and 1."
    assert (
        0 <= max_blast_evalue <= 1
    ), f"[frogs/affiliation_filters] 'params.max_blast_evalue' {max_blast_evalue}, must be a number between 0 and 1"
    params_filters += f" --max-blast-evalue {max_blast_evalue}"

min_blast_length = snakemake.params.get("min_blast_length", None)
if min_blast_length:
    assert isinstance(
        min_blast_length, (int, float)
    ), f"[frogs/affiliation_filters] Invalid 'params.min_blast_length' {min_blast_length}, must be a number."
    assert (
        0 <= min_blast_length
    ), f"[frogs/affiliation_filters] 'params.min_blast_length' {min_blast_length}, must be a positive lenght"
    params_filters += f" --min-blast-length {min_blast_length}"

# final command
cmd = "affiliation_filters.py {params_multihit} {params_behavior} {params_filters} --input-biom {input_biom} --input-fasta {input_fasta} --output-biom {output_biom} --output-fasta {output_fasta} --html {output_html} --impacted {output_impacted} --impacted-multihit {output_impacted_multihit} --log-file {snakemake.log[0]}"

shell(cmd)
