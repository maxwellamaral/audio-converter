"""
CLI para conversão local de arquivos M4A/MP4 para MP3.

Uso:
    python -m src.cli arquivo.m4a
    python -m src.cli arquivo.mp4 -o saida.mp3
    python -m src.cli pasta/ --recursive
"""

import subprocess
import json
import re
import sys
import time
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from rich.panel import Panel
from rich.text import Text
from rich import print as rprint

SUPPORTED_EXTENSIONS = {".m4a", ".mp4", ".ogg", ".wav"}

app = typer.Typer(
    name="audio-converter",
    help="Converte arquivos M4A, MP4, OGG e WAV para MP3 localmente, com barra de progresso em tempo real.",
    add_completion=False,
)
console = Console()


def _check_ffmpeg() -> None:
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        console.print(
            "[bold red]Erro:[/] FFmpeg não encontrado. "
            "Instale em: https://ffmpeg.org/download.html"
        )
        raise typer.Exit(code=1)


def _get_metadata(input_path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(input_path),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
    except subprocess.CalledProcessError as exc:
        raise typer.BadParameter(f"Não foi possível ler o arquivo: {exc.stderr}") from exc
    except json.JSONDecodeError as exc:
        raise typer.BadParameter("Falha ao interpretar saída do ffprobe.") from exc

    audio_stream = next(
        (s for s in data.get("streams", []) if s.get("codec_type") == "audio"),
        None,
    )
    if not audio_stream:
        raise typer.BadParameter("Nenhuma faixa de áudio encontrada no arquivo.")

    return {
        "channels": int(audio_stream.get("channels", 2)),
        "sample_rate": int(audio_stream.get("sample_rate", 44100)),
        "duration": float(data.get("format", {}).get("duration", 0)),
        "codec": audio_stream.get("codec_name", "unknown"),
        "bitrate": data.get("format", {}).get("bit_rate", "desconhecido"),
        "size": int(data.get("format", {}).get("size", 0)),
    }


def _default_output(input_path: Path) -> Path:
    return input_path.with_suffix(".mp3")


def _convert(input_path: Path, output_path: Path, metadata: dict, bitrate: str) -> None:
    duration = metadata["duration"]

    cmd = [
        "ffmpeg",
        "-i", str(input_path),
        "-vn",
        "-ar", str(metadata["sample_rate"]),
        "-ac", str(metadata["channels"]),
        "-b:a", bitrate,
        "-y",
        "-progress", "pipe:1",
        str(output_path),
    ]

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    pattern = re.compile(r"out_time_ms=(\d+)")
    start = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.description}"),
        BarColumn(bar_width=40),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        TextColumn("[dim]restante:"),
        TimeRemainingColumn(),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task(f"Convertendo [bold]{input_path.name}[/]...", total=100.0)

        for line in process.stdout:
            line = line.strip()
            match = pattern.search(line)
            if match and duration > 0:
                current_time = int(match.group(1)) / 1_000_000
                pct = min((current_time / duration) * 100, 100.0)
                progress.update(task, completed=pct)

        process.wait()

    if process.returncode != 0:
        err = process.stderr.read()
        console.print(f"\n[bold red]Erro na conversão:[/] {err}")
        raise typer.Exit(code=1)

    elapsed = round(time.time() - start, 1)
    size_mb = round(output_path.stat().st_size / 1_048_576, 2)
    console.print(
        f"\n[bold green]✔ Concluído![/] "
        f"[dim]{output_path}[/]  •  {size_mb} MB  •  {elapsed}s"
    )


def _process_file(
    input_path: Path,
    output: Optional[Path],
    bitrate: str,
    overwrite: bool,
) -> bool:
    if input_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        console.print(f"[yellow]Ignorado[/] {input_path.name} — extensão não suportada.")
        return False

    out_path = output if output else _default_output(input_path)

    if out_path.exists() and not overwrite:
        console.print(
            f"[yellow]Pulando[/] {out_path.name} já existe. "
            "Use [bold]--overwrite[/] para sobrescrever."
        )
        return False

    try:
        metadata = _get_metadata(input_path)
    except typer.BadParameter as exc:
        console.print(f"[bold red]Erro:[/] {exc}")
        return False

    dur = round(metadata["duration"], 1)
    sr = metadata["sample_rate"]
    ch = metadata["channels"]
    console.print(
        f"[bold]{input_path.name}[/]  →  {dur}s  •  {sr}Hz  •  {ch}ch  •  "
        f"codec: {metadata['codec']}"
    )

    try:
        _convert(input_path, out_path, metadata, bitrate)
    except typer.Exit:
        return False

    return True


@app.command()
def convert(
    inputs: list[Path] = typer.Argument(
        ...,
        help="Arquivo(s) ou pasta(s) para converter. Aceita .m4a, .mp4, .ogg e .wav.",
        show_default=False,
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o",
        help="Arquivo de saída (apenas quando um único arquivo é informado).",
    ),
    bitrate: str = typer.Option(
        "192k",
        "--bitrate", "-b",
        help="Bitrate do MP3 de saída (ex: 128k, 192k, 320k).",
    ),
    recursive: bool = typer.Option(
        False,
        "--recursive", "-r",
        help="Processar subpastas recursivamente.",
    ),
    overwrite: bool = typer.Option(
        False,
        "--overwrite",
        help="Sobrescrever arquivos de saída existentes.",
    ),
) -> None:
    """
    Converte arquivos M4A/MP4/OGG/WAV para MP3 localmente usando FFmpeg.
    """
    _check_ffmpeg()

    # Coletar todos os arquivos a processar
    files: list[Path] = []
    for inp in inputs:
        if inp.is_dir():
            pattern = "**/*" if recursive else "*"
            for ext in SUPPORTED_EXTENSIONS:
                files.extend(sorted(inp.glob(f"{pattern}{ext}")))
        elif inp.is_file():
            files.append(inp)
        else:
            console.print(f"[bold red]Não encontrado:[/] {inp}")

    if not files:
        console.print("[yellow]Nenhum arquivo encontrado para converter.[/]")
        raise typer.Exit()

    if output and len(files) > 1:
        console.print(
            "[bold red]Erro:[/] --output só pode ser usado com um único arquivo de entrada."
        )
        raise typer.Exit(code=1)

    console.print(
        Panel(
            f"[bold cyan]Audio Converter CLI[/]\n"
            f"[dim]{len(files)} arquivo(s) • bitrate: {bitrate}[/]",
            expand=False,
        )
    )

    ok = 0
    for i, f in enumerate(files, 1):
        if len(files) > 1:
            console.print(f"\n[dim]({i}/{len(files)})[/]", end=" ")
        out = output if len(files) == 1 else None
        if _process_file(f, out, bitrate, overwrite):
            ok += 1

    console.print(f"\n[bold]Resultado:[/] {ok}/{len(files)} arquivo(s) convertido(s).")
    if ok < len(files):
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
