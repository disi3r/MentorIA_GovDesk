"""Command-line interface: ``govdesk chat | ask | serve | eval | stats | audit-verify``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .agent import SAMPLE_DATA, GovDeskAgent
from .audit import read_events, verify
from .evaluation import evaluate
from .llm import provider_from_env
from .server import serve
from .stats import render, summarize


def _agent(args: argparse.Namespace) -> GovDeskAgent:
    return GovDeskAgent.from_directory(
        data_dir=args.data, audit_path=args.audit_log, tickets_path=args.tickets, provider=provider_from_env()
    )


def _chat(args: argparse.Namespace) -> int:
    agent = _agent(args)
    session = agent.new_session_id()
    print(agent.handle(session, "hola").text)
    print("\n(Ctrl+D o «salir» para terminar)\n")
    state = "idle"
    while True:
        try:
            message = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if state == "idle" and message.lower() in {"salir", "exit"}:
            return 0
        reply = agent.handle(session, message)
        state = reply.state
        print(f"\n{reply.text}\n")


def _ask(args: argparse.Namespace) -> int:
    reply = _agent(args).handle("cli", args.question)
    print(json.dumps(reply.as_dict(), ensure_ascii=False, indent=2) if args.json else reply.text)
    return 0


def _serve(args: argparse.Namespace) -> int:
    server = serve(_agent(args), args.host, args.port)
    print(f"GovDesk en http://{args.host}:{args.port}  (Ctrl+C para detener)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def _eval(args: argparse.Namespace) -> int:
    report = evaluate(_agent(args).knowledge, args.golden)
    print(report.summary())
    return 0 if not report.failures or args.no_fail else 1


def _stats(args: argparse.Namespace) -> int:
    summary = summarize(read_events(args.log))
    print(json.dumps(summary, ensure_ascii=False, indent=2) if args.json else render(summary))
    return 0


def _audit_verify(args: argparse.Namespace) -> int:
    events = read_events(args.log)
    ok, problem = verify(events)
    print(f"OK: {len(events)} events, chain intact" if ok else f"BROKEN: {problem}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="govdesk", description=__doc__)
    parser.add_argument("--version", action="version", version=f"govdesk {__version__}")
    parser.add_argument(
        "--data", type=Path, default=SAMPLE_DATA, help="municipality data directory (default: fictional Villa Ejemplo)"
    )
    parser.add_argument("--audit-log", type=Path, help="append audit events to this JSONL file")
    parser.add_argument("--tickets", type=Path, help="persist mock tickets to this JSON file")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("chat", help="interactive conversation in the terminal").set_defaults(run=_chat)

    ask = commands.add_parser("ask", help="answer a single question")
    ask.add_argument("question")
    ask.add_argument("--json", action="store_true")
    ask.set_defaults(run=_ask)

    web = commands.add_parser("serve", help="HTTP API and chat page")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8000)
    web.set_defaults(run=_serve)

    ev = commands.add_parser("eval", help="score retrieval and abstention on a golden set")
    ev.add_argument("golden", type=Path)
    ev.add_argument("--no-fail", action="store_true", help="exit 0 even if some cases fail")
    ev.set_defaults(run=_eval)

    st = commands.add_parser("stats", help="demand and friction statistics from an audit log")
    st.add_argument("log", type=Path)
    st.add_argument("--json", action="store_true")
    st.set_defaults(run=_stats)

    av = commands.add_parser("audit-verify", help="check the hash chain of an audit log")
    av.add_argument("log", type=Path)
    av.set_defaults(run=_audit_verify)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
