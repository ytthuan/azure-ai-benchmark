# Custom Prompt, Tools & Tool Handlers

Đặt các file tùy chỉnh vào thư mục này để benchmark với system prompt và bộ
tools của riêng bạn.  Chương trình tự động phát hiện file theo tên — không cần
cấu hình biến môi trường.

Place custom files in this folder to benchmark with your own system prompt and
tool set.  The program auto-detects files by name — no environment variables needed.

---

## Cấu trúc thư mục / Folder Structure

```
custom/
├── system_prompt.txt          # (Tùy chọn) Thay thế system prompt mặc định
├── tools.json                 # (Tùy chọn) Thay thế tool definitions mặc định
├── tool_handlers.py           # (Tùy chọn) Xử lý tool calls trong multi-turn
├── tools.example.json         # Ví dụ tool definitions (committed, không bị xoá)
└── tool_handlers.example.py   # Ví dụ tool handler (committed, không bị xoá)
```

Tất cả file đều **tùy chọn** — nếu không có, chương trình dùng giá trị mặc định.

---

## 1. `system_prompt.txt` — Custom System Prompt

File văn bản thuần (plain text).  Nội dung thay thế hoàn toàn system prompt
mặc định (PayAssist24).

**Ví dụ:**

```text
# ROLE
You are TechHelper, a technical support agent for ACME Corp.

# GUIDELINES
- Respond in Vietnamese by default.
- Keep answers concise — 2-3 sentences for simple questions.
- Use tools when the user asks about specific orders or accounts.

# IMPORTANT RULES
- NEVER fabricate order data.
- Stay within ACME Corp technical support scope.
```

---

## 2. `tools.json` — Custom Tool Definitions

Mảng JSON theo chuẩn [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling).

**Yêu cầu định dạng:**
- Mảng JSON `[...]` (không phải object)
- Mỗi phần tử có `"type": "function"` và `"function": {name, description, parameters}`
- `parameters` dùng JSON Schema

Xem `tools.example.json` để tham khảo.

---

## 3. `tool_handlers.py` — Tool Call Handlers

File Python định nghĩa hàm `handle_tool_call` để xử lý tool calls trong kịch
bản multi-turn.  Khi model gọi tool, hàm này trả về kết quả giả lập.

**Yêu cầu:**
- File phải định nghĩa hàm: `def handle_tool_call(name: str, arguments: dict) -> dict`
- `name` — tên tool mà model gọi (ví dụ: `"lookup_order"`)
- `arguments` — dict chứa tham số đã parse từ JSON
- Trả về dict sẽ được serialize thành JSON làm tool result

Xem `tool_handlers.example.py` để tham khảo.

**Lưu ý:** Nếu không có `tool_handlers.py`, kịch bản multi-turn sẽ dùng kết
quả giả lập mặc định (chỉ hoạt động với bộ tools PayAssist24 mặc định).

---

## Khi nào cần file nào?

| Kịch bản | system_prompt.txt | tools.json | tool_handlers.py |
|-----------|:-:|:-:|:-:|
| Chỉ đổi prompt, giữ tools mặc định | ✅ | — | — |
| Đổi cả prompt và tools | ✅ | ✅ | — (single-turn OK) |
| Multi-turn với custom tools | ✅ | ✅ | ✅ |
