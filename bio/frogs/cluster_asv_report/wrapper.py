__author__ = "Cédric Midoux"
__copyright__ = "Copyright 2026, Migale Bioinformatics Platform, INRAE"
__email__ = "cedric.midoux@inrae.fr"
__license__ = "MIT"

import sys
import os
from snakemake.shell import shell

## Input
input_biom = snakemake.input.get("biom", None)
assert input_biom, "[frogs/cluster_asv_report] You must provide 'input.biom'."

## Output
output_html = snakemake.output.get("html", "cluster_asv_report.html")

## Parameters
params = ""
hierarchical_clustering = snakemake.params.get("hierarchical_clustering", None)
if hierarchical_clustering:
    assert isinstance(
        hierarchical_clustering, bool
    ), f"[frogs/cluster_asv_report] Invalide 'params.hierarchical_clustering' {hierarchical_clustering},  must be a boolean."
    if hierarchical_clustering:
        params += " --hierarchical-clustering"

distance_method = snakemake.params.get("distance_method", None)
if distance_method:
    assert isinstance(
        distance_method, str
    ), f"[frogs/cluster_asv_report] Invalide 'params.distance_method' {distance_method},  must be a string."
    assert distance_method in [
        "euclidean",
        "cityblock",
        "seuclidean",
        "sqeuclidean",
        "cosine",
        "correlation",
        "hamming",
        "jaccard",
        "chebyshev",
        "canberra",
        "braycurtis",
        "mahalanobis",
        "yule",
        "matching",
        "dice",
        "kulsinski",
        "rogerstanimoto",
        "russellrao",
        "sokalmichener",
        "sokalsneath",
        "wminkowski",
    ], f"[frogs/cluster_asv_report] Invalid 'params.distance_method' {distance_method}, must be one of the supported methods."
    params += f" --distance-method {distance_method}"

linkage_method = snakemake.params.get("linkage_method", None)
if linkage_method:
    assert isinstance(
        linkage_method, str
    ), f"[frogs/cluster_asv_report] Invalide 'params.linkage_method' {linkage_method},  must be a string."
    assert linkage_method in [
        "single",
        "complete",
        "average",
        "weighted",
        "centroid",
        "median",
        "ward",
    ], f"[frogs/cluster_asv_report] Invalid 'params.linkage_method' {linkage_method}, must be one of the supported methods."
    params += f" --linkage-method {linkage_method}"

# final command
cmd = "cluster_asv_report.py {params} --input-biom {input_biom} --html {output_html} --log-file {snakemake.log[0]}"

shell(cmd)
