# Báo cáo Benchmark Azure AI

**Thời gian tạo:** 2026-03-19 16:41:37 +07  
**Endpoint:** `https://myrs.openai.azure.com/openai/v1`  
**Deployment:** `grok-4-fast-non-reasoning`  
**Số lần chạy/test:** 5  
**Bắt đầu:** 2026-03-19 16:34:47 +07  
**Kết thúc:** 2026-03-19 16:41:37 +07

## Giải thích thuật ngữ

Bảng dưới đây giải thích ý nghĩa của từng cột được sử dụng trong các bảng thống kê của báo cáo.

| Cột                  | Giải thích                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|----------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Cấu hình (Test Case) | Tổ hợp test gồm 3 chiều: phương thức xác thực (api_key / entra_id), chế độ phản hồi (stream / non-stream), và kịch bản (greeting, single_tool, v.v.).                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Lần chạy (Runs)      | Số lần chạy thành công (không lỗi) cho cấu hình đó. Mặc định mỗi cấu hình chạy 5 lần.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| TB (Mean s)          | Thời gian phản hồi trung bình (tính bằng giây). Đối với multi-turn, đây là tổng thời gian của tất cả các lượt trong một lần chạy.                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Min (s)              | Thời gian phản hồi ngắn nhất trong tất cả các lần chạy.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Max (s)              | Thời gian phản hồi dài nhất trong tất cả các lần chạy.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| P50 (s)              | Phân vị thứ 50 (median) — 50% số lần chạy có thời gian nhỏ hơn hoặc bằng giá trị này. P50 phản ánh trải nghiệm **điển hình** của người dùng. Nếu P50 = 2s, nghĩa là một nửa số request hoàn thành trong 2 giây. Dùng P50 để đánh giá hiệu năng trong điều kiện bình thường và để thiết lập kỳ vọng cho đa số người dùng.                                                                                                                                                                                                                                                |
| P95 (s)              | Phân vị thứ 95 — 95% số lần chạy có thời gian nhỏ hơn hoặc bằng giá trị này. P95 phản ánh trải nghiệm **worst-case thực tế** — cứ 20 request thì có 1 request chậm hơn ngưỡng này. Ví dụ: nếu P95 = 5s, nghĩa là 5% request sẽ mất hơn 5 giây. Đây là chỉ số quan trọng nhất cho production vì: (1) SLA thường được định nghĩa theo P95/P99, (2) người dùng ghi nhớ những lần chờ lâu nhất, (3) khoảng cách giữa P50 và P95 cho thấy mức độ ổn định — nếu P95 >> P50, hệ thống có hiện tượng latency spike cần xử lý (scale up, tăng TPM quota, hoặc thêm retry logic). |
| TTFT TB (s)          | Time-to-First-Token trung bình — thời gian từ lúc gửi request đến khi nhận được token đầu tiên. Chỉ có ở chế độ stream. Phản ánh độ trễ mà người dùng cảm nhận trước khi thấy phản hồi bắt đầu xuất hiện.                                                                                                                                                                                                                                                                                                                                                               |
| TTFT P95 (s)         | Phân vị thứ 95 của Time-to-First-Token. Giúp đánh giá trường hợp chậm nhất mà người dùng có thể gặp.                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| TB Prompt Tok        | Số token prompt trung bình — tổng số token trong tin nhắn gửi đi (system prompt + user messages + tool definitions + lịch sử hội thoại).                                                                                                                                                                                                                                                                                                                                                                                                                                |
| TB Compl Tok         | Số token completion trung bình — tổng số token trong phản hồi của model (bao gồm cả nội dung text và tool call arguments).                                                                                                                                                                                                                                                                                                                                                                                                                                              |

## 1. Tổng quan

Bảng dưới đây tóm tắt hiệu năng của từng cấu hình test. Mỗi dòng là một tổ hợp *xác thực × chế độ stream × kịch bản*. Thời gian được tính bằng giây (s); đối với kịch bản multi-turn, thời gian là **tổng tất cả các lượt** trong một lần chạy.

| Cấu hình (Test Case)                |   Lần chạy |   TB (Mean s) |   Min (s) |   Max (s) |   P50 (s) |   P95 (s) | TTFT TB (s)   | TTFT P95 (s)   |   TB Prompt Tok |   TB Compl Tok |
|-------------------------------------|------------|---------------|-----------|-----------|-----------|-----------|---------------|----------------|-----------------|----------------|
| api_key | non-stream | greeting     |          5 |         2.462 |     1.855 |     3.424 |     2.487 |     3.247 | N/A           | N/A            |             681 |            101 |
| api_key | non-stream | multi_tool   |          5 |         3.564 |     2.191 |     7.445 |     2.599 |     6.57  | N/A           | N/A            |             695 |            103 |
| api_key | non-stream | multi_turn   |          5 |        10.044 |     6.512 |    20.183 |     7.515 |    17.877 | N/A           | N/A            |            3692 |            465 |
| api_key | non-stream | single_tool  |          5 |         1.956 |     1.662 |     2.46  |     1.849 |     2.367 | N/A           | N/A            |             696 |             99 |
| api_key | non-stream | single_turn  |          5 |         3.394 |     1.794 |     7.967 |     2.459 |     6.878 | N/A           | N/A            |             717 |            145 |
| api_key | stream | greeting         |          5 |         1.819 |     1.402 |     2.03  |     1.869 |     2.03  | 1.100         | 1.275          |             681 |             95 |
| api_key | stream | multi_tool       |          5 |         1.906 |     1.677 |     2.174 |     1.947 |     2.131 | 1.229         | 1.295          |             695 |            102 |
| api_key | stream | multi_turn       |          5 |        12.719 |     9.19  |    20.088 |    11.804 |    18.635 | 2.885         | 7.831          |            3687 |            452 |
| api_key | stream | single_tool      |          5 |         1.934 |     1.78  |     2.189 |     1.891 |     2.147 | 1.231         | 1.322          |             696 |             93 |
| api_key | stream | single_turn      |          5 |         2.246 |     2.017 |     2.455 |     2.341 |     2.44  | 1.285         | 1.404          |             717 |            135 |
| entra_id | non-stream | greeting    |          5 |         2.059 |     1.59  |     2.987 |     1.944 |     2.796 | N/A           | N/A            |             681 |            102 |
| entra_id | non-stream | multi_tool  |          5 |         1.967 |     1.564 |     2.432 |     1.901 |     2.358 | N/A           | N/A            |             695 |             97 |
| entra_id | non-stream | multi_turn  |          5 |         8.299 |     7.729 |     9.502 |     7.973 |     9.301 | N/A           | N/A            |            3657 |            441 |
| entra_id | non-stream | single_tool |          5 |         1.932 |     1.741 |     2.34  |     1.896 |     2.251 | N/A           | N/A            |             696 |             95 |
| entra_id | non-stream | single_turn |          5 |         2.264 |     2.148 |     2.369 |     2.279 |     2.354 | N/A           | N/A            |             717 |            136 |
| entra_id | stream | greeting        |          5 |         2.603 |     1.95  |     3.167 |     2.518 |     3.133 | 1.475         | 1.892          |             681 |             97 |
| entra_id | stream | multi_tool      |          5 |         2.567 |     2.041 |     3.023 |     2.615 |     3.021 | 1.388         | 1.630          |             695 |            105 |
| entra_id | stream | multi_turn      |          5 |        12.955 |     9.649 |    16.954 |    13.055 |    16.365 | 2.479         | 4.294          |            3670 |            452 |
| entra_id | stream | single_tool     |          5 |         2.603 |     1.914 |     3.92  |     2.27  |     3.671 | 1.552         | 2.541          |             696 |             96 |
| entra_id | stream | single_turn     |          5 |         2.726 |     2.459 |     3.032 |     2.808 |     2.991 | 1.244         | 1.286          |             717 |            147 |

## 2. So sánh phương thức xác thực

So sánh độ trễ trung bình giữa **API Key** và **Entra ID** (Azure AD). API Key gửi key trực tiếp trong header; Entra ID dùng OAuth2 bearer token từ `DefaultAzureCredential`. Sự chênh lệch (nếu có) cho thấy chi phí overhead của việc lấy và xác thực token.

| Xác thực   |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|------------|----------------|-------------------|-------------------|
| api_key    |          4.204 |             1.819 |            12.719 |
| entra_id   |          3.998 |             1.932 |            12.955 |

## 3. So sánh Stream vs Non-Stream

**Non-stream** trả về toàn bộ phản hồi cùng một lúc — tổng thời gian phản ánh thời gian chờ đợi hoàn chỉnh. **Stream** bắt đầu trả về token ngay khi có — thời gian tổng có thể tương tự nhưng *Time-to-First-Token* (TTFT) thấp hơn đáng kể, giúp trải nghiệm người dùng mượt mà hơn.

| Chế độ     |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|------------|----------------|-------------------|-------------------|
| non-stream |          3.794 |             1.932 |            10.044 |
| stream     |          4.408 |             1.819 |            12.955 |

## 4. So sánh các kịch bản

Mỗi kịch bản kiểm tra một khía cạnh khác nhau của LLM:

- **greeting** — Lời chào đơn giản bằng tiếng Việt. Model cần trả lời tự nhiên *mà không* gọi tool nào, dù tool có sẵn.
- **single_tool** — Một yêu cầu kiểm tra số dư. Model cần gọi đúng một tool (`check_account_balance`).
- **multi_tool** — Yêu cầu kiểm tra số dư VÀ giao dịch gần đây. Model cần gọi song song nhiều tool cùng lúc.
- **single_turn** — Hỏi trạng thái giao dịch (tiếng Anh). Một lượt hội thoại duy nhất.
- **multi_turn** — Hội thoại 4 lượt với tool calls. Mô phỏng tương tác hỗ trợ khách hàng thực tế.

| Kịch bản    |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|-------------|----------------|-------------------|-------------------|
| greeting    |          2.236 |             1.819 |             2.603 |
| multi_tool  |          2.501 |             1.906 |             3.564 |
| multi_turn  |         11.004 |             8.299 |            12.955 |
| single_tool |          2.106 |             1.932 |             2.603 |
| single_turn |          2.657 |             2.246 |             3.394 |

## 5. Chi tiết từng lượt — Multi-Turn

Bảng dưới đây cho thấy thời gian xử lý của **từng lượt** (turn) trong các kịch bản multi-turn. Điều này giúp xác định lượt nào chậm nhất — thường là các lượt có nhiều tool calls hoặc context dài.

| Cấu hình (Test Case)                |   Lượt (Turn) |   Lần chạy |   TB (Mean s) |   Min (s) |   Max (s) |   P50 (s) |   P95 (s) | TTFT TB (s)   | TTFT P95 (s)   |   TB Prompt Tok |   TB Compl Tok |
|-------------------------------------|---------------|------------|---------------|-----------|-----------|-----------|-----------|---------------|----------------|-----------------|----------------|
| api_key | non-stream | multi_turn  |             0 |          5 |    1.634 |     1.392 |     2.144 |     1.534 |     2.037 | N/A           |             698 |             83 |
| api_key | non-stream | multi_turn  |             1 |          5 |    3.876 |     1.821 |    11.886 |     1.882 |     9.899 | N/A           |             826 |            135 |
| api_key | non-stream | multi_turn  |             2 |          5 |    2.55  |     1.535 |     4.309 |     2.074 |     4.013 | N/A           |             997 |            117 |
| api_key | non-stream | multi_turn  |             3 |          5 |    1.984 |     1.621 |     2.488 |     1.886 |     2.406 | N/A           |            1170 |            130 |
| api_key | stream | multi_turn      |             0 |          5 |    3.862 |     1.9   |    10.776 |     2.122 |     9.137 | 2.885         |             698 |             81 |
| api_key | stream | multi_turn      |             1 |          5 |    3.133 |     2.533 |     4.777 |     2.824 |     4.394 | 1.573         |             824 |            138 |
| api_key | stream | multi_turn      |             2 |          5 |    3.118 |     2.171 |     4.426 |     2.452 |     4.387 | 1.511         |             998 |            112 |
| api_key | stream | multi_turn      |             3 |          5 |    2.606 |     2.257 |     3.147 |     2.445 |     3.081 | 1.352         |            1167 |            120 |
| entra_id | non-stream | multi_turn |             0 |          5 |    1.782 |     1.435 |     2.654 |     1.618 |     2.464 | N/A           |             698 |             76 |
| entra_id | non-stream | multi_turn |             1 |          5 |    2.215 |     1.851 |     2.487 |     2.284 |     2.474 | N/A           |             819 |            132 |
| entra_id | non-stream | multi_turn |             2 |          5 |    2.094 |     1.898 |     2.295 |     2.097 |     2.267 | N/A           |             987 |            111 |
| entra_id | non-stream | multi_turn |             3 |          5 |    2.208 |     1.973 |     2.345 |     2.3   |     2.343 | N/A           |            1154 |            122 |
| entra_id | stream | multi_turn     |             0 |          5 |    3.589 |     1.953 |     5.732 |     3.264 |     5.573 | 2.479         |             698 |             80 |
| entra_id | stream | multi_turn     |             1 |          5 |    2.821 |     2.239 |     3.851 |     2.628 |     3.648 | 1.428         |             823 |            129 |
| entra_id | stream | multi_turn     |             2 |          5 |    3.293 |     2.242 |     6.959 |     2.423 |     6.066 | 1.952         |             988 |            117 |
| entra_id | stream | multi_turn     |             3 |          5 |    3.251 |     2.182 |     4.569 |     2.792 |     4.476 | 1.728         |            1161 |            126 |

### Trung bình theo lượt (tất cả cấu hình multi-turn)

Bảng tổng hợp dưới đây tính trung bình của từng lượt trên tất cả các cấu hình multi-turn, giúp nhận diện xu hướng chung.

| Lượt   |   Lần chạy |   TB (Mean s) |   P50 (s) |   P95 (s) | TTFT TB (s)   | TTFT P95 (s)   |
|--------|------------|---------------|-----------|-----------|---------------|----------------|
| Lượt 0 |         20 |    2.717 |     1.943 |     5.984 |         2.682 |
| Lượt 1 |         20 |    3.011 |     2.51  |     5.133 |         1.5   |
| Lượt 2 |         20 |    2.764 |     2.303 |     4.553 |         1.732 |
| Lượt 3 |         20 |    2.512 |     2.339 |     4.126 |         1.54  |

## 6. Kết quả chi tiết

<details>
<summary>Nhấn để xem toàn bộ kết quả từng lần chạy</summary>

| Cấu hình (Test Case)                |   Lần chạy |   Lượt |   Thời gian (s) | TTFT (s)   |   Prompt Tok |   Compl Tok | Lỗi   |
|-------------------------------------|------------|--------|-----------------|------------|--------------|-------------|-------|
| api_key | non-stream | greeting     |          1 |      0 |           3.424 | N/A        |          681 |          94 |       |
| api_key | non-stream | greeting     |          2 |      0 |           1.855 | N/A        |          681 |          98 |       |
| api_key | non-stream | greeting     |          3 |      0 |           2.54  | N/A        |          681 |         110 |       |
| api_key | non-stream | greeting     |          4 |      0 |           2.487 | N/A        |          681 |         105 |       |
| api_key | non-stream | greeting     |          5 |      0 |           2.001 | N/A        |          681 |         100 |       |
| api_key | non-stream | single_tool  |          1 |      0 |           1.662 | N/A        |          696 |          85 |       |
| api_key | non-stream | single_tool  |          2 |      0 |           1.849 | N/A        |          696 |          97 |       |
| api_key | non-stream | single_tool  |          3 |      0 |           1.816 | N/A        |          696 |         122 |       |
| api_key | non-stream | single_tool  |          4 |      0 |           1.995 | N/A        |          696 |          82 |       |
| api_key | non-stream | single_tool  |          5 |      0 |           2.46  | N/A        |          696 |         108 |       |
| api_key | non-stream | multi_tool   |          1 |      0 |           2.517 | N/A        |          695 |         106 |       |
| api_key | non-stream | multi_tool   |          2 |      0 |           2.191 | N/A        |          695 |         103 |       |
| api_key | non-stream | multi_tool   |          3 |      0 |           2.599 | N/A        |          695 |         112 |       |
| api_key | non-stream | multi_tool   |          4 |      0 |           3.07  | N/A        |          695 |          98 |       |
| api_key | non-stream | multi_tool   |          5 |      0 |           7.445 | N/A        |          695 |          94 |       |
| api_key | non-stream | single_turn  |          1 |      0 |           7.967 | N/A        |          717 |         133 |       |
| api_key | non-stream | single_turn  |          2 |      0 |           2.52  | N/A        |          717 |         166 |       |
| api_key | non-stream | single_turn  |          3 |      0 |           2.459 | N/A        |          717 |         158 |       |
| api_key | non-stream | single_turn  |          4 |      0 |           1.794 | N/A        |          717 |         120 |       |
| api_key | non-stream | single_turn  |          5 |      0 |           2.229 | N/A        |          717 |         150 |       |
| api_key | non-stream | multi_turn   |          1 |      0 |           1.608 | N/A        |          698 |          86 |       |
| api_key | non-stream | multi_turn   |          1 |      1 |           1.947 | N/A        |          829 |         125 |       |
| api_key | non-stream | multi_turn   |          1 |      2 |           2.074 | N/A        |          990 |         115 |       |
| api_key | non-stream | multi_turn   |          1 |      3 |           1.886 | N/A        |         1161 |         140 |       |
| api_key | non-stream | multi_turn   |          2 |      0 |           1.492 | N/A        |          698 |          82 |       |
| api_key | non-stream | multi_turn   |          2 |      1 |           1.844 | N/A        |          825 |         141 |       |
| api_key | non-stream | multi_turn   |          2 |      2 |           2.83  | N/A        |         1002 |         130 |       |
| api_key | non-stream | multi_turn   |          2 |      3 |           2.488 | N/A        |         1188 |         127 |       |
| api_key | non-stream | multi_turn   |          3 |      0 |           2.144 | N/A        |          698 |          86 |       |
| api_key | non-stream | multi_turn   |          3 |      1 |          11.886 | N/A        |          829 |         133 |       |
| api_key | non-stream | multi_turn   |          3 |      2 |           4.309 | N/A        |          998 |         114 |       |
| api_key | non-stream | multi_turn   |          3 |      3 |           1.844 | N/A        |         1168 |         120 |       |
| api_key | non-stream | multi_turn   |          4 |      0 |           1.534 | N/A        |          698 |          88 |       |
| api_key | non-stream | multi_turn   |          4 |      1 |           1.821 | N/A        |          831 |         144 |       |
| api_key | non-stream | multi_turn   |          4 |      2 |           1.535 | N/A        |         1011 |         112 |       |
| api_key | non-stream | multi_turn   |          4 |      3 |           1.621 | N/A        |         1179 |         126 |       |
| api_key | non-stream | multi_turn   |          5 |      0 |           1.392 | N/A        |          698 |          75 |       |
| api_key | non-stream | multi_turn   |          5 |      1 |           1.882 | N/A        |          818 |         131 |       |
| api_key | non-stream | multi_turn   |          5 |      2 |           2.002 | N/A        |          985 |         115 |       |
| api_key | non-stream | multi_turn   |          5 |      3 |           2.08  | N/A        |         1156 |         135 |       |
| api_key | stream | greeting         |          1 |      0 |           1.402 | 0.575      |          681 |          99 |       |
| api_key | stream | greeting         |          2 |      0 |           2.03  | 1.282      |          681 |         100 |       |
| api_key | stream | greeting         |          3 |      0 |           1.768 | 1.212      |          681 |          83 |       |
| api_key | stream | greeting         |          4 |      0 |           1.869 | 1.246      |          681 |          80 |       |
| api_key | stream | greeting         |          5 |      0 |           2.026 | 1.183      |          681 |         115 |       |
| api_key | stream | single_tool      |          1 |      0 |           2.189 | 1.343      |          696 |          93 |       |
| api_key | stream | single_tool      |          2 |      0 |           1.891 | 1.240      |          696 |          93 |       |
| api_key | stream | single_tool      |          3 |      0 |           1.978 | 1.193      |          696 |          97 |       |
| api_key | stream | single_tool      |          4 |      0 |           1.834 | 1.190      |          696 |          96 |       |
| api_key | stream | single_tool      |          5 |      0 |           1.78  | 1.188      |          696 |          84 |       |
| api_key | stream | multi_tool       |          1 |      0 |           1.958 | 1.237      |          695 |         106 |       |
| api_key | stream | multi_tool       |          2 |      0 |           2.174 | 1.199      |          695 |         119 |       |
| api_key | stream | multi_tool       |          3 |      0 |           1.677 | 1.184      |          695 |          87 |       |
| api_key | stream | multi_tool       |          4 |      0 |           1.776 | 1.217      |          695 |          97 |       |
| api_key | stream | multi_tool       |          5 |      0 |           1.947 | 1.309      |          695 |         100 |       |
| api_key | stream | single_turn      |          1 |      0 |           2.382 | 1.226      |          717 |         159 |       |
| api_key | stream | single_turn      |          2 |      0 |           2.017 | 1.288      |          717 |         123 |       |
| api_key | stream | single_turn      |          3 |      0 |           2.034 | 1.290      |          717 |         115 |       |
| api_key | stream | single_turn      |          4 |      0 |           2.341 | 1.191      |          717 |         149 |       |
| api_key | stream | single_turn      |          5 |      0 |           2.455 | 1.432      |          717 |         131 |       |
| api_key | stream | multi_turn       |          1 |      0 |           2.122 | 1.209      |          698 |          86 |       |
| api_key | stream | multi_turn       |          1 |      1 |           2.86  | 1.201      |          829 |         140 |       |
| api_key | stream | multi_turn       |          1 |      2 |           2.452 | 1.222      |         1005 |         109 |       |
| api_key | stream | multi_turn       |          1 |      3 |           2.257 | 1.220      |         1170 |         122 |       |
| api_key | stream | multi_turn       |          2 |      0 |           1.932 | 1.267      |          698 |          81 |       |
| api_key | stream | multi_turn       |          2 |      1 |           2.824 | 1.232      |          824 |         171 |       |
| api_key | stream | multi_turn       |          2 |      2 |           4.23  | 1.221      |         1031 |         124 |       |
| api_key | stream | multi_turn       |          2 |      3 |           2.818 | 1.242      |         1211 |         130 |       |
| api_key | stream | multi_turn       |          3 |      0 |           2.58  | 1.256      |          698 |         103 |       |
| api_key | stream | multi_turn       |          3 |      1 |           2.668 | 1.305      |          846 |         129 |       |
| api_key | stream | multi_turn       |          3 |      2 |           4.426 | 2.667      |         1011 |         105 |       |
| api_key | stream | multi_turn       |          3 |      3 |           3.147 | 1.593      |         1172 |         115 |       |
| api_key | stream | multi_turn       |          4 |      0 |          10.776 | 9.472      |          698 |          64 |       |
| api_key | stream | multi_turn       |          4 |      1 |           4.777 | 2.922      |          807 |         126 |       |
| api_key | stream | multi_turn       |          4 |      2 |           2.171 | 1.226      |          969 |         109 |       |
| api_key | stream | multi_turn       |          4 |      3 |           2.364 | 1.404      |         1134 |         110 |       |
| api_key | stream | multi_turn       |          5 |      0 |           1.9   | 1.222      |          698 |          72 |       |
| api_key | stream | multi_turn       |          5 |      1 |           2.533 | 1.204      |          815 |         124 |       |
| api_key | stream | multi_turn       |          5 |      2 |           2.312 | 1.220      |          975 |         115 |       |
| api_key | stream | multi_turn       |          5 |      3 |           2.445 | 1.297      |         1146 |         124 |       |
| entra_id | non-stream | greeting    |          1 |      0 |           2.987 | N/A        |          681 |          91 |       |
| entra_id | non-stream | greeting    |          2 |      0 |           1.59  | N/A        |          681 |          84 |       |
| entra_id | non-stream | greeting    |          3 |      0 |           1.74  | N/A        |          681 |         102 |       |
| entra_id | non-stream | greeting    |          4 |      0 |           1.944 | N/A        |          681 |         117 |       |
| entra_id | non-stream | greeting    |          5 |      0 |           2.031 | N/A        |          681 |         116 |       |
| entra_id | non-stream | single_tool |          1 |      0 |           1.741 | N/A        |          696 |          78 |       |
| entra_id | non-stream | single_tool |          2 |      0 |           1.897 | N/A        |          696 |          92 |       |
| entra_id | non-stream | single_tool |          3 |      0 |           1.896 | N/A        |          696 |         103 |       |
| entra_id | non-stream | single_tool |          4 |      0 |           1.785 | N/A        |          696 |          99 |       |
| entra_id | non-stream | single_tool |          5 |      0 |           2.34  | N/A        |          696 |         103 |       |
| entra_id | non-stream | multi_tool  |          1 |      0 |           1.901 | N/A        |          695 |         101 |       |
| entra_id | non-stream | multi_tool  |          2 |      0 |           2.059 | N/A        |          695 |         104 |       |
| entra_id | non-stream | multi_tool  |          3 |      0 |           2.432 | N/A        |          695 |         100 |       |
| entra_id | non-stream | multi_tool  |          4 |      0 |           1.564 | N/A        |          695 |          74 |       |
| entra_id | non-stream | multi_tool  |          5 |      0 |           1.881 | N/A        |          695 |         107 |       |
| entra_id | non-stream | single_turn |          1 |      0 |           2.225 | N/A        |          717 |         132 |       |
| entra_id | non-stream | single_turn |          2 |      0 |           2.148 | N/A        |          717 |         147 |       |
| entra_id | non-stream | single_turn |          3 |      0 |           2.279 | N/A        |          717 |         135 |       |
| entra_id | non-stream | single_turn |          4 |      0 |           2.369 | N/A        |          717 |         138 |       |
| entra_id | non-stream | single_turn |          5 |      0 |           2.297 | N/A        |          717 |         126 |       |
| entra_id | non-stream | multi_turn  |          1 |      0 |           1.5   | N/A        |          698 |          68 |       |
| entra_id | non-stream | multi_turn  |          1 |      1 |           2.424 | N/A        |          811 |         138 |       |
| entra_id | non-stream | multi_turn  |          1 |      2 |           1.898 | N/A        |          985 |         106 |       |
| entra_id | non-stream | multi_turn  |          1 |      3 |           1.973 | N/A        |         1147 |         122 |       |
| entra_id | non-stream | multi_turn  |          2 |      0 |           1.435 | N/A        |          698 |          68 |       |
| entra_id | non-stream | multi_turn  |          2 |      1 |           1.851 | N/A        |          811 |         125 |       |
| entra_id | non-stream | multi_turn  |          2 |      2 |           2.097 | N/A        |          972 |         108 |       |
| entra_id | non-stream | multi_turn  |          2 |      3 |           2.345 | N/A        |         1136 |         120 |       |
| entra_id | non-stream | multi_turn  |          3 |      0 |           2.654 | N/A        |          698 |         110 |       |
| entra_id | non-stream | multi_turn  |          3 |      1 |           2.487 | N/A        |          853 |         130 |       |
| entra_id | non-stream | multi_turn  |          3 |      2 |           2.028 | N/A        |         1019 |         102 |       |
| entra_id | non-stream | multi_turn  |          3 |      3 |           2.334 | N/A        |         1177 |         118 |       |
| entra_id | non-stream | multi_turn  |          4 |      0 |           1.705 | N/A        |          698 |          69 |       |
| entra_id | non-stream | multi_turn  |          4 |      1 |           2.029 | N/A        |          812 |         127 |       |
| entra_id | non-stream | multi_turn  |          4 |      2 |           2.154 | N/A        |          975 |         116 |       |
| entra_id | non-stream | multi_turn  |          4 |      3 |           2.085 | N/A        |         1147 |         125 |       |
| entra_id | non-stream | multi_turn  |          5 |      0 |           1.618 | N/A        |          698 |          65 |       |
| entra_id | non-stream | multi_turn  |          5 |      1 |           2.284 | N/A        |          808 |         139 |       |
| entra_id | non-stream | multi_turn  |          5 |      2 |           2.295 | N/A        |          983 |         122 |       |
| entra_id | non-stream | multi_turn  |          5 |      3 |           2.3   | N/A        |         1161 |         126 |       |
| entra_id | stream | greeting        |          1 |      0 |           2.997 | 1.784      |          681 |          88 |       |
| entra_id | stream | greeting        |          2 |      0 |           3.167 | 1.919      |          681 |          87 |       |
| entra_id | stream | greeting        |          3 |      0 |           1.95  | 1.225      |          681 |          85 |       |
| entra_id | stream | greeting        |          4 |      0 |           2.518 | 1.235      |          681 |         112 |       |
| entra_id | stream | greeting        |          5 |      0 |           2.383 | 1.211      |          681 |         115 |       |
| entra_id | stream | single_tool     |          1 |      0 |           2.27  | 1.243      |          696 |         104 |       |
| entra_id | stream | single_tool     |          2 |      0 |           2.239 | 1.208      |          696 |         102 |       |
| entra_id | stream | single_tool     |          3 |      0 |           2.674 | 1.228      |          696 |         114 |       |
| entra_id | stream | single_tool     |          4 |      0 |           3.92  | 2.866      |          696 |          78 |       |
| entra_id | stream | single_tool     |          5 |      0 |           1.914 | 1.213      |          696 |          81 |       |
| entra_id | stream | multi_tool      |          1 |      0 |           3.023 | 1.438      |          695 |         114 |       |
| entra_id | stream | multi_tool      |          2 |      0 |           2.041 | 1.209      |          695 |          95 |       |
| entra_id | stream | multi_tool      |          3 |      0 |           2.143 | 1.316      |          695 |          98 |       |
| entra_id | stream | multi_tool      |          4 |      0 |           2.615 | 1.296      |          695 |         107 |       |
| entra_id | stream | multi_tool      |          5 |      0 |           3.014 | 1.678      |          695 |         110 |       |
| entra_id | stream | single_turn     |          1 |      0 |           3.032 | 1.288      |          717 |         154 |       |
| entra_id | stream | single_turn     |          2 |      0 |           2.808 | 1.278      |          717 |         163 |       |
| entra_id | stream | single_turn     |          3 |      0 |           2.459 | 1.250      |          717 |         128 |       |
| entra_id | stream | single_turn     |          4 |      0 |           2.506 | 1.189      |          717 |         130 |       |
| entra_id | stream | single_turn     |          5 |      0 |           2.826 | 1.214      |          717 |         160 |       |
| entra_id | stream | multi_turn      |          1 |      0 |           4.936 | 3.480      |          698 |          87 |       |
| entra_id | stream | multi_turn      |          1 |      1 |           2.835 | 1.230      |          830 |         139 |       |
| entra_id | stream | multi_turn      |          1 |      2 |           2.492 | 1.243      |         1005 |         106 |       |
| entra_id | stream | multi_turn      |          1 |      3 |           2.792 | 1.225      |         1167 |         124 |       |
| entra_id | stream | multi_turn      |          2 |      0 |           1.953 | 1.299      |          698 |          64 |       |
| entra_id | stream | multi_turn      |          2 |      1 |           2.239 | 1.246      |          807 |         111 |       |
| entra_id | stream | multi_turn      |          2 |      2 |           2.349 | 1.236      |          954 |         105 |       |
| entra_id | stream | multi_turn      |          2 |      3 |           4.569 | 2.829      |         1115 |         120 |       |
| entra_id | stream | multi_turn      |          3 |      0 |           5.732 | 4.498      |          698 |          71 |       |
| entra_id | stream | multi_turn      |          3 |      1 |           3.851 | 2.103      |          814 |         118 |       |
| entra_id | stream | multi_turn      |          3 |      2 |           2.242 | 1.218      |          968 |         117 |       |
| entra_id | stream | multi_turn      |          3 |      3 |           2.182 | 1.199      |         1141 |         118 |       |
| entra_id | stream | multi_turn      |          4 |      0 |           2.062 | 1.302      |          698 |          88 |       |
| entra_id | stream | multi_turn      |          4 |      1 |           2.555 | 1.327      |          831 |         138 |       |
| entra_id | stream | multi_turn      |          4 |      2 |           2.423 | 1.221      |         1005 |         132 |       |
| entra_id | stream | multi_turn      |          4 |      3 |           2.609 | 1.238      |         1193 |         133 |       |
| entra_id | stream | multi_turn      |          5 |      0 |           3.264 | 1.817      |          698 |          91 |       |
| entra_id | stream | multi_turn      |          5 |      1 |           2.628 | 1.233      |          834 |         138 |       |
| entra_id | stream | multi_turn      |          5 |      2 |           6.959 | 4.843      |         1008 |         125 |       |
| entra_id | stream | multi_turn      |          5 |      3 |           4.103 | 2.147      |         1189 |         137 |       |

</details>
