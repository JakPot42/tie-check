"""cli.py -- tiecheck command-line interface.

Commands:
  vet QUERY   run vetting on a researcher (bundled demo names/ids; --live queries OpenAlex)
  demo        run every bundled synthetic demo case
  lists       show the risk-list sources and their authority labels
  scope       print the tool's scope and the standing framing disclaimer

Every command prints the standing SCOPE_DISCLAIMER. ASCII-safe output for Windows cp1252.
"""
from __future__ import annotations

import datetime
import json as _json

import click
from rich.console import Console

import config
import disclaimers
import seed_data
from graph import build as graph_build
from pipeline import run_vetting
from report.render import render_text, to_json

console = Console()


def _today() -> str:
    return datetime.date.today().isoformat()


def _scope_banner() -> None:
    console.print(f"[dim]{disclaimers.SCOPE_DISCLAIMER}[/dim]")
    console.print(f"[dim]Scope: {config.MVP_SCOPE}. DEMO_MODE={config.DEMO_MODE}.[/dim]\n")


@click.group()
def cli() -> None:
    """tiecheck -- documented institutional ties matched to public risk lists. Never a verdict
    about a person."""


@cli.command()
@click.argument("query")
@click.option("--live", is_flag=True, help="Query OpenAlex/live lists instead of bundled demo data.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON (report + graph; disclaimers included).")
def vet(query: str, live: bool, as_json: bool) -> None:
    """Run vetting on a researcher by name or OpenAlex id."""
    demo_mode = not live
    if not as_json:
        _scope_banner()
    try:
        report = run_vetting(query, _today(), demo_mode=demo_mode)
    except Exception as exc:
        raise click.ClickException(str(exc))
    if as_json:
        click.echo(_json.dumps({"report": to_json(report), "graph": graph_build.to_json(report)},
                               indent=2))
    else:
        # markup=False: the report body is preformatted plain text; its literal "[very high
        # risk]" / "[allied think tank]" brackets must never be parsed as Rich markup.
        console.print(render_text(report), markup=False)


@cli.command()
def demo() -> None:
    """Run every bundled synthetic demo case."""
    _scope_banner()
    for rid in seed_data.all_ids():
        report = run_vetting(rid, _today(), demo_mode=True)
        console.print(render_text(report), markup=False)
        console.print("\n" + "=" * 74 + "\n")


@cli.command()
def lists() -> None:
    """Show the risk-list sources and their authority labels."""
    _scope_banner()
    for list_id, meta in config.RISK_LISTS.items():
        primary = "primary" if list_id in ("BIS_ENTITY", "OFAC_SDN") else "secondary"
        # markup=False: authority strings like "allied think tank" must not be parsed as Rich markup.
        console.print(f"{meta['name']}  --  {meta['authority']} ({primary})", markup=False)
        console.print(f"  {meta['url']}\n", markup=False)


@cli.command()
def scope() -> None:
    """Print the tool's scope and standing framing disclaimer."""
    console.print(disclaimers.SCOPE_DISCLAIMER)
    console.print(f"\nScope: {config.MVP_SCOPE}.")
    console.print(f"MVP tie types: {', '.join(config.MVP_TIE_TYPES)} (patent-assignment deferred).")


if __name__ == "__main__":
    cli()
