import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


def new_fro(path: Path) -> Path:
    if path.suffix.lower() != ".fro":
        path = path.with_name(path.name + ".fro")

    document = {
        "format": "friday.fro",
        "version": 1,
        "id": uuid4().hex,
        "title": path.stem,
        "created_at": datetime.now(UTC).isoformat(),
        "answer": "",
        "flow": {"nodes": {}, "edges": []},
    }
    content = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    with path.open("x", encoding="utf-8") as output:
        output.write(content)
    return path


def add_node(path: Path, name: str, prompt: str, inputs: list[str]) -> str:
    if not name.strip() or not prompt.strip():
        raise ValueError("name and prompt must contain text")
    path = path.resolve(strict=True)
    pending = path.with_name(path.name + ".pending")
    # A single staging file keeps two additions from overwriting each other.
    try:
        output = pending.open("x", encoding="utf-8")
    except FileExistsError:
        raise ValueError(f"pending edit exists: {pending}") from None

    try:
        with output:
            document = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(document, dict) or document.get("format") != "friday.fro" or document.get("version") != 1:
                raise ValueError("expected a version 1 friday.fro file")
            flow = document.get("flow")
            if not isinstance(flow, dict) or not isinstance(flow.get("nodes"), dict) or not isinstance(flow.get("edges"), list):
                raise ValueError("expected flow.nodes to be an object and flow.edges to be a list")
            nodes = flow["nodes"]
            inputs = list(dict.fromkeys(inputs))
            for upstream in inputs:
                if upstream not in nodes:
                    raise ValueError(f"unknown input node: {upstream}")

            node_id = uuid4().hex
            nodes[node_id] = {
                "id": node_id,
                "name": name,
                "prompt": prompt,
                "inputs": inputs,
                "code": None,
                "result": None,
            }
            flow["edges"].extend({"from": upstream, "to": node_id} for upstream in inputs)
            json.dump(document, output, ensure_ascii=False, indent=2)
            output.write("\n")
        pending.chmod(path.stat().st_mode)
        pending.replace(path)
    except BaseException:
        pending.unlink(missing_ok=True)
        raise
    return node_id


def main():
    parser = argparse.ArgumentParser(prog="fro")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("hello", help="Print hello")
    commands.add_parser("help", help="Show available commands")
    new = commands.add_parser("new", help="Create an empty .fro file")
    new.add_argument("file", type=Path, nargs="?", default=Path("Untitled.fro"),
                     help="File to create (default: Untitled.fro)")
    add = commands.add_parser("add", help="Add to an existing .fro file")
    additions = add.add_subparsers(required=True)
    node = additions.add_parser(
        "node", help="Add a node and print its ID",
        description="Add a node and print its generated ID. Every node has six mandatory "
                    "fields: id, name, prompt, inputs, code, and result. Without --input, "
                    "inputs is empty. Both code and result start as null.",
    )
    node.add_argument("file", type=Path, help="Existing .fro file to update")
    node.add_argument("--name", required=True, help="Display name for the node")
    node.add_argument("--prompt", required=True, help="Question or instruction for the node")
    node.add_argument("--input", dest="inputs", action="append", default=[], metavar="ID",
                      help="Existing upstream node ID; repeat for each incoming edge")
    args = parser.parse_args()
    if args.command == "help":
        parser.print_help()
    elif args.command == "hello":
        print("hello")
    elif args.command == "new":
        try:
            path = new_fro(args.file)
        except FileExistsError as error:
            new.exit(1, f"fro new: file already exists: {error.filename}\n")
        except (OSError, ValueError) as error:
            new.exit(1, f"fro new: {error}\n")
        print(path)
    elif args.command == "add":
        try:
            node_id = add_node(args.file, args.name, args.prompt, args.inputs)
        except (OSError, ValueError) as error:
            node.exit(1, f"fro add node: {error}\n")
        print(node_id)
