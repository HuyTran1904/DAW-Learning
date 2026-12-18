"""Run python -m tests.live_ollama --list or python -m tests.live_ollama MODEL."""
import argparse

from coach.model_check import probe_model
from coach.tutor import LocalOllama


def main(model: str, cpu: bool = False) -> None:
    if model == "--list":
        names = LocalOllama().installed()
        print("Local models", len(names))
        for name in names:
            print(name)
        return
    loudness = probe_model(model, LocalOllama(cpu_only=cpu))
    print(f"Model {model} passed two inference requests at {loudness:.2f} LUFS.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    try:
        main("--list" if args.list or not args.model else args.model, args.cpu)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
