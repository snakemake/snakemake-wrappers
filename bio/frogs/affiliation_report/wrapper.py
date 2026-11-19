__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
assert input_biom, "[frogs/affiliation_report] You must provide 'input.biom'."

## Output
output_html = snakemake.output.get("html", "affiliation_report.html")

## Parameters
params = ""

taxonomic_ranks = snakemake.params.get("taxonomic_ranks", None)
if taxonomic_ranks:
    assert isinstance(
        taxonomic_ranks, str
    ), f"[frogs/affiliation_report] Invalid 'params.taxonomic_ranks' {taxonomic_ranks}, must be a non-empty string."
    params += f" --taxonomic-ranks {taxonomic_ranks}"

rarefaction_ranks = snakemake.params.get("rarefaction_ranks", None)
if rarefaction_ranks:
    assert isinstance(
        rarefaction_ranks, str
    ), f"[frogs/affiliation_report] Invalid 'params.rarefaction_ranks' {rarefaction_ranks}, must be a non-empty string."
    params += f" --rarefaction-ranks {rarefaction_ranks}"

taxonomy_tag = snakemake.params.get("taxonomy_tag", None)
tax_consensus_tag = snakemake.params.get("tax_consensus_tag", None)
assert not (
    taxonomy_tag and tax_consensus_tag
), f"[frogs/affiliation_report] 'params.taxonomy_tag' {taxonomy_tag} and 'params.tax_consensus_tag' {tax_consensus_tag} cannot be used together."
assert (
    taxonomy_tag or tax_consensus_tag
), f"[frogs/affiliation_report] The parameter 'params.taxonomy_tag' {taxonomy_tag} or the parameter 'params.tax_consensus_tag' {tax_consensus_tag} must be set."
if taxonomy_tag:
    assert isinstance(
        taxonomy_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.taxonomy_tag' {taxonomy_tag}, must be a non-empty string."
    params += f" --taxonomy-tag {taxonomy_tag}"

multiple_tag = snakemake.params.get("multiple_tag", None)
if tax_consensus_tag or multiple_tag:
    assert (
        tax_consensus_tag and multiple_tag
    ), f"[frogs/affiliation_report] 'params.tax_consensus_tag' {tax_consensus_tag} and 'params.multiple_tag' {multiple_tag} must be used jointly."
    assert isinstance(
        tax_consensus_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.tax_consensus_tag' {tax_consensus_tag}, must be a non-empty string."
    assert isinstance(
        multiple_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.multiple_tag' {multiple_tag}, must be a non-empty string."
    params += f" --tax-consensus-tag {tax_consensus_tag} --multiple-tag {multiple_tag}"

bootstrap_tag = snakemake.params.get("bootstrap_tag", None)
if bootstrap_tag:
    assert isinstance(
        bootstrap_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.bootstrap_tag' {bootstrap_tag}, must be a non-empty string."
    params += f" --bootstrap-tag {bootstrap_tag}"

identity_tag = snakemake.params.get("identity_tag", None)
coverage_tag = snakemake.params.get("coverage_tag", None)
if identity_tag or coverage_tag:
    assert (
        identity_tag and coverage_tag
    ), f"[frogs/affiliation_report] 'params.identity_tag' {identity_tag} and 'params.coverage_tag' {coverage_tag} must be set together."
    assert isinstance(
        identity_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.identity_tag' {identity_tag}, must be a non-empty string."
    assert isinstance(
        coverage_tag, str
    ), f"[frogs/affiliation_report] Invalid 'params.coverage_tag' {coverage_tag}, must be a non-empty string."
    params += f" --identity-tag {identity_tag} --coverage-tag {coverage_tag}"

# final command
cmd = "affiliation_report.py {params} --input-biom {input_biom} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
