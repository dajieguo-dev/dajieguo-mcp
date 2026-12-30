"""离线文本统计。标准输出仅用于 MCP stdio 消息。"""

import json
import sys


INFO = {"name": "text-stats", "version": "0.1.0"}
TOOL = {
    "name": "text_stats",
    "description": "Count Unicode code points, UTF-8 bytes and lines in the supplied text.",
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
    "inputSchema": {
        "type": "object",
        "properties": {"text": {"type": "string", "maxLength": 100000}},
        "required": ["text"],
        "additionalProperties": False,
    },
}


def dispatch(request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
        return {"error": {"code": -32600, "message": "Invalid Request"}}
    if "id" not in request:
        return None

    method = request["method"]
    params = request.get("params", {})
    if method == "server/discover":
        result = {
            "resultType": "complete",
            "supportedVersions": ["2026-07-28"],
            "capabilities": {"tools": {}},
            "_meta": {"io.modelcontextprotocol/serverInfo": INFO},
        }
    elif method == "initialize":
        result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": INFO}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "tools/call":
        args = params.get("arguments") if isinstance(params, dict) else None
        if not isinstance(args, dict) or params.get("name") != TOOL["name"] or set(args) != {"text"}:
            return {"error": {"code": -32602, "message": "Expected text_stats with one text argument"}}
        text = args["text"]
        if not isinstance(text, str) or len(text) > TOOL["inputSchema"]["properties"]["text"]["maxLength"]:
            return {"error": {"code": -32602, "message": "Expected a string of at most 100000 code points"}}
        try:
            size = len(text.encode("utf-8"))
        except UnicodeEncodeError:
            return {"error": {"code": -32602, "message": "Invalid Unicode"}}
        stats = {"code_points": len(text), "utf8_bytes": size, "lines": len(text.splitlines())}
        result = {"content": [{"type": "text", "text": json.dumps(stats)}]}
    else:
        return {"error": {"code": -32601, "message": "Method not found"}}
    return {"result": result}


def main():
    for line in sys.stdin.buffer:
        request_id = None
        try:
            request = json.loads(line)
            if isinstance(request, dict):
                request_id = request.get("id")
            reply = dispatch(request)
        except (ValueError, RecursionError):
            reply = {"error": {"code": -32700, "message": "Parse error"}}
        if reply is not None:
            print(json.dumps({"jsonrpc": "2.0", "id": request_id, **reply}), flush=True)


if __name__ == "__main__":
    main()
