# TMbed

TMbed predicts transmembrane regions, membrane topology and signal peptides from protein sequences.

TMbed is developed by the [TMbed project](https://github.com/BernhoferM/TMbed). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `tmbed` · `1.0.2-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/tmbed/1.0.2-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/tmbed) and [GHCR](https://github.com/taffish/tmbed/pkgs/container/tmbed).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

TMbed 1.0.2 provides `tmbed` and five CNN checkpoints. The ProtT5 encoder is a separate download of about 2.42 GB. Without a persistent model directory, the command can download it into temporary container storage. `HF_HOME` overrides the selected model directory. Precomputed embeddings support offline prediction.

The amd64 build includes CUDA and CPU support. The arm64 build is CPU-only.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install tmbed 1.0.2-r1
```

## Quick Start

Use `proteins.fasta` and a prepared `tmbed-model/` directory. Reserve space for a new HDF5 file.

```sh
taf-tmbed-v1.0.2-r1 tmbed embed  --fasta proteins.fasta  --embeddings proteins.h5  --model-dir tmbed-model  --no-use-gpu  --threads 8
```

Check the embeddings in `proteins.h5`.

## Usage

Access the upstream command overview:

```sh
taf-tmbed -- --help
```

Because TMbed uses subcommands, explicit command mode is the clearest form:

```sh
taf-tmbed tmbed COMMAND [OPTIONS]
```

Generate reusable embeddings:

```sh
taf-tmbed tmbed embed \
  --fasta proteins.fasta \
  --embeddings proteins.h5 \
  --model-dir tmbed-model \
  --no-use-gpu \
  --threads 8
```

Predict from precomputed embeddings without loading ProtT5:

```sh
taf-tmbed tmbed predict \
  --fasta proteins.fasta \
  --embeddings proteins.h5 \
  --predictions proteins.pred \
  --out-format 0 \
  --no-use-gpu \
  --threads 8
```

Generate embeddings and predictions in one command:

```sh
taf-tmbed tmbed predict \
  --fasta proteins.fasta \
  --predictions proteins.pred \
  --model-dir tmbed-model \
  --out-format 4
```

Get subcommand help:

```sh
taf-tmbed tmbed download --help
taf-tmbed tmbed embed --help
taf-tmbed tmbed predict --help
```

### Command Mode

`taf-tmbed --help` displays this TAFFISH app manual.
`taf-tmbed -- --help` sends `--help` to the default upstream `tmbed` command.

For upstream subcommands, use `taf-tmbed tmbed predict ...` rather than
`taf-tmbed predict ...`; automatic command mode would otherwise look for an
executable named `predict` in the container.

TMbed does not provide a native `--version` flag. Use `taf-tmbed --version` for
the TAFFISH package version, or inspect the image provenance for the upstream
version:

```sh
taf-tmbed grep -F upstream_version= /opt/tmbed/share/doc/tmbed/source.txt
```

### TAFFISH help

```sh
taf-tmbed-v1.0.2-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/tmbed/1.0.2-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Inputs

| Input | Meaning | Notes |
| --- | --- | --- |
| Protein FASTA | One or more amino-acid sequences | Use uppercase sequences; uncommon `B/J/O/U/Z` residues are converted to `X` by upstream TMbed |
| ProtT5 model directory | Local encoder configuration, tokenizer, and weights | Required for `download`, `embed`, or prediction without precomputed embeddings |
| Embeddings HDF5 | Residue embeddings keyed by sequence MD5 | Each dataset has shape `sequence length x 1024` and float16 storage |

When `predict` receives both FASTA and HDF5 input, it predicts only sequences
present in both files.

### Outputs

`embed` writes HDF5 residue embeddings. `predict` writes one of five upstream
formats:

| Format | Layout | Labels |
| --- | --- | --- |
| `0` | 3-line | directed `B/b`, `H/h`, `S`, `.` |
| `1` | 3-line | undirected `B`, `H`, `S`, inside `i`, outside `o` |
| `2` | tabular with probabilities | directed segment labels |
| `3` | tabular with probabilities | undirected segment labels |
| `4` | 3-line | directed segments plus explicit `i/o` topology |

In 3-line output, each record contains the FASTA header, sequence, and one label
per residue. Tabular output adds probabilities for beta strand, alpha helix,
signal peptide, inside, and outside classes.

## Technical Details

Release: [v1.0.2-r1](https://github.com/taffish/tmbed/tree/v1.0.2-r1) · [Package manifest](https://github.com/taffish/tmbed/blob/04d88927bc4563f42eae1646db70268769ad1f3c/taffish.toml) · Image: `ghcr.io/taffish/tmbed:1.0.2-r1`

<details>
<summary>Package overview</summary>

`tmbed` packages [TMbed](https://github.com/BernhoferM/TMbed) for TAFFISH.

Package identity:

- name: `tmbed`
- command: `taf-tmbed`
- kind: `tool`
- version: `1.0.2-r1`
- TAFFISH app license: Apache-2.0
- upstream release: [TMbed v1.0.2](https://github.com/BernhoferM/TMbed/releases/tag/v1.0.2)

</details>

<details>
<summary>What This App Packages</summary>

TMbed predicts transmembrane alpha helices, transmembrane beta strands/barrels,
segment orientation and topology, and signal peptides from protein sequences.
It uses ProtT5 residue embeddings followed by five bundled TMbed CNN models and
Viterbi decoding.

The image contains TMbed 1.0.2, its five upstream CNN checkpoints, PyTorch,
Transformers, SentencePiece, HDF5 support, and the complete upstream
`download`, `embed`, and `predict` command surface.

</details>

<details>
<summary>Scope</summary>

This app supports:

- downloading or loading the upstream ProtT5 encoder through `--model-dir`
- generating `L x 1024` per-residue embeddings in HDF5
- predicting directly from protein FASTA or from precomputed embeddings
- all upstream output formats `0` through `4`
- CPU execution on both declared architectures
- NVIDIA CUDA execution on native `linux/amd64`
- automatic TAFFISH command mode for the packaged `tmbed`, `python`, and related
  runtime commands

This app does not:

- redistribute the approximately 2.42 GB
  `Rostlab/prot_t5_xl_half_uniref50-enc` model
- treat an automatically downloaded model inside an ephemeral container as
  persistent storage
- provide AMD/ROCm, Apple Metal, or native arm64 CUDA execution
- replace biological validation of predictions on the user's organism or
  protein set

</details>

<details>
<summary>Model Boundary</summary>

The TMbed source code and bundled CNN checkpoints are Apache-2.0. The separate
[ProtT5 encoder repository](https://huggingface.co/Rostlab/prot_t5_xl_half_uniref50-enc)
does not currently expose an explicit license declaration in its model card.
For that reason the TAFFISH image does not redistribute the encoder. Users
download it explicitly from its upstream host and remain responsible for
reviewing the model terms applicable to their use.

Always pass `--model-dir` to keep the model in persistent storage. Without it,
upstream TMbed may download into its installed package directory inside the
container, and that copy disappears when the container exits.

#### Project-local model

From a persistent working directory:

```sh
mkdir -p tmbed-model
taf-tmbed tmbed download \
  --model-dir tmbed-model \
  --no-use-gpu
```

The same directory can then be reused by `embed` and by direct `predict`.
TAFFISH makes files under the current working directory available to the
container.

#### Shared model directory

A shared host directory can be mounted explicitly. Docker example:

```sh
model_home="$HOME/.local/share/taffish/models/tmbed/prot_t5_xl_half_uniref50-enc"
mkdir -p "$model_home"

TAFFISH_DOCKER_RUN_ARGS="--volume=$model_home:/models/tmbed" \
  taf-tmbed tmbed download \
    --model-dir /models/tmbed \
    --no-use-gpu
```

Reuse the same `TAFFISH_DOCKER_RUN_ARGS` value for later `embed` or `predict`
calls. With Podman, use `TAFFISH_PODMAN_RUN_ARGS`; with Apptainer, bind the same
host path using `TAFFISH_APPTAINER_RUN_ARGS="--bind=HOST:/models/tmbed"`.
Rootful Docker can create root-owned files in a writable host mount.

Do not set `HF_HOME` when relying on `--model-dir`: TMbed 1.0.2 gives `HF_HOME`
precedence and then ignores the explicit model directory.

</details>

<details>
<summary>Platform and Resources</summary>

| Platform | Runtime | Approximate local image size |
| --- | --- | --- |
| `linux/amd64` | PyTorch 2.7.0 with CUDA 12.8 and CPU fallback | 6.92 GB |
| `linux/arm64` | Native CPU PyTorch 2.7.0 | 0.75 GB |

Sizes were measured from the locally built architecture images with
`docker image inspect`; compressed registry transfer sizes differ.

On native Linux x86_64 with an NVIDIA runtime, the wrapper automatically passes
the backend GPU device flag when a host NVIDIA device is detected. Control it
with:

```sh
TAFFISH_TMBED_GPU=0 taf-tmbed tmbed predict ...
TAFFISH_TMBED_GPU=1 taf-tmbed tmbed predict ...
```

`TAFFISH_TMBED_GPU=0` disables container GPU passthrough; also use
`--no-use-gpu` to force TMbed itself onto CPU. `TAFFISH_TMBED_GPU=1` forces
Docker `--gpus all`, Podman `--device nvidia.com/gpu=all`, or Apptainer `--nv`
on supported native Linux x86_64 hosts.

Upstream reports that the half-precision encoder itself needs about 2.5 GB of
VRAM and recommends at least 12 GB for sequences up to roughly 4,200 residues.
Memory use also depends on sequence length and `--batch-size`. CPU inference is
supported but embedding generation is substantially slower.

</details>

<details>
<summary>Reproducibility and Boundaries</summary>

- The source tarball is checksum-verified and bound to upstream commit
  `e87e5dd49738766ad3952fe043c25996827c056d`.
- Direct Python dependencies follow upstream's pinned 1.0.2 Dockerfile versions.
- CNN checkpoints are packaged from the verified release source.
- The external ProtT5 model is not pinned by this app after download. For formal
  work, record the Hugging Face revision and checksums of the downloaded files
  in the project provenance.
- `tmbed download` and first-use embedding can access the network. Prediction
  from a complete local model or precomputed HDF5 is offline.
- The amd64 CUDA stack follows the upstream 1.0.2 Dockerfile and accounts for
nearly all of that variant's size. Runtime libraries are retained because GPU
embedding is an upstream core path. `pip`, `wheel`, build-only packages,
headers, CMake files, static libraries, package tests, and build caches are
removed. The amd64 image retains `setuptools` because Triton declares it as a
runtime dependency.

</details>

<details>
<summary>Testing</summary>

The independent, fresh-container smoke tests cover:

- exact TMbed and direct dependency versions
- native architecture and CUDA/CPU runtime identity
- all three upstream subcommands and key options
- the offline `download` path against an already complete local model directory
- loading all five bundled CNN checkpoints
- a real prediction matching the upstream `sample.pred`
- all five upstream prediction output formats
- offline creation of embeddings with a synthetic local T5 encoder
- an `embed` to `predict` round trip without network access

The smoke suite does not download the production ProtT5 model, exercise a real
NVIDIA device, benchmark production data, or replace scientific validation.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: Apache-2.0.

The TAFFISH app packaging is Apache-2.0. TMbed source code and bundled CNN
checkpoints retain the upstream Apache-2.0 license and notice.

Please cite:

> Bernhofer M, Rost B. TMbed: transmembrane proteins predicted through language
> model embeddings. BMC Bioinformatics. 2022;23:326.
> https://doi.org/10.1186/s12859-022-04873-x

For work using ProtT5, also follow the citation guidance in the
[ProtT5 model card](https://huggingface.co/Rostlab/prot_t5_xl_half_uniref50-enc).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
