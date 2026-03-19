# Báo cáo Benchmark Azure AI

**Thời gian tạo:** 2026-03-19 16:33:48 +07  
**Endpoint:** `https://myrs.openai.azure.com/openai/v1`  
**Deployment:** `grok-4-fast-non-reasoning`  
**Số lần chạy/test:** 5  
**Bắt đầu:** 2026-03-19 16:27:54 +07  
**Kết thúc:** 2026-03-19 16:33:48 +07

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
| api_key | non-stream | greeting     |          5 |         1.901 |     1.652 |     2.482 |     1.783 |     2.369 | N/A           | N/A            |            1027 |             96 |
| api_key | non-stream | multi_tool   |          5 |         2.061 |     1.251 |     4.584 |     1.337 |     4.041 | N/A           | N/A            |            1041 |             71 |
| api_key | non-stream | multi_turn   |          5 |         9.918 |     6.06  |    17.094 |     8.712 |    15.768 | N/A           | N/A            |            5397 |            370 |
| api_key | non-stream | single_tool  |          5 |         1.653 |     1.366 |     1.787 |     1.71  |     1.781 | N/A           | N/A            |            1042 |             75 |
| api_key | non-stream | single_turn  |          5 |         1.957 |     1.517 |     2.638 |     1.892 |     2.501 | N/A           | N/A            |            1063 |             88 |
| api_key | stream | greeting         |          5 |         1.734 |     1.102 |     2.13  |     1.814 |     2.096 | 1.101         | 1.267          |            1027 |             91 |
| api_key | stream | multi_tool       |          5 |         2.098 |     1.579 |     2.831 |     1.874 |     2.775 | 1.509         | 1.638          |            1041 |             76 |
| api_key | stream | multi_turn       |          5 |         9.651 |     9.024 |    11.12  |     9.249 |    10.834 | 1.400         | 1.734          |            5384 |            370 |
| api_key | stream | single_tool      |          5 |         1.832 |     1.596 |     2.177 |     1.716 |     2.142 | 1.263         | 1.334          |            1042 |             78 |
| api_key | stream | single_turn      |          5 |         3.529 |     2.066 |     6.987 |     2.144 |     6.459 | 2.282         | 4.745          |            1063 |             87 |
| entra_id | non-stream | greeting    |          5 |         2.22  |     1.641 |     2.941 |     1.903 |     2.936 | N/A           | N/A            |            1027 |             97 |
| entra_id | non-stream | multi_tool  |          5 |         2.172 |     1.326 |     3.91  |     1.988 |     3.527 | N/A           | N/A            |            1041 |             89 |
| entra_id | non-stream | multi_turn  |          5 |         6.195 |     4.907 |     7.29  |     6.753 |     7.243 | N/A           | N/A            |            5427 |            415 |
| entra_id | non-stream | single_tool |          5 |         2.171 |     1.599 |     3.277 |     1.932 |     3.077 | N/A           | N/A            |            1042 |             71 |
| entra_id | non-stream | single_turn |          5 |         2.105 |     1.48  |     3.822 |     1.676 |     3.47  | N/A           | N/A            |            1063 |             85 |
| entra_id | stream | greeting        |          5 |         2.63  |     1.753 |     4.699 |     2.164 |     4.274 | 1.530         | 2.791          |            1027 |             89 |
| entra_id | stream | multi_tool      |          5 |         2.139 |     1.879 |     2.592 |     2.08  |     2.496 | 1.390         | 1.600          |            1041 |             89 |
| entra_id | stream | multi_turn      |          5 |         9.611 |     7.975 |    12.276 |     9.034 |    11.878 | 1.273         | 1.400          |            5370 |            371 |
| entra_id | stream | single_tool     |          5 |         3.185 |     1.821 |     4.526 |     3.385 |     4.438 | 2.070         | 3.097          |            1042 |             82 |
| entra_id | stream | single_turn     |          5 |         2.062 |     1.827 |     2.512 |     1.935 |     2.443 | 1.229         | 1.282          |            1063 |             86 |

## 2. So sánh phương thức xác thực

So sánh độ trễ trung bình giữa **API Key** và **Entra ID** (Azure AD). API Key gửi key trực tiếp trong header; Entra ID dùng OAuth2 bearer token từ `DefaultAzureCredential`. Sự chênh lệch (nếu có) cho thấy chi phí overhead của việc lấy và xác thực token.

| Xác thực   |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|------------|----------------|-------------------|-------------------|
| api_key    |          3.633 |             1.653 |             9.918 |
| entra_id   |          3.449 |             2.062 |             9.611 |

## 3. So sánh Stream vs Non-Stream

**Non-stream** trả về toàn bộ phản hồi cùng một lúc — tổng thời gian phản ánh thời gian chờ đợi hoàn chỉnh. **Stream** bắt đầu trả về token ngay khi có — thời gian tổng có thể tương tự nhưng *Time-to-First-Token* (TTFT) thấp hơn đáng kể, giúp trải nghiệm người dùng mượt mà hơn.

| Chế độ     |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|------------|----------------|-------------------|-------------------|
| non-stream |          3.235 |             1.653 |             9.918 |
| stream     |          3.847 |             1.734 |             9.651 |

## 4. So sánh các kịch bản

Mỗi kịch bản kiểm tra một khía cạnh khác nhau của LLM:

- **greeting** — Lời chào đơn giản bằng tiếng Việt. Model cần trả lời tự nhiên *mà không* gọi tool nào, dù tool có sẵn.
- **single_tool** — Một yêu cầu kiểm tra số dư. Model cần gọi đúng một tool (`check_account_balance`).
- **multi_tool** — Yêu cầu kiểm tra số dư VÀ giao dịch gần đây. Model cần gọi song song nhiều tool cùng lúc.
- **single_turn** — Hỏi trạng thái giao dịch (tiếng Anh). Một lượt hội thoại duy nhất.
- **multi_turn** — Hội thoại 4 lượt với tool calls. Mô phỏng tương tác hỗ trợ khách hàng thực tế.

| Kịch bản    |   TB chung (s) |   TB tốt nhất (s) |   TB kém nhất (s) |
|-------------|----------------|-------------------|-------------------|
| greeting    |          2.121 |             1.734 |             2.63  |
| multi_tool  |          2.118 |             2.061 |             2.172 |
| multi_turn  |          8.844 |             6.195 |             9.918 |
| single_tool |          2.21  |             1.653 |             3.185 |
| single_turn |          2.413 |             1.957 |             3.529 |

## 5. Chi tiết từng lượt — Multi-Turn

Bảng dưới đây cho thấy thời gian xử lý của **từng lượt** (turn) trong các kịch bản multi-turn. Điều này giúp xác định lượt nào chậm nhất — thường là các lượt có nhiều tool calls hoặc context dài.

| Cấu hình (Test Case)                |   Lượt (Turn) |   Lần chạy |   TB (Mean s) |   Min (s) |   Max (s) |   P50 (s) |   P95 (s) | TTFT TB (s)   | TTFT P95 (s)   |   TB Prompt Tok |   TB Compl Tok |
|-------------------------------------|---------------|------------|---------------|-----------|-----------|-----------|-----------|---------------|----------------|-----------------|----------------|
| api_key | non-stream | multi_turn  |             0 |          5 |    2.53  |     1.531 |     4.514 |     2.038 |     4.117 | N/A           |            1044 |             98 |
| api_key | non-stream | multi_turn  |             1 |          5 |    1.444 |     0.843 |     3.39  |     0.957 |     2.94  | N/A           |            1214 |             36 |
| api_key | non-stream | multi_turn  |             2 |          5 |    1.69  |     1.001 |     2.703 |     1.703 |     2.552 | N/A           |            1364 |             70 |
| api_key | non-stream | multi_turn  |             3 |          5 |    4.254 |     1.64  |     8.735 |     2.43  |     8.242 | N/A           |            1774 |            166 |
| api_key | stream | multi_turn      |             0 |          5 |    2.521 |     1.993 |     3.069 |     2.421 |     3.042 | 1.400         |            1044 |             94 |
| api_key | stream | multi_turn      |             1 |          5 |    1.766 |     1.551 |     2.277 |     1.676 |     2.163 | 1.693         |            1210 |             36 |
| api_key | stream | multi_turn      |             2 |          5 |    2.246 |     1.856 |     2.946 |     2.256 |     2.819 | 1.695         |            1360 |             70 |
| api_key | stream | multi_turn      |             3 |          5 |    3.118 |     2.827 |     3.709 |     3.041 |     3.604 | 2.901         |            1770 |            170 |
| entra_id | non-stream | multi_turn |             0 |          5 |    1.736 |     1.364 |     2.245 |     1.719 |     2.153 | N/A           |            1044 |            108 |
| entra_id | non-stream | multi_turn |             1 |          5 |    0.869 |     0.712 |     0.976 |     0.932 |     0.967 | N/A           |            1224 |             36 |
| entra_id | non-stream | multi_turn |             2 |          5 |    1.091 |     0.942 |     1.236 |     1.067 |     1.224 | N/A           |            1374 |             70 |
| entra_id | non-stream | multi_turn |             3 |          5 |    2.499 |     1.535 |     3.186 |     2.975 |     3.181 | N/A           |            1784 |            201 |
| entra_id | stream | multi_turn     |             0 |          5 |    2.126 |     1.843 |     2.759 |     2.06  |     2.63  | 1.273         |            1044 |             89 |
| entra_id | stream | multi_turn     |             1 |          5 |    1.707 |     1.498 |     2.182 |     1.574 |     2.095 | 1.638         |            1205 |             36 |
| entra_id | stream | multi_turn     |             2 |          5 |    1.872 |     1.784 |     1.989 |     1.814 |     1.988 | 1.496         |            1355 |             70 |
| entra_id | stream | multi_turn     |             3 |          5 |    3.908 |     2.819 |     5.55  |     3.358 |     5.423 | 3.789         |            1765 |            176 |

### Trung bình theo lượt (tất cả cấu hình multi-turn)

Bảng tổng hợp dưới đây tính trung bình của từng lượt trên tất cả các cấu hình multi-turn, giúp nhận diện xu hướng chung.

| Lượt   |   Lần chạy |   TB (Mean s) |   P50 (s) |   P95 (s) | TTFT TB (s)   | TTFT P95 (s)   |
|--------|------------|---------------|-----------|-----------|---------------|----------------|
| Lượt 0 |         20 |    2.228 |     2.049 |     3.142 |         1.337 |
| Lượt 1 |         20 |    1.446 |     1.515 |     2.332 |         1.666 |
| Lượt 2 |         20 |    1.725 |     1.799 |     2.715 |         1.596 |
| Lượt 3 |         20 |    3.445 |     3.008 |     6.395 |         3.345 |

## 6. Kết quả chi tiết

<details>
<summary>Nhấn để xem toàn bộ kết quả từng lần chạy</summary>

| Cấu hình (Test Case)                |   Lần chạy |   Lượt |   Thời gian (s) | TTFT (s)   |   Prompt Tok |   Compl Tok | Lỗi   |
|-------------------------------------|------------|--------|-----------------|------------|--------------|-------------|-------|
| api_key | non-stream | greeting     |          1 |      0 |           2.482 | N/A        |         1027 |          94 |       |
| api_key | non-stream | greeting     |          2 |      0 |           1.917 | N/A        |         1027 |          93 |       |
| api_key | non-stream | greeting     |          3 |      0 |           1.652 | N/A        |         1027 |          90 |       |
| api_key | non-stream | greeting     |          4 |      0 |           1.671 | N/A        |         1027 |         106 |       |
| api_key | non-stream | greeting     |          5 |      0 |           1.783 | N/A        |         1027 |          98 |       |
| api_key | non-stream | single_tool  |          1 |      0 |           1.787 | N/A        |         1042 |          75 |       |
| api_key | non-stream | single_tool  |          2 |      0 |           1.757 | N/A        |         1042 |          74 |       |
| api_key | non-stream | single_tool  |          3 |      0 |           1.643 | N/A        |         1042 |          76 |       |
| api_key | non-stream | single_tool  |          4 |      0 |           1.366 | N/A        |         1042 |          61 |       |
| api_key | non-stream | single_tool  |          5 |      0 |           1.71  | N/A        |         1042 |          88 |       |
| api_key | non-stream | multi_tool   |          1 |      0 |           1.267 | N/A        |         1041 |          70 |       |
| api_key | non-stream | multi_tool   |          2 |      0 |           1.251 | N/A        |         1041 |          70 |       |
| api_key | non-stream | multi_tool   |          3 |      0 |           1.868 | N/A        |         1041 |          76 |       |
| api_key | non-stream | multi_tool   |          4 |      0 |           1.337 | N/A        |         1041 |          70 |       |
| api_key | non-stream | multi_tool   |          5 |      0 |           4.584 | N/A        |         1041 |          70 |       |
| api_key | non-stream | single_turn  |          1 |      0 |           2.638 | N/A        |         1063 |          79 |       |
| api_key | non-stream | single_turn  |          2 |      0 |           1.957 | N/A        |         1063 |         110 |       |
| api_key | non-stream | single_turn  |          3 |      0 |           1.782 | N/A        |         1063 |          71 |       |
| api_key | non-stream | single_turn  |          4 |      0 |           1.892 | N/A        |         1063 |         100 |       |
| api_key | non-stream | single_turn  |          5 |      0 |           1.517 | N/A        |         1063 |          80 |       |
| api_key | non-stream | multi_turn   |          1 |      0 |           1.531 | N/A        |         1044 |          86 |       |
| api_key | non-stream | multi_turn   |          1 |      1 |           0.957 | N/A        |         1202 |          36 |       |
| api_key | non-stream | multi_turn   |          1 |      2 |           1.703 | N/A        |         1352 |          70 |       |
| api_key | non-stream | multi_turn   |          1 |      3 |           6.272 | N/A        |         1762 |         170 |       |
| api_key | non-stream | multi_turn   |          2 |      0 |           2.038 | N/A        |         1044 |         130 |       |
| api_key | non-stream | multi_turn   |          2 |      1 |           3.39  | N/A        |         1246 |          36 |       |
| api_key | non-stream | multi_turn   |          2 |      2 |           1.093 | N/A        |         1396 |          70 |       |
| api_key | non-stream | multi_turn   |          2 |      3 |           2.191 | N/A        |         1806 |         153 |       |
| api_key | non-stream | multi_turn   |          3 |      0 |           2.036 | N/A        |         1044 |         105 |       |
| api_key | non-stream | multi_turn   |          3 |      1 |           0.843 | N/A        |         1221 |          36 |       |
| api_key | non-stream | multi_turn   |          3 |      2 |           1.949 | N/A        |         1371 |          70 |       |
| api_key | non-stream | multi_turn   |          3 |      3 |           2.43  | N/A        |         1781 |         178 |       |
| api_key | non-stream | multi_turn   |          4 |      0 |           4.514 | N/A        |         1044 |          87 |       |
| api_key | non-stream | multi_turn   |          4 |      1 |           1.142 | N/A        |         1203 |          36 |       |
| api_key | non-stream | multi_turn   |          4 |      2 |           2.703 | N/A        |         1353 |          70 |       |
| api_key | non-stream | multi_turn   |          4 |      3 |           8.735 | N/A        |         1763 |         158 |       |
| api_key | non-stream | multi_turn   |          5 |      0 |           2.53  | N/A        |         1044 |          84 |       |
| api_key | non-stream | multi_turn   |          5 |      1 |           0.89  | N/A        |         1200 |          36 |       |
| api_key | non-stream | multi_turn   |          5 |      2 |           1.001 | N/A        |         1350 |          70 |       |
| api_key | non-stream | multi_turn   |          5 |      3 |           1.64  | N/A        |         1760 |         169 |       |
| api_key | stream | greeting         |          1 |      0 |           1.102 | 0.505      |         1027 |          86 |       |
| api_key | stream | greeting         |          2 |      0 |           2.13  | 1.233      |         1027 |         102 |       |
| api_key | stream | greeting         |          3 |      0 |           1.814 | 1.272      |         1027 |          78 |       |
| api_key | stream | greeting         |          4 |      0 |           1.663 | 1.249      |         1027 |          89 |       |
| api_key | stream | greeting         |          5 |      0 |           1.961 | 1.244      |         1027 |         102 |       |
| api_key | stream | single_tool      |          1 |      0 |           2.003 | 1.345      |         1042 |          80 |       |
| api_key | stream | single_tool      |          2 |      0 |           1.669 | 1.234      |         1042 |          80 |       |
| api_key | stream | single_tool      |          3 |      0 |           1.596 | 1.223      |         1042 |          72 |       |
| api_key | stream | single_tool      |          4 |      0 |           1.716 | 1.223      |         1042 |          69 |       |
| api_key | stream | single_tool      |          5 |      0 |           2.177 | 1.291      |         1042 |          91 |       |
| api_key | stream | multi_tool       |          1 |      0 |           1.874 | 1.542      |         1041 |          70 |       |
| api_key | stream | multi_tool       |          2 |      0 |           1.656 | 1.656      |         1041 |          70 |       |
| api_key | stream | multi_tool       |          3 |      0 |           1.579 | 1.403      |         1041 |          70 |       |
| api_key | stream | multi_tool       |          4 |      0 |           2.831 | 1.379      |         1041 |          98 |       |
| api_key | stream | multi_tool       |          5 |      0 |           2.549 | 1.565      |         1041 |          70 |       |
| api_key | stream | single_turn      |          1 |      0 |           2.104 | 1.212      |         1063 |          86 |       |
| api_key | stream | single_turn      |          2 |      0 |           2.066 | 1.224      |         1063 |          85 |       |
| api_key | stream | single_turn      |          3 |      0 |           2.144 | 1.203      |         1063 |          90 |       |
| api_key | stream | single_turn      |          4 |      0 |           4.345 | 2.454      |         1063 |          83 |       |
| api_key | stream | single_turn      |          5 |      0 |           6.987 | 5.318      |         1063 |          89 |       |
| api_key | stream | multi_turn       |          1 |      0 |           2.931 | 1.455      |         1044 |         105 |       |
| api_key | stream | multi_turn       |          1 |      1 |           1.676 | 1.648      |         1221 |          36 |       |
| api_key | stream | multi_turn       |          1 |      2 |           2.256 | 1.541      |         1371 |          70 |       |
| api_key | stream | multi_turn       |          1 |      3 |           2.828 | 2.779      |         1781 |         163 |       |
| api_key | stream | multi_turn       |          2 |      0 |           2.421 | 1.261      |         1044 |         114 |       |
| api_key | stream | multi_turn       |          2 |      1 |           1.551 | 1.472      |         1230 |          36 |       |
| api_key | stream | multi_turn       |          2 |      2 |           1.864 | 1.440      |         1380 |          70 |       |
| api_key | stream | multi_turn       |          2 |      3 |           3.188 | 3.105      |         1790 |         183 |       |
| api_key | stream | multi_turn       |          3 |      0 |           2.19  | 1.219      |         1044 |          87 |       |
| api_key | stream | multi_turn       |          3 |      1 |           1.709 | 1.613      |         1203 |          36 |       |
| api_key | stream | multi_turn       |          3 |      2 |           2.309 | 1.506      |         1353 |          70 |       |
| api_key | stream | multi_turn       |          3 |      3 |           3.041 | 2.952      |         1763 |         172 |       |
| api_key | stream | multi_turn       |          4 |      0 |           1.993 | 1.262      |         1044 |          85 |       |
| api_key | stream | multi_turn       |          4 |      1 |           1.615 | 1.555      |         1201 |          36 |       |
| api_key | stream | multi_turn       |          4 |      2 |           1.856 | 1.436      |         1351 |          70 |       |
| api_key | stream | multi_turn       |          4 |      3 |           3.709 | 2.935      |         1761 |         167 |       |
| api_key | stream | multi_turn       |          5 |      0 |           3.069 | 1.804      |         1044 |          79 |       |
| api_key | stream | multi_turn       |          5 |      1 |           2.277 | 2.178      |         1195 |          36 |       |
| api_key | stream | multi_turn       |          5 |      2 |           2.946 | 2.553      |         1345 |          70 |       |
| api_key | stream | multi_turn       |          5 |      3 |           2.827 | 2.735      |         1755 |         164 |       |
| entra_id | non-stream | greeting    |          1 |      0 |           2.941 | N/A        |         1027 |         104 |       |
| entra_id | non-stream | greeting    |          2 |      0 |           1.903 | N/A        |         1027 |          95 |       |
| entra_id | non-stream | greeting    |          3 |      0 |           2.917 | N/A        |         1027 |         108 |       |
| entra_id | non-stream | greeting    |          4 |      0 |           1.641 | N/A        |         1027 |          88 |       |
| entra_id | non-stream | greeting    |          5 |      0 |           1.7   | N/A        |         1027 |          91 |       |
| entra_id | non-stream | single_tool |          1 |      0 |           1.932 | N/A        |         1042 |          81 |       |
| entra_id | non-stream | single_tool |          2 |      0 |           1.765 | N/A        |         1042 |          87 |       |
| entra_id | non-stream | single_tool |          3 |      0 |           3.277 | N/A        |         1042 |          62 |       |
| entra_id | non-stream | single_tool |          4 |      0 |           2.281 | N/A        |         1042 |          58 |       |
| entra_id | non-stream | single_tool |          5 |      0 |           1.599 | N/A        |         1042 |          69 |       |
| entra_id | non-stream | multi_tool  |          1 |      0 |           1.998 | N/A        |         1041 |          92 |       |
| entra_id | non-stream | multi_tool  |          2 |      0 |           3.91  | N/A        |         1041 |         104 |       |
| entra_id | non-stream | multi_tool  |          3 |      0 |           1.326 | N/A        |         1041 |          70 |       |
| entra_id | non-stream | multi_tool  |          4 |      0 |           1.988 | N/A        |         1041 |          95 |       |
| entra_id | non-stream | multi_tool  |          5 |      0 |           1.638 | N/A        |         1041 |          82 |       |
| entra_id | non-stream | single_turn |          1 |      0 |           2.064 | N/A        |         1063 |          90 |       |
| entra_id | non-stream | single_turn |          2 |      0 |           1.676 | N/A        |         1063 |          82 |       |
| entra_id | non-stream | single_turn |          3 |      0 |           1.48  | N/A        |         1063 |          80 |       |
| entra_id | non-stream | single_turn |          4 |      0 |           3.822 | N/A        |         1063 |          80 |       |
| entra_id | non-stream | single_turn |          5 |      0 |           1.484 | N/A        |         1063 |          94 |       |
| entra_id | non-stream | multi_turn  |          1 |      0 |           1.719 | N/A        |         1044 |         107 |       |
| entra_id | non-stream | multi_turn  |          1 |      1 |           0.712 | N/A        |         1223 |          36 |       |
| entra_id | non-stream | multi_turn  |          1 |      2 |           0.942 | N/A        |         1373 |          70 |       |
| entra_id | non-stream | multi_turn  |          1 |      3 |           1.535 | N/A        |         1783 |         178 |       |
| entra_id | non-stream | multi_turn  |          2 |      0 |           1.364 | N/A        |         1044 |         104 |       |
| entra_id | non-stream | multi_turn  |          2 |      1 |           0.932 | N/A        |         1220 |          36 |       |
| entra_id | non-stream | multi_turn  |          2 |      2 |           1.03  | N/A        |         1370 |          70 |       |
| entra_id | non-stream | multi_turn  |          2 |      3 |           1.642 | N/A        |         1780 |         166 |       |
| entra_id | non-stream | multi_turn  |          3 |      0 |           1.784 | N/A        |         1044 |          95 |       |
| entra_id | non-stream | multi_turn  |          3 |      1 |           0.933 | N/A        |         1211 |          36 |       |
| entra_id | non-stream | multi_turn  |          3 |      2 |           1.179 | N/A        |         1361 |          70 |       |
| entra_id | non-stream | multi_turn  |          3 |      3 |           3.16  | N/A        |         1771 |         240 |       |
| entra_id | non-stream | multi_turn  |          4 |      0 |           2.245 | N/A        |         1044 |         153 |       |
| entra_id | non-stream | multi_turn  |          4 |      1 |           0.792 | N/A        |         1269 |          36 |       |
| entra_id | non-stream | multi_turn  |          4 |      2 |           1.067 | N/A        |         1419 |          70 |       |
| entra_id | non-stream | multi_turn  |          4 |      3 |           3.186 | N/A        |         1829 |         241 |       |
| entra_id | non-stream | multi_turn  |          5 |      0 |           1.567 | N/A        |         1044 |          83 |       |
| entra_id | non-stream | multi_turn  |          5 |      1 |           0.976 | N/A        |         1199 |          36 |       |
| entra_id | non-stream | multi_turn  |          5 |      2 |           1.236 | N/A        |         1349 |          70 |       |
| entra_id | non-stream | multi_turn  |          5 |      3 |           2.975 | N/A        |         1759 |         178 |       |
| entra_id | stream | greeting        |          1 |      0 |           1.753 | 0.498      |         1027 |          91 |       |
| entra_id | stream | greeting        |          2 |      0 |           2.164 | 1.226      |         1027 |          94 |       |
| entra_id | stream | greeting        |          3 |      0 |           1.956 | 1.253      |         1027 |          85 |       |
| entra_id | stream | greeting        |          4 |      0 |           2.576 | 1.579      |         1027 |          81 |       |
| entra_id | stream | greeting        |          5 |      0 |           4.699 | 3.093      |         1027 |          94 |       |
| entra_id | stream | single_tool     |          1 |      0 |           4.088 | 2.736      |         1042 |          97 |       |
| entra_id | stream | single_tool     |          2 |      0 |           4.526 | 3.188      |         1042 |          73 |       |
| entra_id | stream | single_tool     |          3 |      0 |           2.105 | 1.237      |         1042 |          94 |       |
| entra_id | stream | single_tool     |          4 |      0 |           3.385 | 1.966      |         1042 |          75 |       |
| entra_id | stream | single_tool     |          5 |      0 |           1.821 | 1.224      |         1042 |          73 |       |
| entra_id | stream | multi_tool      |          1 |      0 |           2.592 | 1.305      |         1041 |         113 |       |
| entra_id | stream | multi_tool      |          2 |      0 |           1.879 | 1.488      |         1041 |          70 |       |
| entra_id | stream | multi_tool      |          3 |      0 |           2.11  | 1.243      |         1041 |          95 |       |
| entra_id | stream | multi_tool      |          4 |      0 |           2.08  | 1.288      |         1041 |          99 |       |
| entra_id | stream | multi_tool      |          5 |      0 |           2.033 | 1.628      |         1041 |          70 |       |
| entra_id | stream | single_turn     |          1 |      0 |           2.169 | 1.227      |         1063 |         101 |       |
| entra_id | stream | single_turn     |          2 |      0 |           1.827 | 1.203      |         1063 |          78 |       |
| entra_id | stream | single_turn     |          3 |      0 |           1.935 | 1.224      |         1063 |          81 |       |
| entra_id | stream | single_turn     |          4 |      0 |           2.512 | 1.296      |         1063 |         100 |       |
| entra_id | stream | single_turn     |          5 |      0 |           1.868 | 1.193      |         1063 |          71 |       |
| entra_id | stream | multi_turn      |          1 |      0 |           2.116 | 1.243      |         1044 |         104 |       |
| entra_id | stream | multi_turn      |          1 |      1 |           1.574 | 1.499      |         1220 |          36 |       |
| entra_id | stream | multi_turn      |          1 |      2 |           1.986 | 1.552      |         1370 |          70 |       |
| entra_id | stream | multi_turn      |          1 |      3 |           3.358 | 3.190      |         1780 |         182 |       |
| entra_id | stream | multi_turn      |          2 |      0 |           1.85  | 1.201      |         1044 |          83 |       |
| entra_id | stream | multi_turn      |          2 |      1 |           1.533 | 1.451      |         1199 |          36 |       |
| entra_id | stream | multi_turn      |          2 |      2 |           1.989 | 1.511      |         1349 |          70 |       |
| entra_id | stream | multi_turn      |          2 |      3 |           4.916 | 4.733      |         1759 |         187 |       |
| entra_id | stream | multi_turn      |          3 |      0 |           2.759 | 1.437      |         1044 |          86 |       |
| entra_id | stream | multi_turn      |          3 |      1 |           2.182 | 2.129      |         1202 |          36 |       |
| entra_id | stream | multi_turn      |          3 |      2 |           1.784 | 1.445      |         1352 |          70 |       |
| entra_id | stream | multi_turn      |          3 |      3 |           5.55  | 5.455      |         1762 |         170 |       |
| entra_id | stream | multi_turn      |          4 |      0 |           2.06  | 1.251      |         1044 |          86 |       |
| entra_id | stream | multi_turn      |          4 |      1 |           1.746 | 1.668      |         1202 |          36 |       |
| entra_id | stream | multi_turn      |          4 |      2 |           1.784 | 1.569      |         1352 |          70 |       |
| entra_id | stream | multi_turn      |          4 |      3 |           2.894 | 2.826      |         1762 |         177 |       |
| entra_id | stream | multi_turn      |          5 |      0 |           1.843 | 1.235      |         1044 |          87 |       |
| entra_id | stream | multi_turn      |          5 |      1 |           1.498 | 1.446      |         1203 |          36 |       |
| entra_id | stream | multi_turn      |          5 |      2 |           1.814 | 1.402      |         1353 |          70 |       |
| entra_id | stream | multi_turn      |          5 |      3 |           2.819 | 2.742      |         1763 |         164 |       |

</details>
