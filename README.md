# MCP-TW-Cinema

台灣地區限定的電影戲院智能助手，採用新北市官方開放資料，讓 MCP 能夠回答「這附近哪間電影院最多廳？」、「某戲院電話、地址？」、「各區平均廳數？」等在地娛樂問答。支援簡單的區域、關鍵字與廳數過濾。

## 核心資料來源
- **新北市電影院名冊**（JSON API）：`https://data.ntpc.gov.tw/api/datasets/61c99f42-8a90-4adc-9c40-ba9e0ea097aa/json`

## 快速啟動
```bash
cd projects/mcp-tw-cinema
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/server.py
```
> 伺服器會堵塞 stdin/stdout；要中斷可按 Ctrl+C。

## 常用指令
- `pip install -r requirements.txt`：安裝依賴。
- `python src/server.py`：啟動 MCP stdio 伺服器。
- `pytest`：執行單元測試。

## Tool 功能
1. `list_cinemas`：依區域、最低廳數、關鍵字列出戲院清單（含電話、地址）。
2. `cinema_details`：查詢指定名稱的戲院詳情。
3. `top_cinemas`：依廳數排序並可指定區域。
4. `district_summary`：輸出各區戲院數、總廳數、平均廳數。
5. `recommend_cinema`：依關鍵字/區域推薦熱門戲院。

## FAQ
- **為什麼只支援新北市？**
  - 目前資料來源只涵蓋新北，但架構可以容納更多 API，只要資料格式相似。
- **資料更新頻率？**
  - API 由新北市政府公告，實際更新頻率約數月一次。

## Claude Desktop Config 範例
```json
{
  "command": "/Users/simonliuyuwei/clawd/projects/mcp-tw-cinema/.venv/bin/python",
  "args": ["/Users/simonliuyuwei/clawd/projects/mcp-tw-cinema/src/server.py"],
  "transport": "stdio",
  "name": "MCP-TW-Cinema"
}
```

## Dive 設定
(請根據實際路徑調整，以下為建議設定)
```text
Type: stdio
Command: /Users/simonliuyuwei/clawd/projects/mcp-tw-cinema/.venv/bin/python
Args: /Users/simonliuyuwei/clawd/projects/mcp-tw-cinema/src/server.py
```
