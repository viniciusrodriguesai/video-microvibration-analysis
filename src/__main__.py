"""Command line for generating and inspecting videos."""

import argparse
import json
import os
from pathlib import Path

import cv2

from .synthetic import SyntheticConfig, generate_pair
from .video import inspection_output, manifest_row, positive_metadata, write_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspeção de vídeo e validação sintética.")
    commands = parser.add_subparsers(dest="command", required=True)
    defaults = SyntheticConfig()

    generate = commands.add_parser("generate", help="gera vibração sintética e controle estático")
    generate.add_argument("output", type=Path)
    generate.add_argument("--frequency-hz", type=float, default=defaults.frequency_hz)
    generate.add_argument("--amplitude-px", type=float, default=defaults.amplitude_px)
    generate.add_argument("--fps", type=float, default=defaults.fps)
    generate.add_argument("--duration-s", type=float, default=defaults.duration_s)
    generate.add_argument("--noise-std", type=float, default=defaults.noise_std)
    generate.add_argument("--seed", type=int, default=defaults.seed)

    inspect = commands.add_parser("inspect", help="inspeciona um vídeo e cria um manifesto de uma linha")
    inspect.add_argument("video", type=Path)
    inspect.add_argument("output", type=Path)
    inspect.add_argument("--id", required=True)
    inspect.add_argument("--condition", required=True)
    inspect.add_argument("--capture-fps", type=float)
    inspect.add_argument("--origin")
    inspect.add_argument("--notes", default="")

    validate = commands.add_parser("validate", help="mede o par sintético e compara com a configuração")
    validate.add_argument("source", type=Path)
    validate.add_argument("output", type=Path)

    ingest = commands.add_parser("ingest", help="confere originais e PTS de referência em lote")
    for name in ("raw", "reference", "config", "output"):
        ingest.add_argument(name, type=Path)
    ingest.add_argument("--reuse", type=Path, action="append", default=[])
    review = commands.add_parser("survey", help="avalia janela, cadência e visibilidade nas ROIs")
    for name in ("raw", "reference", "config", "cache", "plan", "output"):
        review.add_argument(name, type=Path)

    trials = commands.add_parser("trials", help="executa controles e medições sintéticas de CP02")
    trials.add_argument("output", type=Path)
    pair = commands.add_parser("measure", help="mede as janelas da régua qualificadas no CP01")
    pair.add_argument("reference", type=Path)
    pair.add_argument("cp01", type=Path)
    pair.add_argument("seal", help="SHA-256 de CP01.json conferido na aprovação")
    pair.add_argument("output", type=Path)

    evm = commands.add_parser("evm", help="amplificação exploratória sem validação quantitativa")
    evm.add_argument("source", type=Path)
    evm.add_argument("output", type=Path)
    evm.add_argument("--roi", nargs=4, type=int, required=True, metavar=("X", "Y", "W", "H"))
    evm.add_argument("--frames", nargs=2, type=int, required=True, metavar=("START", "STOP"))
    evm.add_argument("--keep", nargs=2, type=int, metavar=("START", "STOP"))
    evm.add_argument("--band", nargs=2, type=float, required=True, metavar=("LOW", "HIGH"))
    evm.add_argument("--transition", type=float, required=True)
    evm.add_argument("--alpha", nargs="+", type=float, required=True)
    evm.add_argument("--weights", nargs="+", type=float)
    evm.add_argument("--pad", type=int, default=0)
    evm.add_argument("--trim", type=int, default=0)

    args = parser.parse_args()
    try:
        if args.command == "generate":
            config = SyntheticConfig(
                args.frequency_hz, args.amplitude_px, args.fps, args.duration_s, args.noise_std, args.seed,
            )
            generate_pair(args.output, config)
        elif args.command == "inspect":
            if args.capture_fps is not None and positive_metadata(args.capture_fps) is None:
                raise ValueError("O FPS de captura informado deve ser positivo e finito.")
            info, _ = inspection_output(args.video, args.output)
            origin = args.origin or Path(os.path.relpath(args.video)).as_posix()
            row = manifest_row(args.id, args.condition, info, origin, args.notes, args.capture_fps)
            write_manifest(args.output / "manifest.csv", [row])
        elif args.command == "ingest":
            from .acquisition import acquire
            acquire(args.raw, args.reference, args.config, args.output, args.reuse)
        elif args.command == "survey":
            from .survey import survey
            survey(args.raw, args.reference, args.config, args.cache, args.plan, args.output)
        elif args.command == "trials":
            from .acquisition import Monitor
            from .trials import run_trials
            args.output.mkdir(parents=True)
            with (args.output/"memory.csv").open("x", newline="") as f:
                monitor = Monitor(f)
                report = run_trials(args.output/"synthetic", monitor)
            return 0 if report["passed"] else 1
        elif args.command == "measure":
            from .experiment import run_pair
            run_pair(args.reference, args.cp01, args.seal, args.output)
        elif args.command == "evm":
            from .evm import DEFAULT_WEIGHTS, Band, run_video
            run_video(args.source, args.output, args.roi, args.frames, args.keep or args.frames,
                      Band(*args.band, args.transition), args.alpha, args.weights or DEFAULT_WEIGHTS,
                      args.pad, args.trim)
        else:
            from .validation import validate_pair
            report = validate_pair(args.source, args.output)
            print(json.dumps(report, indent=2))
            return 0 if report["aprovado"] else 1
    except (OSError, ValueError, MemoryError, cv2.error) as error:
        parser.exit(2, f"Erro: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
