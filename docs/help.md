tmbed 1.0.2-r1

Purpose:
  Predict transmembrane alpha helices, beta strands/barrels, segment topology,
  and signal peptides from protein sequences using ProtT5 embeddings.

Usage:
  taf-tmbed -- --help
  taf-tmbed tmbed COMMAND [OPTIONS]

Core workflows:
  taf-tmbed tmbed download \
    --model-dir tmbed-model \
    --no-use-gpu

  taf-tmbed tmbed embed \
    --fasta proteins.fasta \
    --embeddings proteins.h5 \
    --model-dir tmbed-model \
    --no-use-gpu \
    --threads 8

  taf-tmbed tmbed predict \
    --fasta proteins.fasta \
    --embeddings proteins.h5 \
    --predictions proteins.pred \
    --out-format 0 \
    --no-use-gpu \
    --threads 8

  taf-tmbed tmbed predict \
    --fasta proteins.fasta \
    --predictions proteins.pred \
    --model-dir tmbed-model \
    --out-format 4

Upstream commands:
  download    Download or validate the ProtT5 encoder in --model-dir.
  embed       Write L x 1024 float16 residue embeddings to HDF5.
  predict     Predict from FASTA directly or from precomputed HDF5.

Subcommand help:
  taf-tmbed tmbed download --help
  taf-tmbed tmbed embed --help
  taf-tmbed tmbed predict --help

Model setup:
  The approximately 2.42 GB model
  Rostlab/prot_t5_xl_half_uniref50-enc is not inside this image.

  Create a persistent project-local directory, then download explicitly:

    mkdir -p tmbed-model
    taf-tmbed tmbed download \
      --model-dir tmbed-model \
      --no-use-gpu

  Reuse that same --model-dir for embed or direct predict. Always provide
  --model-dir; without it upstream TMbed can download into the ephemeral
  container and the model will be lost when that run exits.

Shared model directory:
  Docker example:

    model_home="$HOME/.local/share/taffish/models/tmbed/prot_t5_xl_half_uniref50-enc"
    mkdir -p "$model_home"
    TAFFISH_DOCKER_RUN_ARGS="--volume=$model_home:/models/tmbed" \
      taf-tmbed tmbed download \
        --model-dir /models/tmbed \
        --no-use-gpu

  Reuse the same mount for later runs. For Podman, use
  TAFFISH_PODMAN_RUN_ARGS. For Apptainer, bind HOST:/models/tmbed with
  TAFFISH_APPTAINER_RUN_ARGS.

  Do not set HF_HOME when using --model-dir. TMbed 1.0.2 gives HF_HOME
  precedence and ignores the explicit model directory.

Inputs:
  Protein FASTA    Uppercase amino-acid sequences.
  Model directory  ProtT5 tokenizer, config, and encoder weights.
  Embeddings HDF5  Datasets keyed by sequence MD5, each L x 1024.

Output formats:
  0  3-line, directed B/b and H/h segments, S, and non-TM dot.
  1  3-line, undirected B/H/S plus inside i and outside o.
  2  Tabular probabilities with directed segment labels.
  3  Tabular probabilities with undirected segment labels.
  4  3-line, directed segments plus explicit inside/outside labels.

Platform and GPU:
  linux/amd64 includes PyTorch CUDA 12.8 and CPU fallback.
  linux/arm64 is a native CPU build.
  Locally built images measured about 6.92 GB and 0.75 GB, respectively;
  compressed registry transfer sizes differ.

  On native Linux x86_64, NVIDIA passthrough is automatic when detected:

    TAFFISH_TMBED_GPU=0 taf-tmbed tmbed predict ...
    TAFFISH_TMBED_GPU=1 taf-tmbed tmbed predict ...

  Use both TAFFISH_TMBED_GPU=0 and --no-use-gpu to force CPU execution.
  Upstream recommends at least 12 GB VRAM for sequences up to about 4,200
  residues. Reduce --batch-size if memory is insufficient.

Command mode:
  Use taf-tmbed tmbed predict ... for TMbed subcommands. The shorter form
  taf-tmbed predict ... would ask command mode to execute a binary named
  predict.

  taf-tmbed -- --help sends --help to the default tmbed command.
  TMbed has no native --version option. taf-tmbed --version reports the
  TAFFISH package version.

Boundaries:
  Model acquisition requires network access; complete local-model and
  precomputed-embedding prediction can run offline.
  The model is not redistributed because its Hugging Face model card does not
  currently expose an explicit license declaration.
  Rootful Docker can create root-owned files in writable host mounts.
  Smoke tests do not download the production model or test a real GPU.

Detailed documentation:
  https://github.com/taffish/tmbed
  https://github.com/BernhoferM/TMbed/blob/v1.0.2/README.md
  https://huggingface.co/Rostlab/prot_t5_xl_half_uniref50-enc

Wrapper options:
  taf-tmbed --help       Show this TAFFISH help.
  taf-tmbed --version    Show the TAFFISH package version.
  taf-tmbed --compile    Compile the TAFFISH wrapper.
  taf-tmbed -- --help    Pass --help to the default upstream command.
