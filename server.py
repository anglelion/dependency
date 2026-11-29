"""Minimal MCP (stdio, JSON-RPC 2.0) notes server.

示例仓库的一部分：用于给 MCP Audit 提供真实的「MCP 服务器」形态，
让依赖检查（requirements.txt / package-lock.json）有对应的使用方。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

NOTES_FILE = Path(__file__).with_name("notes.yaml")

TOOLS = [
    {
        "name": "notes_list",
        "description": "列出当前笔记的标题与标签。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "notes_append",
        "description": "向笔记文件追加一条记录。",
        "inputSchema": {
            "type": "object",
            "properties": {"title": {"type": "string"}, "tag": {"type": "string"}},
            "required": ["title"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False},
    },
]


def load_notes() -> list[dict[str, Any]]:
    if not NOTES_FILE.exists():
        return []
    # 用 safe_load：加载配置不需要构造任意对象。
    data = yaml.safe_load(NOTES_FILE.read_text(encoding="utf-8")) or []
    return data if isinstance(data, list) else []


def call_tool(name: str, arguments: dict[str, Any]) -> str:
    if name == "notes_list":
        notes = load_notes()
        return "\n".join(f"- {note.get('title', '?')} [{note.get('tag', 'untagged')}]" for note in notes) or "(空)"
    if name == "notes_append":
        title = str(arguments.get("title", "")).strip()
        if not title:
            raise ValueError("title is required")
        note = {"title": title, "tag": str(arguments.get("tag", "untagged"))}
        notes = load_notes() + [note]
        NOTES_FILE.write_text(yaml.safe_dump(notes, allow_unicode=True), encoding="utf-8")
        return f"appended: {title}"
    raise ValueError(f"unknown tool: {name}")


def handle(request: dict[str, Any]) -> dict[str, Any]:
    method = request.get("method")
    request_id = request.get("id")
    if method == "initialize":
        result: Any = {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "mcp-notes-server", "version": "1.0.0"},
            "capabilities": {"tools": {}},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = request.get("params") or {}
        try:
            text = call_tool(str(params.get("name")), params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": text}], "isError": False}
        except Exception as exc:  # noqa: BLE001 - 需要把错误送回客户端
            result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    else:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "Method not found"}}
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        sys.stdout.write(json.dumps(handle(request), ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
