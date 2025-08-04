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
reference = snakemake.input.get("reference", None)
assert input_fasta, "[frogs/taxonomic_affiliation] You must provide 'input.fasta'."
assert input_biom, "[frogs/taxonomic_affiliation] You must provide 'input.biom'."
assert reference, "[frogs/taxonomic_affiliation] You must provide 'input.reference'."

## Output
output_biom = snakemake.output.get("biom", "affiliation_abundance.biom")
output_html = snakemake.output.get("html", "taxonomic_affiliation.html")

## Parameters
params = ""

taxonomy_ranks = snakemake.params.get("taxonomy_ranks", None)
if taxonomy_ranks:
    assert isinstance(
        taxonomy_ranks, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.taxonomy_ranks' {taxonomy_ranks}, must be a non-empty string."
    params += f" --taxonomy-ranks {taxonomy_ranks}"

rdp = snakemake.params.get("rdp", False)
if rdp:
    assert isinstance(
        rdp, bool
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.rdp' {rdp}, must be a boolean."
    params += " --rdp"

taxonomy_tag = snakemake.params.get("taxonomy_tag", None)
tax_consensus_tag = snakemake.params.get("tax_consensus_tag", "blast_taxonomy")
if taxonomy_tag:
    assert (
        tax_consensus_tag != "blast_taxonomy" and tax_consensus_tag is not None
    ), f"[frogs/taxonomic_affiliation] 'params.taxonomy_tag' {taxonomy_tag} and 'params.tax_consensus_tag' {tax_consensus_tag} cannot be used together."
    assert isinstance(
        taxonomy_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.taxonomy_tag' {taxonomy_tag}, must be a non-empty string."
    params += f" --taxonomy-tag {taxonomy_tag}"

if tax_consensus_tag and tax_consensus_tag != "blast_taxonomy":
    assert isinstance(
        tax_consensus_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.tax_consensus_tag' {tax_consensus_tag}, must be a non-empty string."
    params += f" --tax-consensus-tag {tax_consensus_tag}"

multiple_tag = snakemake.params.get("multiple_tag", None)
if multiple_tag:
    assert isinstance(
        multiple_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.multiple_tag' {multiple_tag}, must be a non-empty string."
    params += f" --multiple-tag {multiple_tag}"

bootstrap_tag = snakemake.params.get("bootstrap_tag", None)
if bootstrap_tag:
    assert isinstance(
        bootstrap_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.bootstrap_tag' {bootstrap_tag}, must be a non-empty string."
    params += f" --bootstrap-tag {bootstrap_tag}"

identity_tag = snakemake.params.get("identity_tag", None)
if identity_tag:
    assert isinstance(
        identity_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.identity_tag' {identity_tag}, must be a non-empty string."
    params += f" --identity-tag {identity_tag}"

coverage_tag = snakemake.params.get("coverage_tag", None)
if coverage_tag:
    assert isinstance(
        coverage_tag, str
    ), f"[frogs/taxonomic_affiliation] Invalid 'params.coverage_tag' {coverage_tag}, must be a non-empty string."
    params += f" --coverage-tag {coverage_tag}"

java_mem = snakemake.resources.get("mem_gb", 2)
if java_mem:
    assert (
        isinstance(java_mem, int) and java_mem > 0
    ), f"[frogs/taxonomic_affiliation] Invalid 'resources.mem_gb' {java_mem}, must be a positive integer."
    params += f" --java-mem {java_mem}"

# final command
cmd = "taxonomic_affiliation.py --nb-cpus {snakemake.threads} {params} --input-biom {input_biom} --input-fasta {input_fasta} --reference {reference} --output-biom {output_biom} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
