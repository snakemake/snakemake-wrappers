# configfile: "meta/bio/frogs/test/config.yaml"


rule all:
    input:
        "results/frogs/15_phyloseq.Rdata",
        expand(
            "report/frogs/{step}.html",
            step=[
                "1_reads_processing",
                "2_remove_chimera",
                "3_cluster_filters",
                "4_itsx",
                "5_taxonomic_affiliation",
                "6_affiliation_filters",
                # Step 7 (affiliation_postprocess) without HTML report
                "8_normalisation",
                "9_tree",
                "10_cluster_asv_report",
                "11_affiliation_report",
                "15_phyloseq.nb",
            ],
        ),
        expand(
            "results/frogs/{out}",
            out=[
                "12_abundance.tsv",
                "13_affiliation_multihit.tsv",
                "14_tsv2biom.biom",
            ],
        ),


storage:  # pip install snakemake-storage-plugin-http
    provider="http",
    retrieve=True,
    keep_local=True,


rule reads_processing:
    input:
        archive=storage.http(config["input_archive_url"]),  # required, can be replaced by R1 and R2 inputs
        # archive=config['input_archive'], # for a local file
    output:
        biom="results/frogs/1_reads_processing.biom",
        fasta="results/frogs/1_reads_processing.fasta",
        compo="results/frogs/1_reads_processing_compo.tsv",
        html="report/frogs/1_reads_processing.html",
    log:
        "logs/frogs/1_reads_processing.log",
    threads: 2
    params:
        sequencers="illumina",  # required, one of "illumina", "longreads", "454"
        process=config["denoising_process"],
        fastidious=config["denoising_process"] == "swarm",
        already_contiged=False,
        five_prim_primer=config["denoising_five_prim"],  # can be empty
        three_prim_primer=config["denoising_three_prim"],  # can be empty
        R1_size=config["R1_size"],  # required with illumina paired-end reads
        R2_size=config["R2_size"],  # required with illumina paired-end reads
        min_amplicon_size=config["min_amplicon_size"],  # required
        max_amplicon_size=config["max_amplicon_size"],  # required
        merge_software="vsearch",  # optional, default is "vsearch"
        mismatch_rate=0.15,  # optional, default is 0.10
    wrapper:
        "bio/frogs/reads_processing"


rule remove_chimera:
    input:
        biom=rules.reads_processing.output.biom,
        fasta=rules.reads_processing.output.fasta,
    output:
        biom="results/frogs/2_remove_chimera.biom",
        fasta="results/frogs/2_remove_chimera.fasta",
        html="report/frogs/2_remove_chimera.html",
    log:
        "logs/frogs/2_remove_chimera.log",
    threads: 2
    wrapper:
        "bio/frogs/remove_chimera"


rule cluster_filters:
    input:
        biom=rules.remove_chimera.output.biom,
        fasta=rules.remove_chimera.output.fasta,
    output:
        biom="results/frogs/3_cluster_filters.biom",
        fasta="results/frogs/3_cluster_filters.fasta",
        excluded="results/frogs/3_cluster_filters_excluded.tsv",
        html="report/frogs/3_cluster_filters.html",
    log:
        "logs/frogs/3_cluster_filters.log",
    threads: 2
    params:
        min_abundance=config["min_abundance"],  # FROGS guidelines suggest 0.005% of overall abundance
    wrapper:
        "bio/frogs/cluster_filters"


# Go directly to taxonomic_affiliation step if your amplicon is 16S
rule itsx:
    input:
        biom=rules.cluster_filters.output.biom,
        fasta=rules.cluster_filters.output.fasta,
    output:
        biom="results/frogs/4_itsx.biom",
        fasta="results/frogs/4_itsx.fasta",
        removed_sequences="results/frogs/4_itsx_removed.fasta",
        html="report/frogs/4_itsx.html",
    log:
        "logs/frogs/4_itsx.log",
    threads: 2
    params:
        region="ITS1",
    wrapper:
        "bio/frogs/itsx"


rule taxonomic_affiliation:
    input:
        biom=rules.itsx.output.biom,
        fasta=rules.itsx.output.fasta,
        reference=storage.http(
            f"{config['tax_db_url']}/{config['tax_db']}", keep_local=True
        ),  # required, BLAST reference database for taxonomic affiliation 
        #https://forge.inrae.fr/FROGS/FROGS/-/raw/v5.1.0/test/data/ITS1.rdp.fasta and following
        reference_files=[
                storage.http(url, keep_local=True,) for url in expand(
                    "{base}/{file}",
                    base=config["tax_db_url"],
                    file=config["tax_db_files"].split(","),
                )
            ],
    output:
        biom="results/frogs/5_taxonomic_affiliation.biom",
        html="report/frogs/5_taxonomic_affiliation.html",
    log:
        "logs/frogs/5_taxonomic_affiliation.log",
    threads: 2
    resources:
        mem_gb=4,  # memory allocation for the Java process
    params:
        # tax_consensus_tag="blast_taxonomy",  # tag for consensus taxonomy in BIOM file
        rdp=True,  # use RDP classifier instead of BLAST for taxonomic affiliation
    wrapper:
        "bio/frogs/taxonomic_affiliation"


rule affiliation_filters:
    input:
        biom=rules.taxonomic_affiliation.output.biom,
        fasta=rules.itsx.output.fasta,
    output:
        biom="results/frogs/6_affiliation_filters.biom",
        fasta="results/frogs/6_affiliation_filters.fasta",
        impacted="results/frogs/6_impacted_ASV_deleted.tsv",
        impacted_multihit="results/frogs/6_impacted_ASV_deleted_multihit.tsv",
        html="report/frogs/6_affiliation_filters.html",
    log:
        "logs/frogs/6_affiliation_filters.log",
    threads: 2
    params:
        delete=True,
        min_rdp_bootstrap="Species:0.999",
        ignore_blast_taxa="g__Sarcodon s__Trichoderma",
    wrapper:
        "bio/frogs/affiliation_filters"


rule affiliation_postprocess:
    input:
        biom=rules.affiliation_filters.output.biom,
        fasta=rules.affiliation_filters.output.fasta,
        reference=storage.http(
            config["postprocess_db"],
            keep_local=True,
        ),  #"https://forge.inrae.fr/FROGS/FROGS/-/raw/v5.1.0/test/data/Unite_extract_ITS1.fasta",
    output:
        biom="results/frogs/7_affiliation_postprocess.biom",
        fasta="results/frogs/7_affiliation_postprocess_ASV.fasta",
        compo="results/frogs/7_affiliation_postprocess_ASV_compo.tsv",
    log:
        "logs/frogs/7_affiliation_postprocess.log",
    wrapper:
        "bio/frogs/affiliation_postprocess"


rule normalisation:
    input:
        biom=rules.affiliation_postprocess.output.biom,
        fasta=rules.affiliation_postprocess.output.fasta,
    output:
        biom="results/frogs/8_normalisation.biom",
        fasta="results/frogs/8_normalisation.fasta",
        html="report/frogs/8_normalisation.html",
    log:
        "logs/frogs/8_normalisation.log",
    params:
        sampling_by_min=config["sampling_by_min"],
    wrapper:
        "bio/frogs/normalisation"


rule tree:
    input:
        biom=rules.normalisation.output.biom,
        fasta=rules.normalisation.output.fasta,
    output:
        tree="results/frogs/9_tree.nwk",
        html="report/frogs/9_tree.html",
    log:
        "logs/frogs/9_tree.log",
    threads: 2
    wrapper:
        "bio/frogs/tree"


rule cluster_asv_report:
    input:
        biom=rules.normalisation.output.biom,
    output:
        html="report/frogs/10_cluster_asv_report.html",
    log:
        "logs/frogs/10_cluster_asv_report.log",
    wrapper:
        "bio/frogs/cluster_asv_report"


rule affiliation_report:
    input:
        biom=rules.normalisation.output.biom,
    output:
        html="report/frogs/11_affiliation_report.html",
    log:
        "logs/frogs/11_affiliation_report.log",
    params:
        tax_consensus_tag="blast_taxonomy",
        identity_tag="perc_identity",
        coverage_tag="perc_query_coverage",
        multiple_tag="blast_affiliations",
        rarefaction_ranks="Family Genus Species",
    wrapper:
        "bio/frogs/affiliation_report"


rule biom_to_tsv:
    input:
        biom=rules.normalisation.output.biom,
        fasta=rules.normalisation.output.fasta,
    output:
        tsv="results/frogs/12_abundance.tsv",
        multiaffi="results/frogs/12_affiliation_multihit.tsv",
    log:
        "logs/frogs/12_biom_to_tsv.log",
    wrapper:
        "bio/frogs/biom_to_tsv"


rule biom_to_stdBiom:
    input:
        biom=rules.normalisation.output.biom,
    output:
        biom="results/frogs/13_abundance.std.biom",
        metadata="results/frogs/13_affiliation_multihit.tsv",
    log:
        "logs/frogs/13_biom_to_stdBiom.log",
    wrapper:
        "bio/frogs/biom_to_stdBiom"


rule tsv_to_biom:
    input:
        tsv=rules.biom_to_tsv.output.tsv,
        multiaffi=rules.biom_to_tsv.output.multiaffi,
    output:
        biom="results/frogs/14_tsv2biom.biom",
        fasta="results/frogs/14_tsv2biom.fasta",
    log:
        "logs/frogs/14_tsv_to_biom.log",
    wrapper:
        "bio/frogs/tsv_to_biom"


rule phyloseq_import_data:
    input:
        biom=rules.normalisation.output.biom,
        metadata=config["input_metadata"],
        tree=rules.tree.output.tree,
    output:
        rdata="results/frogs/15_phyloseq.Rdata",
        html="report/frogs/15_phyloseq.nb.html",
    log:
        "logs/frogs/15_phyloseq.log",
    wrapper:
        "bio/frogs/phyloseq_import_data"
