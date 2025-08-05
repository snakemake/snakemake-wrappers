__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2025, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
assert input_biom, "[frogs/affiliation_stats] You must provide 'input.biom'."

## Output
output_html = snakemake.output.get("html", "affiliation_stats.html")

## Parameters

## Parameters
params = ""

taxonomy_ranks = snakemake.params.get("taxonomy_ranks", None)
if taxonomy_ranks:
    assert isinstance(
        taxonomy_ranks, str
    ), f"[frogs/affiliation_stats] Invalid 'params.taxonomy_ranks' {taxonomy_ranks}, must be a non-empty string."
    params += f" --taxonomy-ranks {taxonomy_ranks}"

rarefaction_ranks = snakemake.params.get("rarefaction_ranks", None)
if rarefaction_ranks:
    assert isinstance(
        rarefaction_ranks, str
    ), f"[frogs/affiliation_stats] Invalid 'params.rarefaction_ranks' {rarefaction_ranks}, must be a non-empty string."
    params += f" --rarefaction-ranks {rarefaction_ranks}"


taxonomy_tag = snakemake.params.get("taxonomy_tag", None)
tax_consensus_tag = snakemake.params.get("tax_consensus_tag", "blast_taxonomy")
if taxonomy_tag:
    assert (
        tax_consensus_tag != "blast_taxonomy" and tax_consensus_tag is not None
    ), f"[frogs/affiliation_stats] 'params.taxonomy_tag' {taxonomy_tag} and 'params.tax_consensus_tag' {tax_consensus_tag} cannot be used together."
    assert isinstance(
        taxonomy_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.taxonomy_tag' {taxonomy_tag}, must be a non-empty string."
    params += f" --taxonomy-tag {taxonomy_tag}"

if tax_consensus_tag:
    assert isinstance(
        tax_consensus_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.tax_consensus_tag' {tax_consensus_tag}, must be a non-empty string."
    params += f" --tax-consensus-tag {tax_consensus_tag}"

multiple_tag = snakemake.params.get("multiple_tag", None)
if multiple_tag:
    assert isinstance(
        multiple_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.multiple_tag' {multiple_tag}, must be a non-empty string."
    params += f" --multiple-tag {multiple_tag}"

bootstrap_tag = snakemake.params.get("bootstrap_tag", None)
if bootstrap_tag:
    assert isinstance(
        bootstrap_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.bootstrap_tag' {bootstrap_tag}, must be a non-empty string."
    params += f" --bootstrap-tag {bootstrap_tag}"

identity_tag = snakemake.params.get("identity_tag", None)
if identity_tag:
    assert isinstance(
        identity_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.identity_tag' {identity_tag}, must be a non-empty string."
    params += f" --identity-tag {identity_tag}"

coverage_tag = snakemake.params.get("coverage_tag", None)
if coverage_tag:
    assert isinstance(
        coverage_tag, str
    ), f"[frogs/affiliation_stats] Invalid 'params.coverage_tag' {coverage_tag}, must be a non-empty string."
    params += f" --coverage-tag {coverage_tag}"

if not taxonomy_tag and tax_consensus_tag == "blast_taxonomy" and not multiple_tag:
    params += f" --multiple-tag blast_affiliations "

# final command
cmd = "affiliation_stats.py {params} --input-biom {input_biom} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
