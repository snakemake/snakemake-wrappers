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
assert input_fasta, "[frogs/itsx] You must provide 'input.fasta'."
assert input_biom, "[frogs/itsx] You must provide 'input.biom'."

## Output
output_fasta = snakemake.output.get("fasta", "itsx.fasta")
output_biom = snakemake.output.get("biom", "itsx_abundance.biom")
output_removed_sequences = snakemake.output.get(
    "removed_sequences", "itsx_removed.fasta"
)
output_html = snakemake.output.get("html", "itsx.html")

## Parameters
params = ""

organism_groups = snakemake.params.get("organism_groups", None)
if organism_groups:
    assert isinstance(
        organism_groups, str
    ), f"[frogs/itsx] Invalide 'params.organism_groups' {organism_groups}, must be a non-empty string."
    params += f" --organism-groups {organism_groups}"

region = snakemake.params.get("region", None)
check_its_only = snakemake.params.get("check_its_only", False)

if region or check_its_only:
    assert not (
        region and check_its_only
    ), f"[frogs/itsx] 'params.region' {region} and 'params.check_its_only', cannot be used together."
    if region:
        assert region in [
            "ITS1",
            "ITS2",
        ], f"[frogs/itsx] 'params.region' {region}, must be 'ITS1' or 'ITS2'."
        params += f" --region {region}"
    elif check_its_only:
        assert isinstance(
            check_its_only, bool
        ), f"[frogs/itsx] 'params.check_its_only' {check_its_only}, must be a boolean."
        if check_its_only:
            params += " --check-its-only"

# final command
cmd = "itsx.py --nb-cpus {snakemake.threads} {params} --input-biom {input_biom} --input-fasta {input_fasta} --output-biom {output_biom} --output-fasta {output_fasta} --output-removed-sequences {output_removed_sequences} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
