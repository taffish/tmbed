#!/usr/bin/env python3
"""Independent offline smoke paths for the TAFFISH TMbed image."""

from __future__ import annotations

import hashlib
import importlib.metadata as metadata
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import h5py
import sentencepiece as spm
import torch
from packaging.requirements import Requirement
from transformers import T5Config, T5EncoderModel, T5Tokenizer


ROOT = Path("/opt/tmbed")
TESTDATA = ROOT / "share" / "testdata"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def run_command(arguments: list[str]) -> None:
    environment = os.environ.copy()
    environment["HF_HUB_OFFLINE"] = "1"
    environment["TRANSFORMERS_OFFLINE"] = "1"
    subprocess.run(arguments, check=True, env=environment)


def check_runtime_requirements() -> None:
    errors = []
    for distribution in metadata.distributions():
        for requirement_text in distribution.requires or ():
            requirement = Requirement(requirement_text)
            if requirement.marker is not None and not requirement.marker.evaluate({"extra": ""}):
                continue
            try:
                installed = metadata.version(requirement.name)
            except metadata.PackageNotFoundError:
                errors.append(f"{distribution.metadata['Name']} requires {requirement}")
                continue
            if requirement.specifier and not requirement.specifier.contains(
                installed, prereleases=True
            ):
                errors.append(
                    f"{distribution.metadata['Name']} requires {requirement}, "
                    f"found {installed}"
                )
    require(not errors, "broken runtime requirements: " + "; ".join(errors))


def check_identity() -> None:
    import tmbed
    from tmbed.tmbed import load_models, predict_sequences
    from tmbed.utils import make_mask

    check_runtime_requirements()

    expected = {
        "tmbed": "1.0.2",
        "numpy": "2.0.2",
        "h5py": "3.13.0",
        "sentencepiece": "0.2.0",
        "tqdm": "4.67.1",
        "transformers": "4.51.3",
        "typer": "0.15.3",
    }
    for package, version in expected.items():
        require(metadata.version(package) == version, f"unexpected {package} version")

    require(tmbed.__version__ == "1.0.2", "unexpected TMbed module version")
    require(torch.__version__.startswith("2.7.0"), "unexpected PyTorch version")

    machine = platform.machine().lower()
    if machine in {"x86_64", "amd64"}:
        require(torch.version.cuda == "12.8", "amd64 image is missing CUDA 12.8 support")
    elif machine in {"aarch64", "arm64"}:
        require(torch.version.cuda is None, "arm64 image should use CPU PyTorch")
    else:
        raise RuntimeError(f"unsupported runtime architecture: {machine}")

    source = (ROOT / "share" / "doc" / "tmbed" / "source.txt").read_text()
    require(
        "upstream_commit=e87e5dd49738766ad3952fe043c25996827c056d" in source,
        "upstream commit provenance is missing",
    )
    require(
        "model_boundary=External" in source,
        "external model boundary provenance is missing",
    )

    models = load_models()
    require(len(models) == 5, "expected five bundled TMbed CNN models")
    embeddings = torch.zeros((1, 12, 1024), dtype=torch.float32)
    mask = make_mask(embeddings, [12])
    predictions = predict_sequences(models, embeddings, mask)
    require(predictions.shape == (1, 5, 12), "unexpected CNN prediction shape")


def parse_three_line(path: Path) -> list[tuple[str, str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    require(lines and len(lines) % 3 == 0, "invalid TMbed 3-line output")
    records = []
    for index in range(0, len(lines), 3):
        header, sequence, labels = lines[index : index + 3]
        require(header.startswith(">"), "missing FASTA-style prediction header")
        require(len(sequence) == len(labels), "prediction length differs from sequence length")
        require(set(labels) <= set("BbHhS.io"), "unexpected prediction label")
        records.append((header, sequence, labels))
    return records


def check_predict() -> None:
    with tempfile.TemporaryDirectory(prefix="taf-tmbed-predict-") as temporary:
        outdir = Path(temporary)
        output = outdir / "sample.pred"

        run_command(
            [
                "tmbed",
                "predict",
                "--fasta",
                str(TESTDATA / "sample.fasta"),
                "--embeddings",
                str(TESTDATA / "sample.h5"),
                "--predictions",
                str(output),
                "--out-format",
                "0",
                "--no-use-gpu",
                "--threads",
                "1",
            ]
        )
        observed = parse_three_line(output)
        expected = parse_three_line(TESTDATA / "sample.pred")
        require(observed == expected, "TMbed output differs from the upstream reference prediction")
        require(len(observed) == 5, "unexpected number of upstream sample predictions")

        for out_format in (1, 2, 3):
            formatted = outdir / f"sample-format-{out_format}.txt"
            run_command(
                [
                    "tmbed",
                    "predict",
                    "--fasta",
                    str(TESTDATA / "sample.fasta"),
                    "--embeddings",
                    str(TESTDATA / "sample.h5"),
                    "--predictions",
                    str(formatted),
                    "--out-format",
                    str(out_format),
                    "--no-use-gpu",
                    "--threads",
                    "1",
                ]
            )
            if out_format == 1:
                require(
                    len(parse_three_line(formatted)) == 5,
                    "unexpected number of format 1 predictions",
                )
            else:
                table_text = formatted.read_text(encoding="utf-8")
                require(
                    "AA\tPRD\tP(B)\tP(H)\tP(S)\tP(i)\tP(o)" in table_text,
                    f"format {out_format} tabular header missing",
                )
                require(
                    ">sp|P21796|VDAC1_HUMAN" in table_text,
                    f"format {out_format} prediction record missing",
                )


def create_tiny_encoder(model_dir: Path) -> None:
    corpus = model_dir.parent / "sentencepiece-corpus.txt"
    alphabet = "A C D E F G H I K L M N P Q R S T V W Y X"
    corpus.write_text("\n".join([alphabet, alphabet[::-1], alphabet] * 8) + "\n")
    prefix = model_dir.parent / "spiece"
    spm.SentencePieceTrainer.train(
        input=str(corpus),
        model_prefix=str(prefix),
        vocab_size=32,
        model_type="unigram",
        character_coverage=1.0,
        hard_vocab_limit=False,
        pad_id=0,
        eos_id=1,
        unk_id=2,
        bos_id=-1,
    )

    tokenizer = T5Tokenizer(
        vocab_file=str(prefix.with_suffix(".model")),
        extra_ids=0,
        legacy=True,
    )
    model_dir.mkdir(parents=True)
    tokenizer.save_pretrained(model_dir)
    config = T5Config(
        vocab_size=len(tokenizer),
        d_model=1024,
        d_kv=128,
        d_ff=32,
        num_layers=1,
        num_decoder_layers=0,
        num_heads=8,
        relative_attention_num_buckets=8,
        dropout_rate=0.0,
        pad_token_id=tokenizer.pad_token_id,
        eos_token_id=tokenizer.eos_token_id,
        decoder_start_token_id=tokenizer.pad_token_id,
    )
    T5EncoderModel(config).save_pretrained(model_dir)


def check_embed() -> None:
    with tempfile.TemporaryDirectory(prefix="taf-tmbed-embed-") as temporary:
        outdir = Path(temporary)
        model_dir = outdir / "tiny-prot-t5"
        fasta = outdir / "tiny.fasta"
        embeddings = outdir / "tiny.h5"
        predictions = outdir / "tiny.pred"
        sequence = "MKTIIALSYIFCLVFADYKDDDDK"

        create_tiny_encoder(model_dir)
        run_command(
            [
                "tmbed",
                "download",
                "--model-dir",
                str(model_dir),
                "--no-use-gpu",
            ]
        )
        fasta.write_text(f">tiny_protein\n{sequence}\n", encoding="utf-8")
        run_command(
            [
                "tmbed",
                "embed",
                "--fasta",
                str(fasta),
                "--embeddings",
                str(embeddings),
                "--model-dir",
                str(model_dir),
                "--batch-size",
                "64",
                "--no-use-gpu",
                "--threads",
                "1",
            ]
        )

        sequence_hash = hashlib.md5(sequence.encode()).hexdigest()
        with h5py.File(embeddings, "r") as handle:
            require(list(handle.keys()) == [sequence_hash], "unexpected embedding HDF5 key")
            require(handle[sequence_hash].shape == (len(sequence), 1024), "unexpected embedding shape")
            require(handle[sequence_hash].dtype.name == "float16", "embeddings are not float16")

        run_command(
            [
                "tmbed",
                "predict",
                "--fasta",
                str(fasta),
                "--embeddings",
                str(embeddings),
                "--predictions",
                str(predictions),
                "--out-format",
                "4",
                "--no-use-gpu",
                "--threads",
                "1",
            ]
        )
        records = parse_three_line(predictions)
        require(len(records) == 1 and records[0][1] == sequence, "embed-to-predict round trip failed")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"identity", "predict", "embed", "all"}:
        raise SystemExit("usage: tmbed-smoke.py identity|predict|embed|all")

    mode = sys.argv[1]
    if mode in {"identity", "all"}:
        check_identity()
    if mode in {"predict", "all"}:
        check_predict()
    if mode in {"embed", "all"}:
        check_embed()
    print(f"TMbed smoke {mode}: ok")


if __name__ == "__main__":
    main()
