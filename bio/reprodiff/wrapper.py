__author__ = "Donncha O'Toole"
__license__ = "MIT"

import shlex
import shutil
import subprocess
import tempfile
from contextlib import nullcontext
from pathlib import Path

extra = shlex.split(snakemake.params.get("extra", ""))
policy = snakemake.input.get("policy")
log = open(snakemake.log[0], "w") if snakemake.log else nullcontext()

with tempfile.TemporaryDirectory() as work, log as stream:
    checks = Path(work) / "checks"
    command = ["reprodiff", "--ci", checks, "--advisory"]
    if policy:
        command.extend(["--policy", policy])
    command.extend(extra)
    command.extend(["--", snakemake.input.baseline, snakemake.input.candidate])
    subprocess.run(command, check=True, stdout=stream, stderr=stream)
    shutil.copyfile(checks / "summary.md", snakemake.output.summary)
    for name, filename in [("multiqc", "reprodiff_mqc.json"), ("junit", "junit.xml")]:
        if name in snakemake.output.keys():
            shutil.copyfile(checks / filename, snakemake.output[name])
