"""Report generator — produces report.md from benchmark results.

The report text is in Vietnamese with bilingual table headers for readability.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from pathlib import Path

from tabulate import tabulate

from benchmark.config import (
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_ENDPOINT,
    RUNS_PER_TEST,
)
from benchmark.runner import BenchmarkResults, RunResult


def _fmt(val: float | None, decimals: int = 3) -> str:
    if val is None:
        return "N/A"
    return f"{val:.{decimals}f}"


def _percentile(data: list[float], pct: float) -> float:
    """Return the pct-th percentile of sorted data using linear interpolation."""
    if not data:
        return 0.0
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * (pct / 100)
    f = int(k)
    c = f + 1
    if c >= len(sorted_data):
        return sorted_data[f]
    return sorted_data[f] + (k - f) * (sorted_data[c] - sorted_data[f])


def _group_results(
    results: BenchmarkResults,
) -> dict[str, list[RunResult]]:
    """Group RunResults by test-case label."""
    groups: dict[str, list[RunResult]] = {}
    for r in results.runs:
        key = r.test_case.label
        groups.setdefault(key, []).append(r)
    return groups


def _aggregate_elapsed(runs: list[RunResult]) -> dict:
    """Compute elapsed-time statistics, summing multi-turn turns per run."""
    per_run: dict[int, float] = {}
    for r in runs:
        if r.error:
            continue
        per_run.setdefault(r.run_number, 0.0)
        per_run[r.run_number] += r.elapsed_sec

    values = list(per_run.values())
    if not values:
        return {
            "mean": None,
            "min": None,
            "max": None,
            "p50": None,
            "p95": None,
            "count": 0,
        }

    return {
        "mean": statistics.mean(values),
        "min": min(values),
        "max": max(values),
        "p50": _percentile(values, 50),
        "p95": _percentile(values, 95),
        "count": len(values),
    }


def _aggregate_ttft(runs: list[RunResult]) -> dict:
    """Compute time-to-first-token stats (only turn-0 for each run)."""
    values = [
        r.time_to_first_token_sec
        for r in runs
        if r.time_to_first_token_sec is not None and r.turn == 0 and not r.error
    ]
    if not values:
        return {"mean": None, "min": None, "max": None, "p50": None, "p95": None}
    return {
        "mean": statistics.mean(values),
        "min": min(values),
        "max": max(values),
        "p50": _percentile(values, 50),
        "p95": _percentile(values, 95),
    }


def _aggregate_tokens(runs: list[RunResult]) -> dict:
    """Sum tokens across all turns per run, then average across runs."""
    per_run_prompt: dict[int, int] = {}
    per_run_completion: dict[int, int] = {}
    for r in runs:
        if r.error:
            continue
        if r.prompt_tokens is not None:
            per_run_prompt.setdefault(r.run_number, 0)
            per_run_prompt[r.run_number] += r.prompt_tokens
        if r.completion_tokens is not None:
            per_run_completion.setdefault(r.run_number, 0)
            per_run_completion[r.run_number] += r.completion_tokens

    avg_prompt = statistics.mean(per_run_prompt.values()) if per_run_prompt else None
    avg_completion = (
        statistics.mean(per_run_completion.values()) if per_run_completion else None
    )
    return {"avg_prompt": avg_prompt, "avg_completion": avg_completion}


# ---------------------------------------------------------------------------
# Per-turn aggregation helpers (for multi-turn breakdown)
# ---------------------------------------------------------------------------


def _aggregate_per_turn(runs: list[RunResult]) -> dict[int, dict]:
    """Group results by turn index and compute per-turn statistics.

    Returns a dict mapping turn_index → {"mean", "min", "max", "p50", "p95",
    "ttft_mean", "avg_prompt", "avg_completion", "count"}.
    """
    by_turn: dict[int, list[RunResult]] = defaultdict(list)
    for r in runs:
        if not r.error:
            by_turn[r.turn].append(r)

    result: dict[int, dict] = {}
    for turn_idx in sorted(by_turn.keys()):
        turn_runs = by_turn[turn_idx]
        elapsed_values = [r.elapsed_sec for r in turn_runs]
        ttft_values = [
            r.time_to_first_token_sec
            for r in turn_runs
            if r.time_to_first_token_sec is not None
        ]
        prompt_values = [
            r.prompt_tokens for r in turn_runs if r.prompt_tokens is not None
        ]
        completion_values = [
            r.completion_tokens for r in turn_runs if r.completion_tokens is not None
        ]

        result[turn_idx] = {
            "mean": statistics.mean(elapsed_values) if elapsed_values else None,
            "min": min(elapsed_values) if elapsed_values else None,
            "max": max(elapsed_values) if elapsed_values else None,
            "p50": _percentile(elapsed_values, 50) if elapsed_values else None,
            "p95": _percentile(elapsed_values, 95) if elapsed_values else None,
            "ttft_mean": statistics.mean(ttft_values) if ttft_values else None,
            "ttft_p95": _percentile(ttft_values, 95) if ttft_values else None,
            "avg_prompt": statistics.mean(prompt_values) if prompt_values else None,
            "avg_completion": statistics.mean(completion_values)
            if completion_values
            else None,
            "count": len(elapsed_values),
        }
    return result


# ---------------------------------------------------------------------------
# Report generator
# ---------------------------------------------------------------------------


def generate_report(
    results: BenchmarkResults, output_path: str | Path = "report.md"
) -> Path:
    """Generate a Markdown report with Vietnamese explanations."""
    output = Path(output_path)
    groups = _group_results(results)
    lines: list[str] = []

    # --- Header ---
    lines.append("# Báo cáo Benchmark Azure AI\n")
    lines.append(f"**Thời gian tạo:** {results.finished_at}  ")
    lines.append(f"**Endpoint:** `{AZURE_OPENAI_ENDPOINT}`  ")
    lines.append(f"**Deployment:** `{AZURE_OPENAI_DEPLOYMENT}`  ")
    lines.append(f"**Số lần chạy/test:** {RUNS_PER_TEST}  ")
    lines.append(f"**Bắt đầu:** {results.started_at}  ")
    lines.append(f"**Kết thúc:** {results.finished_at}\n")

    # ================================================================
    # Glossary — column definitions
    # ================================================================
    lines.append("## Giải thích thuật ngữ\n")
    lines.append(
        "Bảng dưới đây giải thích ý nghĩa của từng cột được sử dụng "
        "trong các bảng thống kê của báo cáo.\n"
    )
    glossary = [
        [
            "Cấu hình (Test Case)",
            "Tổ hợp test gồm 3 chiều: phương thức xác thực (api_key / entra_id), "
            "chế độ phản hồi (stream / non-stream), và kịch bản (greeting, single_tool, v.v.).",
        ],
        [
            "Lần chạy (Runs)",
            "Số lần chạy thành công (không lỗi) cho cấu hình đó. "
            "Mặc định mỗi cấu hình chạy 5 lần.",
        ],
        [
            "TB (Mean s)",
            "Thời gian phản hồi trung bình (tính bằng giây). Đối với multi-turn, "
            "đây là tổng thời gian của tất cả các lượt trong một lần chạy.",
        ],
        ["Min (s)", "Thời gian phản hồi ngắn nhất trong tất cả các lần chạy."],
        ["Max (s)", "Thời gian phản hồi dài nhất trong tất cả các lần chạy."],
        [
            "P50 (s)",
            "Phân vị thứ 50 (median) — 50% số lần chạy có thời gian nhỏ hơn hoặc "
            "bằng giá trị này. P50 phản ánh trải nghiệm **điển hình** của người dùng. "
            "Nếu P50 = 2s, nghĩa là một nửa số request hoàn thành trong 2 giây. "
            "Dùng P50 để đánh giá hiệu năng trong điều kiện bình thường và "
            "để thiết lập kỳ vọng cho đa số người dùng.",
        ],
        [
            "P95 (s)",
            "Phân vị thứ 95 — 95% số lần chạy có thời gian nhỏ hơn hoặc bằng "
            "giá trị này. P95 phản ánh trải nghiệm **worst-case thực tế** — "
            "cứ 20 request thì có 1 request chậm hơn ngưỡng này. "
            "Ví dụ: nếu P95 = 5s, nghĩa là 5% request sẽ mất hơn 5 giây. "
            "Đây là chỉ số quan trọng nhất cho production vì: "
            "(1) SLA thường được định nghĩa theo P95/P99, "
            "(2) người dùng ghi nhớ những lần chờ lâu nhất, "
            "(3) khoảng cách giữa P50 và P95 cho thấy mức độ ổn định — "
            "nếu P95 >> P50, hệ thống có hiện tượng latency spike cần xử lý "
            "(scale up, tăng TPM quota, hoặc thêm retry logic).",
        ],
        [
            "TTFT TB (s)",
            "Time-to-First-Token trung bình — thời gian từ lúc gửi request đến khi "
            "nhận được token đầu tiên. Chỉ có ở chế độ stream. Phản ánh độ trễ "
            "mà người dùng cảm nhận trước khi thấy phản hồi bắt đầu xuất hiện.",
        ],
        [
            "TTFT P95 (s)",
            "Phân vị thứ 95 của Time-to-First-Token. Giúp đánh giá "
            "trường hợp chậm nhất mà người dùng có thể gặp.",
        ],
        [
            "TB Prompt Tok",
            "Số token prompt trung bình — tổng số token trong tin nhắn gửi đi "
            "(system prompt + user messages + tool definitions + lịch sử hội thoại).",
        ],
        [
            "TB Compl Tok",
            "Số token completion trung bình — tổng số token trong phản hồi "
            "của model (bao gồm cả nội dung text và tool call arguments).",
        ],
    ]
    lines.append(
        tabulate(
            glossary,
            headers=["Cột", "Giải thích"],
            tablefmt="github",
        )
    )
    lines.append("")

    # ================================================================
    # 1. Summary
    # ================================================================
    lines.append("## 1. Tổng quan\n")
    lines.append(
        "Bảng dưới đây tóm tắt hiệu năng của từng cấu hình test. "
        "Mỗi dòng là một tổ hợp *xác thực × chế độ stream × kịch bản*. "
        "Thời gian được tính bằng giây (s); đối với kịch bản multi-turn, "
        "thời gian là **tổng tất cả các lượt** trong một lần chạy.\n"
    )
    headers = [
        "Cấu hình (Test Case)",
        "Lần chạy",
        "TB (Mean s)",
        "Min (s)",
        "Max (s)",
        "P50 (s)",
        "P95 (s)",
        "TTFT TB (s)",
        "TTFT P95 (s)",
        "TB Prompt Tok",
        "TB Compl Tok",
    ]
    rows = []
    for label in sorted(groups.keys()):
        runs = groups[label]
        elapsed = _aggregate_elapsed(runs)
        ttft = _aggregate_ttft(runs)
        tokens = _aggregate_tokens(runs)
        rows.append(
            [
                label,
                elapsed["count"],
                _fmt(elapsed["mean"]),
                _fmt(elapsed["min"]),
                _fmt(elapsed["max"]),
                _fmt(elapsed["p50"]),
                _fmt(elapsed["p95"]),
                _fmt(ttft["mean"]),
                _fmt(ttft["p95"]),
                _fmt(tokens["avg_prompt"], 0) if tokens["avg_prompt"] else "N/A",
                _fmt(tokens["avg_completion"], 0)
                if tokens["avg_completion"]
                else "N/A",
            ]
        )
    lines.append(tabulate(rows, headers=headers, tablefmt="github"))
    lines.append("")

    # ================================================================
    # 2. Auth comparison
    # ================================================================
    lines.append("## 2. So sánh phương thức xác thực\n")
    lines.append(
        "So sánh độ trễ trung bình giữa **API Key** và **Entra ID** (Azure AD). "
        "API Key gửi key trực tiếp trong header; Entra ID dùng OAuth2 bearer token "
        "từ `DefaultAzureCredential`. Sự chênh lệch (nếu có) cho thấy chi phí "
        "overhead của việc lấy và xác thực token.\n"
    )
    auth_groups: dict[str, list[float]] = {"api_key": [], "entra_id": []}
    for label, runs in groups.items():
        auth = runs[0].test_case.auth_type
        elapsed = _aggregate_elapsed(runs)
        if elapsed["mean"] is not None:
            auth_groups[auth].append(elapsed["mean"])

    auth_rows = []
    for auth, means in auth_groups.items():
        if means:
            auth_rows.append(
                [auth, _fmt(statistics.mean(means)), _fmt(min(means)), _fmt(max(means))]
            )
        else:
            auth_rows.append([auth, "N/A", "N/A", "N/A"])
    lines.append(
        tabulate(
            auth_rows,
            headers=["Xác thực", "TB chung (s)", "TB tốt nhất (s)", "TB kém nhất (s)"],
            tablefmt="github",
        )
    )
    lines.append("")

    # ================================================================
    # 3. Stream comparison
    # ================================================================
    lines.append("## 3. So sánh Stream vs Non-Stream\n")
    lines.append(
        "**Non-stream** trả về toàn bộ phản hồi cùng một lúc — tổng thời gian "
        "phản ánh thời gian chờ đợi hoàn chỉnh. **Stream** bắt đầu trả về token "
        "ngay khi có — thời gian tổng có thể tương tự nhưng *Time-to-First-Token* "
        "(TTFT) thấp hơn đáng kể, giúp trải nghiệm người dùng mượt mà hơn.\n"
    )
    stream_groups: dict[str, list[float]] = {"non-stream": [], "stream": []}
    for label, runs in groups.items():
        stream_key = "stream" if runs[0].test_case.stream else "non-stream"
        elapsed = _aggregate_elapsed(runs)
        if elapsed["mean"] is not None:
            stream_groups[stream_key].append(elapsed["mean"])

    stream_rows = []
    for key, means in stream_groups.items():
        if means:
            stream_rows.append(
                [key, _fmt(statistics.mean(means)), _fmt(min(means)), _fmt(max(means))]
            )
        else:
            stream_rows.append([key, "N/A", "N/A", "N/A"])
    lines.append(
        tabulate(
            stream_rows,
            headers=["Chế độ", "TB chung (s)", "TB tốt nhất (s)", "TB kém nhất (s)"],
            tablefmt="github",
        )
    )
    lines.append("")

    # ================================================================
    # 4. Scenario comparison
    # ================================================================
    lines.append("## 4. So sánh các kịch bản\n")
    lines.append(
        "Mỗi kịch bản kiểm tra một khía cạnh khác nhau của LLM:\n\n"
        "- **greeting** — Lời chào đơn giản bằng tiếng Việt. Model cần trả lời "
        "tự nhiên *mà không* gọi tool nào, dù tool có sẵn.\n"
        "- **single_tool** — Một yêu cầu kiểm tra số dư. Model cần gọi đúng "
        "một tool (`check_account_balance`).\n"
        "- **multi_tool** — Yêu cầu kiểm tra số dư VÀ giao dịch gần đây. Model "
        "cần gọi song song nhiều tool cùng lúc.\n"
        "- **single_turn** — Hỏi trạng thái giao dịch (tiếng Anh). Một lượt "
        "hội thoại duy nhất.\n"
        "- **multi_turn** — Hội thoại 4 lượt với tool calls. Mô phỏng tương tác "
        "hỗ trợ khách hàng thực tế.\n"
    )
    scenario_groups: dict[str, list[float]] = {}
    for label, runs in groups.items():
        scenario = runs[0].test_case.scenario
        elapsed = _aggregate_elapsed(runs)
        if elapsed["mean"] is not None:
            scenario_groups.setdefault(scenario, []).append(elapsed["mean"])

    scenario_rows = []
    for key in sorted(scenario_groups.keys()):
        means = scenario_groups[key]
        scenario_rows.append(
            [key, _fmt(statistics.mean(means)), _fmt(min(means)), _fmt(max(means))]
        )
    lines.append(
        tabulate(
            scenario_rows,
            headers=["Kịch bản", "TB chung (s)", "TB tốt nhất (s)", "TB kém nhất (s)"],
            tablefmt="github",
        )
    )
    lines.append("")

    # ================================================================
    # 5. Per-turn breakdown for multi-turn scenarios
    # ================================================================
    multi_turn_groups = {
        label: runs for label, runs in groups.items() if any(r.turn > 0 for r in runs)
    }

    if multi_turn_groups:
        lines.append("## 5. Chi tiết từng lượt — Multi-Turn\n")
        lines.append(
            "Bảng dưới đây cho thấy thời gian xử lý của **từng lượt** (turn) "
            "trong các kịch bản multi-turn. Điều này giúp xác định lượt nào "
            "chậm nhất — thường là các lượt có nhiều tool calls hoặc context dài.\n"
        )

        turn_headers = [
            "Cấu hình (Test Case)",
            "Lượt (Turn)",
            "Lần chạy",
            "TB (Mean s)",
            "Min (s)",
            "Max (s)",
            "P50 (s)",
            "P95 (s)",
            "TTFT TB (s)",
            "TTFT P95 (s)",
            "TB Prompt Tok",
            "TB Compl Tok",
        ]
        turn_rows = []
        for label in sorted(multi_turn_groups.keys()):
            runs = multi_turn_groups[label]
            per_turn = _aggregate_per_turn(runs)
            for turn_idx in sorted(per_turn.keys()):
                stats = per_turn[turn_idx]
                turn_rows.append(
                    [
                        label,
                        turn_idx,
                        stats["count"],
                        _fmt(stats["mean"]),
                        _fmt(stats["min"]),
                        _fmt(stats["max"]),
                        _fmt(stats["p50"]),
                        _fmt(stats["p95"]),
                        _fmt(stats["ttft_mean"]),
                        _fmt(stats["ttft_p95"]),
                        _fmt(stats["avg_prompt"], 0) if stats["avg_prompt"] else "N/A",
                        _fmt(stats["avg_completion"], 0)
                        if stats["avg_completion"]
                        else "N/A",
                    ]
                )
        lines.append(tabulate(turn_rows, headers=turn_headers, tablefmt="github"))
        lines.append("")

        # Average per turn index across all multi-turn test cases
        lines.append("### Trung bình theo lượt (tất cả cấu hình multi-turn)\n")
        lines.append(
            "Bảng tổng hợp dưới đây tính trung bình của từng lượt trên tất cả "
            "các cấu hình multi-turn, giúp nhận diện xu hướng chung.\n"
        )
        all_multi_runs = [r for runs in multi_turn_groups.values() for r in runs]
        overall_per_turn = _aggregate_per_turn(all_multi_runs)
        avg_turn_rows = []
        for turn_idx in sorted(overall_per_turn.keys()):
            stats = overall_per_turn[turn_idx]
            avg_turn_rows.append(
                [
                    f"Lượt {turn_idx}",
                    stats["count"],
                    _fmt(stats["mean"]),
                    _fmt(stats["p50"]),
                    _fmt(stats["p95"]),
                    _fmt(stats["ttft_mean"]),
                    _fmt(stats["ttft_p95"]),
                ]
            )
        lines.append(
            tabulate(
                avg_turn_rows,
                headers=[
                    "Lượt",
                    "Lần chạy",
                    "TB (Mean s)",
                    "P50 (s)",
                    "P95 (s)",
                    "TTFT TB (s)",
                    "TTFT P95 (s)",
                ],
                tablefmt="github",
            )
        )
        lines.append("")
        next_section = 6
    else:
        next_section = 5

    # ================================================================
    # Errors
    # ================================================================
    errors = [r for r in results.runs if r.error]
    if errors:
        lines.append(f"## {next_section}. Lỗi\n")
        lines.append(
            "Các lần gọi API thất bại được liệt kê bên dưới. Lỗi thường do "
            "rate-limiting (429), timeout, hoặc cấu hình sai.\n"
        )
        err_rows = [
            [r.test_case.label, r.run_number, r.turn, r.error[:120]] for r in errors
        ]
        lines.append(
            tabulate(
                err_rows,
                headers=["Cấu hình (Test Case)", "Lần chạy", "Lượt", "Lỗi"],
                tablefmt="github",
            )
        )
        lines.append("")
        next_section += 1

    # ================================================================
    # Raw results
    # ================================================================
    lines.append(f"## {next_section}. Kết quả chi tiết\n")
    lines.append(
        "<details>\n<summary>Nhấn để xem toàn bộ kết quả từng lần chạy</summary>\n"
    )
    raw_headers = [
        "Cấu hình (Test Case)",
        "Lần chạy",
        "Lượt",
        "Thời gian (s)",
        "TTFT (s)",
        "Prompt Tok",
        "Compl Tok",
        "Lỗi",
    ]
    raw_rows = []
    for r in results.runs:
        raw_rows.append(
            [
                r.test_case.label,
                r.run_number,
                r.turn,
                _fmt(r.elapsed_sec),
                _fmt(r.time_to_first_token_sec),
                r.prompt_tokens or "N/A",
                r.completion_tokens or "N/A",
                (r.error[:60] if r.error else ""),
            ]
        )
    lines.append(tabulate(raw_rows, headers=raw_headers, tablefmt="github"))
    lines.append("\n</details>\n")

    output.write_text("\n".join(lines), encoding="utf-8")
    return output
