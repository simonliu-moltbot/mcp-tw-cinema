import asyncio
import logging
import os
import sys
from typing import Any, Dict, List, Optional

# Ensure local imports work when running via CLI
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import config

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    import mcp.types as types
    import logic
except ImportError as exc:
    sys.stderr.write(f"[mcp-tw-cinema] Failed to import dependencies: {exc}\n")
    logic = None  # type: ignore
    Server = None  # type: ignore
    stdio_server = None  # type: ignore
    types = None  # type: ignore

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
logger = logging.getLogger("mcp-tw-cinema")

if Server is None or types is None or stdio_server is None or logic is None:
    sys.stderr.write("[mcp-tw-cinema] Required MCP framework or logic module not available.\n")
    sys.exit(1)

server = Server("mcp-tw-cinema")

@server.list_tools()
async def list_tools() -> List[types.Tool]:
    return [
        types.Tool(
            name="list_cinemas",
            description="列出台灣新北市電影戲院，支援區域、最低廳數與關鍵字篩選。",
            inputSchema={
                "type": "object",
                "properties": {
                    "district": {"type": "string", "description": "區域名稱，例如 淡水區。"},
                    "min_screens": {"type": "integer", "minimum": 1, "description": "最低廳數。"},
                    "keyword": {"type": "string", "description": "可在名稱或地址中搜尋的文字。"},
                },
            },
        ),
        types.Tool(
            name="cinema_details",
            description="查詢指定戲院的地址、電話與廳數。",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "完整或部分戲院名稱。"},
                },
                "required": ["name"],
            },
        ),
        types.Tool(
            name="top_cinemas",
            description="依廳數排序，列出前幾名戲院，可指定區域。",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 10, "description": "欲取得的前幾名。"},
                    "district": {"type": "string", "description": "可選區域篩選。"},
                },
            },
        ),
        types.Tool(
            name="district_summary",
            description="提供各區域戲院統計，包含戲院數、總廳數與平均廳數。",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="recommend_cinema",
            description="依關鍵字或區域推薦前幾名戲院，預設依專業廳數排序。",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "可用於搜尋名稱或地址。"},
                    "district": {"type": "string", "description": "指定區域。"},
                    "min_screens": {"type": "integer", "minimum": 0, "description": "最低廳數門檻。"},
                },
            },
        ),
    ]


def _format_cinema_rows(cinemas: List[Dict[str, Any]], title: str) -> str:
    if not cinemas:
        return "沒有符合條件的戲院資料。"
    lines: List[str] = []
    if title:
        lines.append(f"🎬 {title}")
    for cine in cinemas:
        lines.append(
            f"- {cine['name']} ({cine['district'] or '不明區'}) · 廳數 {cine['screens']}\n  {cine['address']} · {cine['tel']}"
        )
    return "\n".join(lines)

@server.call_tool()
async def call_tool(name: str, arguments: Optional[Dict[str, Any]]) -> List[types.TextContent]:
    args = arguments or {}

    try:
        if name == "list_cinemas":
            cinemas = logic.list_cinemas(
                district=args.get("district"),
                min_screens=args.get("min_screens"),
                keyword=args.get("keyword"),
            )
            text = _format_cinema_rows(cinemas, "搜尋結果")
            return [types.TextContent(type="text", text=text)]

        if name == "cinema_details":
            cinema = logic.find_cinema_by_name(args.get("name", ""))
            if not cinema:
                return [types.TextContent(type="text", text="找不到對應的戲院，請確認名稱是否正確。")]
            text = (
                f"🎟️ {cinema['name']}\n"
                f"區域：{cinema['district'] or '不明'} · 廳數：{cinema['screens']}\n"
                f"地址：{cinema['address']}\n"
                f"電話：{cinema['tel']}"
            )
            return [types.TextContent(type="text", text=text)]

        if name == "top_cinemas":
            limit = args.get("limit", config.DEFAULT_TOP_N)
            district = args.get("district")
            cinemas = logic.top_cinemas(limit=limit, district=district)
            text = _format_cinema_rows(cinemas, "廳數排名")
            return [types.TextContent(type="text", text=text)]

        if name == "district_summary":
            summary = logic.district_summary()
            lines = ["📊 各區戲院統計："]
            for district, stats in summary.items():
                lines.append(
                    f"- {district}：{stats['count']} 家 · 總廳數 {stats['total_screens']} · 平均 {stats['avg_screens']} 廳"
                )
            return [types.TextContent(type="text", text="\n".join(lines))]

        if name == "recommend_cinema":
            recommendations = logic.recommend_cinemas(
                keyword=args.get("keyword"),
                district=args.get("district"),
                min_screens=args.get("min_screens", 0),
            )
            text = _format_cinema_rows(recommendations, "推薦名單")
            return [types.TextContent(type="text", text=text)]

        raise ValueError(f"未知的 tool: {name}")
    except Exception as exc:  # pragma: no cover - keep server resilient
        logger.error("Tool %s raised: %s", name, exc, exc_info=True)
        return [types.TextContent(type="text", text=f"發生錯誤：{str(exc)}")]


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:  # pragma: no cover - guard against propagation
        logger.error("Server crashed: %s", exc)
        sys.exit(1)
