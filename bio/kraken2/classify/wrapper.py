__author__ = "Alessandro Leone"
__copyright__ = "Copyright 2026, Alessandro Leone"
__email__ = "alessandro.leone@unito.it"
__license__ = "MIT"

import bz2
import gzip
import lzma
import os
import shlex
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from snakemake.shell import shell


def _as_list(val):
    return [val] if isinstance(val, str) else list(val)


def _finalize_output(src: Path, dst: str):
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    if dst.endswith(".gz"):
        with gzip.open(dst, "wb") as out_f:
            if src.exists():
                with open(src, "rb") as in_f:
                    shutil.copyfileobj(in_f, out_f)
    elif dst.endswith(".bz2"):
        with bz2.open(dst, "wb") as out_f:
            if src.exists():
                with open(src, "rb") as in_f:
                    shutil.copyfileobj(in_f, out_f)
    elif dst.endswith(".xz"):
        with lzma.open(dst, "wb") as out_f:
            if src.exists():
                with open(src, "rb") as in_f:
                    shutil.copyfileobj(in_f, out_f)
    else:
        if src.exists():
            shutil.move(str(src), dst)
        else:
            Path(dst).touch()


extra = snakemake.params.get("extra", "")
log = snakemake.log_fmt_shell(stdout=True, stderr=True)

hash_files = snakemake.input.get("hash")
opts_files = snakemake.input.get("opts")
taxo_files = snakemake.input.get("taxo")
assert (
    hash_files and opts_files and taxo_files
), "Input -> hash, opts, and taxo are required input parameters"

hash_files = _as_list(hash_files)
opts_files = _as_list(opts_files)
taxo_files = _as_list(taxo_files)
assert (
    len(hash_files) == len(opts_files) == len(taxo_files) >= 1
), "Input -> hash, opts, and taxo must have the same number of entries"

db_dirs = []
for h, o, t in zip(hash_files, opts_files, taxo_files):
    assert [os.path.basename(h), os.path.basename(o), os.path.basename(t)] == [
        "hash.k2d",
        "opts.k2d",
        "taxo.k2d",
    ], "Inputs hash, opts, and taxo must be named hash.k2d, opts.k2d, and taxo.k2d"
    dirs = [os.path.dirname(os.path.realpath(f)) for f in (h, o, t)]
    assert (
        len(set(dirs)) == 1
    ), f"All db files (hash, opts, taxo) for a database must be in the same directory, got: {dirs}"
    db_dirs.append(dirs[0])

is_multi_db = len(db_dirs) > 1
db_arg = shlex.quote(",".join(db_dirs))

fq1 = snakemake.input.get("fq1")
assert fq1 is not None, "Input -> fq1 is a required input parameter"
fq1 = _as_list(fq1)

fq2 = snakemake.input.get("fq2")
paired = fq2 is not None
if paired:
    fq2 = _as_list(fq2)
    assert len(fq1) == len(
        fq2
    ), "Input -> equal number of files required for fq1 and fq2"
    input_reads = [f for pair in zip(fq1, fq2) for f in pair]
else:
    input_reads = fq1

reads_str = " ".join(shlex.quote(f) for f in input_reads)
paired_flag = "--paired" if paired else ""

report_out = snakemake.output.get("report", "")

with TemporaryDirectory() as tempdir:
    tmp = Path(tempdir)
    to_finalize = []

    if report_out:
        tmp_report = tmp / "report.tsv"
        report_flag = f"--report {shlex.quote(str(tmp_report))}"
        to_finalize.append((tmp_report, report_out))
    else:
        report_flag = ""

    classif_out = snakemake.output.get("classif", "")
    if classif_out:
        tmp_classif = tmp / "classif.tsv"
        output_flag = f"--output {shlex.quote(str(tmp_classif))}"
        to_finalize.append((tmp_classif, classif_out))
    elif is_multi_db:
        # k2 classify_multi_dbs treats any --output value as a file path, including '-'
        output_flag = f"--output {shlex.quote(str(tmp / 'classif.tsv'))}"
    else:
        output_flag = "--output -"

    def _prepare_seq_out(out_key, flag_name, prefix):
        out_param = snakemake.output.get(out_key, "")
        if not out_param:
            return ""
        if paired:
            paths = _as_list(out_param)
            assert (
                len(paths) == 2
            ), f"Output -> {out_key} must contain 2 files for paired-end data"
            to_finalize.append((tmp / f"{prefix}_1.fq", paths[0]))
            to_finalize.append((tmp / f"{prefix}_2.fq", paths[1]))
            return f"{flag_name} {shlex.quote(str(tmp / f'{prefix}#.fq'))}"
        paths = _as_list(out_param)
        assert (
            len(paths) == 1
        ), f"Output -> {out_key} must contain 1 file for single-end data"
        to_finalize.append((tmp / f"{prefix}.fq", paths[0]))
        return f"{flag_name} {shlex.quote(str(tmp / f'{prefix}.fq'))}"

    classified_flag = _prepare_seq_out(
        "classified_out", "--classified-out", "classified"
    )
    unclassified_flag = _prepare_seq_out(
        "unclassified_out", "--unclassified-out", "unclassified"
    )

    shell(
        "k2 classify"
        " --db {db_arg}"
        " --threads {snakemake.threads}"
        " {paired_flag}"
        " {report_flag}"
        " {output_flag}"
        " {classified_flag}"
        " {unclassified_flag}"
        " {extra}"
        " {reads_str}"
        " {log}"
    )

    for src, dst in to_finalize:
        _finalize_output(src, dst)
