__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
import re
from Bio.Data import IUPACData
from snakemake.shell import shell

## Input
input_archive = snakemake.input.get("archive", None)
input_R1 = snakemake.input.get("R1", [])
input_R2 = snakemake.input.get("R2", [])

assert (
    input_archive or input_R1
), "[frogs/reads_processing] You must provide either 'input.archive' or 'input.R1'."
assert not (
    input_archive and input_R1
), "[frogs/reads_processing] Provide only one of 'input.archive' or 'input.R1', not both."

## Output
output_biom = snakemake.output.get("biom", "reads_processing_abundance.biom")
output_fasta = snakemake.output.get("fasta", "sequences.fasta")
output_html = snakemake.output.get("html", "reads_processing.html")

## Parameters
sequencers = snakemake.params.get("sequencers", None)
assert sequencers in {
    "illumina",
    "longreads",
    "454",
}, f"[frogs/reads_processing] Invalid sequencers: {sequencers}. Must be one of 'illumina', 'longreads', or '454'."

# longreads and 454 are single-end: they accept only R1 files.
if sequencers in ("longreads", "454"):
    assert not input_R2, (
        f"[frogs/reads_processing] 'input.R2' is not supported for the '{sequencers}' "
        "sequencer, only 'input.archive' or 'input.R1' files are accepted."
    )

if input_R2:
    assert len(input_R1) == len(
        input_R2
    ), "[frogs/reads_processing] 'input.R1' and 'input.R2' must have same length."

sample_names = snakemake.params.get(
    "sample_names",
    [
        re.sub(r"(_R?[12])?\.f(ast)?q(\.gz)?$", "", os.path.basename(f))
        for f in input_R1
    ],
)
assert len(input_R1) == len(
    sample_names
), "[frogs/reads_processing] 'input.R1' and 'params.sample_names' must have same length."

merge_software = snakemake.params.get("merge_software", "vsearch")
assert merge_software in {
    "vsearch",
    "flash",
    "pear",
}, f"[frogs/reads_processing] Invalid merge_software: {merge_software}. Must be one of 'vsearch', 'flash' or 'pear'."

process = snakemake.params.get("process", "swarm")
if sequencers == "454":
    assert process in {
        "preprocess-only",
        "swarm",
    }, f"[frogs/reads_processing] Invalid process: {process}. The '454' sequencer only supports 'preprocess-only' or 'swarm'."
else:
    assert process in {
        "preprocess-only",
        "swarm",
        "dada2",
    }, f"[frogs/reads_processing] Invalid process: {process}. Must be one of 'preprocess-only', 'swarm', or 'dada2'."

extra_params = snakemake.params.get("extra", "")

for k, v in snakemake.params.items():
    if k not in {
        "sequencers",
        "sample_names",
        "five_prim_primer",
        "three_prim_primer",
        "merge_software",
        "process",
        "R1_size",
        "R2_size",
        "already_contiged",
        "quality_scale",
        "expected_amplicon_size",
        "keep_unmerged",
        "without_primers",
        "mismatch_rate",
        "min_amplicon_size",
        "max_amplicon_size",
        "pre_clustering",
        "distance",
        "fastidious",
        "sample_inference",
        "extra",
    }:
        flag = f"--{k.replace('_', '-')}"
        if isinstance(v, bool):
            extra_params += f" {flag}" if v else ""
        else:
            extra_params += f" {flag} {v}"

# build input command
already_contiged = snakemake.params.get("already_contiged", False)
paired_end = sequencers == "illumina" and (
    input_R2 or (input_archive and not already_contiged)
)

if paired_end:
    if input_archive:
        input_files = f" --input-archive {input_archive}"
    else:
        input_files = (
            f" --input-R1 {' '.join(input_R1)} --input-R2 {' '.join(input_R2)}"
        )
        input_files += f" --samples-names {' '.join(sample_names)}"
    R1_size = snakemake.params.get("R1_size", None)
    R2_size = snakemake.params.get("R2_size", None)
    assert (
        R1_size and R2_size
    ), "[frogs/reads_processing] 'R1_size' and 'R2_size' must be provided for illumina paired-end reads."
    input_files += f" --R1-size {R1_size} --R2-size {R2_size}"
    input_files += f" --merge-software {merge_software}"
    input_files += (
        f" --quality-scale {snakemake.params.get('quality_scale',33)}"
        if snakemake.params.get("quality_scale", None)
        else ""
    )
    input_files += (
        f" --expected-amplicon-size {snakemake.params.get('expected_amplicon_size', None)}"
        if snakemake.params.get("expected_amplicon_size", None)
        else ""
    )
    input_files += (
        " --keep-unmerged" if snakemake.params.get("keep_unmerged", False) else ""
    )
else:  # single-end or already contiged
    if input_archive:
        input_files = f"--input-archive {input_archive}"
    else:
        input_files = f"--input-R1 {' '.join(input_R1)}"
        input_files += f" --samples-names {' '.join(sample_names)}"
    if sequencers == "illumina" and already_contiged:
        input_files += " --already-contiged"

# build primers command
five_prim_primer = snakemake.params.get("five_prim_primer", "")
assert all(
    i in IUPACData.ambiguous_dna_letters for i in five_prim_primer.upper()
), f"Invalid chars in params.five_prim_primer: {five_prim_primer}"
three_prim_primer = snakemake.params.get("three_prim_primer", "")
assert all(
    i in IUPACData.ambiguous_dna_letters for i in three_prim_primer.upper()
), f"Invalid chars in params.three_prim_primer: {three_prim_primer}"

without_primers = snakemake.params.get("without_primers", False)

assert not (
    without_primers and (five_prim_primer and three_prim_primer)
), "[frogs/reads_processing] 'without_primers' and 'five_prim_primer'/'three_prim_primer' are mutually exclusive."
if without_primers or not (five_prim_primer and three_prim_primer):
    primers = " --without-primers"
else:
    primers = f" --five-prim-primer {five_prim_primer} --three-prim-primer {three_prim_primer}"
    if paired_end and snakemake.params.get("mismatch_rate", None):
        primers += f" --mismatch-rate {snakemake.params.get('mismatch_rate',0.1)}"

# other parameters
other_params = ""
if snakemake.params.get("min_amplicon_size", None):
    other_params += f" --min-amplicon-size {snakemake.params.get('min_amplicon_size')}"
if snakemake.params.get("max_amplicon_size", None):
    other_params += f" --max-amplicon-size {snakemake.params.get('max_amplicon_size')}"

# denoising or clustering
if process == "preprocess-only":
    other_params += " --process preprocess-only"
elif process == "swarm":  # clustering
    other_params += " --process swarm"
    pre_clustering = snakemake.params.get("pre_clustering", False)
    fastidious = snakemake.params.get("fastidious", False)
    assert not (
        pre_clustering and fastidious
    ), "[frogs/reads_processing] 'params.pre_clustering' and 'params.fastidious' are mutually exclusive."
    other_params += " --pre-clustering" if pre_clustering else ""
    other_params += (
        f" --distance {snakemake.params.get('distance',1)}"
        if snakemake.params.get("distance")
        else ""
    )
    other_params += " --fastidious" if fastidious else ""
    other_params += (
        f" --output-compo {snakemake.output.get('compo', 'clustering_swarms_composition.tsv')}"
        if snakemake.output.get("compo")
        else ""
    )
elif process == "dada2":  # denoising
    other_params += " --process dada2"
    assert snakemake.params.get("sample_inference", "pseudo-pooling") in {
        "pseudo-pooling",
        "independent",
        "pooling",
    }, f"[frogs/reads_processing] Invalid sample_inference: {snakemake.params.get('sample_inference')}. Must be one of 'pseudo-pooling', 'independent', or 'pooling'."
    other_params += (
        f" --sample-inference {snakemake.params.get('sample_inference')}"
        if snakemake.params.get("sample_inference")
        else ""
    )

# final command
cmd = f"reads_processing.py {sequencers} {input_files} {primers} {other_params} --nb-cpus {snakemake.threads} --output-biom {output_biom} --output-fasta {output_fasta} --html {output_html} {extra_params} --log-file {snakemake.log[0]}"

shell(cmd)
