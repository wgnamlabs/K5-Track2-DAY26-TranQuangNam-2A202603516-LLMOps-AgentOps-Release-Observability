# Báo cáo cá nhân · Day26 Release gate — Trần Quang Nam, 2A202603516

## 1. Thông tin

- Họ tên: **Trần Quang Nam**
- MSSV: **2A202603516** 
- Email **26ai.namtq2@vinuni.edu.vn**.
- [Repository theo remote origin](https://github.com/wgnamlabs/K5-Track2-DAY26-TranQuangNam-2A202603516-LLMOps-AgentOps-Release-Observability).
- Windows, Python 3.11.9 trong `.venv`.
- Dataset thường `ds-b538dca17c`, 20 ticket. Dataset cao điểm `ds-25311fd428`, 20 ticket dùng cho eval.

MSSV cố định bộ 20 ticket và biến thể hotfix. Mock LLM lấy seed theo ticket và trường nên có thể tái lập từng output với cùng bundle. Đã chạy lại 14 report eval trong workspace, khớp từng ticket và metric.

**Trạng thái bằng chứng:** CP1 chạy với Gemini thật. CLI tạo lại 14 report eval với `traced: true`. Đã đối chiếu toàn bộ 270 trace ID và version với Langfuse Cloud. Langfuse Prompt Management và registry cục bộ cùng trỏ `production` về v2. Ảnh dashboard nằm trong `submission/evidence/` để người chấm xem được khi project Langfuse ở chế độ riêng tư.

## 2. CP1 — Trace agent ADK

- Example 1, `df7bd4ce05aa36564bb724055be5b7be`, có hai span `call_llm` và span tool `say_hello` trong session `demo-session`. [Ảnh Example 1](../../submission/evidence/cp1-trace-example1.png) · [Trace](https://cloud.langfuse.com/project/cmxkigtts02krad0gbbcijwr7/traces/df7bd4ce05aa36564bb724055be5b7be).
- Example 2, `dc9f8926f9c8ae8211ae94eae0c2579a`, có tên trace `hello-agent-request`, hai tag `google-adk`, `cookbook` và metadata `example=named-trace`. [Ảnh Example 2](../../submission/evidence/cp1-trace-named.png) · [Trace](https://cloud.langfuse.com/project/cmxkigtts02krad0gbbcijwr7/traces/dc9f8926f9c8ae8211ae94eae0c2579a?traceTab=attributes).
- Example 3, `18bcd88ea4f082daf0cefc56b4a2147a`, có span `researcher` rồi `writer`. Hai generation ghi lần lượt 386 và 836 token, gồm token suy luận. `researcher` lưu kết quả vào `research_notes` trong session state. ADK chèn ghi chú đó vào instruction của `writer`. [Ảnh pipeline](../../submission/evidence/cp1-trace-pipeline.png) · [Trace](https://cloud.langfuse.com/project/cmxkigtts02krad0gbbcijwr7/traces/18bcd88ea4f082daf0cefc56b4a2147a).
- Example 4, `fa6b512252ecc0b9ab7adba6e4e1f1a9`, có span gốc `adk-request` và score NUMERIC `user-feedback = 1` với comment `The answer was helpful.`. Trace ID khớp dòng `Scored trace_id` từ CLI. [Ảnh score](../../submission/evidence/cp1-trace-score.png) · [Trace](https://cloud.langfuse.com/project/cmxkigtts02krad0gbbcijwr7/traces/fa6b512252ecc0b9ab7adba6e4e1f1a9?traceTab=scores).

`propagate_attributes` đặt thông tin trong context OpenTelemetry hiện tại. Trong tích hợp này, `runner.run()` chạy agent qua thread nền, nơi context chứa các thuộc tính vừa đặt không được kế thừa. `runner.run_async()` tạo span ngay trong context của khối `with`. Ở trace `dc9f8926f9c8ae8211ae94eae0c2579a`, dashboard hiển thị hai tag trong header và `example=named-trace` ở Metadata. [Tài liệu tích hợp Google ADK của Langfuse](https://langfuse.com/integrations/frameworks/google-adk).

## 3. CP2 — Release unit và baseline

- v1 có digest `sha256:417e8368e80dc27a`. Digest băm JSON của các trường cấu hình hiện diện trong bộ `model`, `params`, `prompt`, `tools` với thứ tự key ổn định, cả ở object lồng. Thứ tự phần tử trong list được giữ nguyên. `name`, `description` và `commit_message` dùng để mô tả nên được bỏ qua.
- Baseline v1 đạt score **75,00%**. Accuracy của category, priority và escalate lần lượt là **85%, 60%, 80%**. JSON hợp lệ 100%, lỗi tool 0%, p95 1.049,0 ms, chi phí mô phỏng 0,000065 USD/ticket. [Report baseline v1](../../submission/reports/eval-v1-417e8368.json).
- `priority` yếu nhất với 8/20 ticket sai. `T003` giao trễ 5 ngày cho khách VIP, v1 gán P3 trong khi gold là P1, trace `3a1efb1d5f30f31a4d7362b46156f913`. `T052` là hàng hỏng, v1 gán P3 trong khi gold là P2, trace `3c63802d77eb4dfa1c1028f5139cc73c`. Cả hai có version `v1-417e8368`. [Ảnh lọc version](../../submission/evidence/cp2-langfuse-filter-v1.png) · [Ảnh T003](../../submission/evidence/cp4-trace-v1-t003.png) · [Ảnh T052](../../submission/evidence/cp2-trace-v1-t052.png) · [Nhãn gold](../../data/tickets.jsonl).
- Trong bản sao tạm của project, đổi temperature của v1 từ 0,2 thành 0,3 sau `init` làm digest đổi thành `sha256:f749318531a3be89`. `eval --label production` dừng với exit code 1 và báo digest khác registry. Version xác định nội dung bundle đã phát hành. Nhãn `production` trỏ tới một version và có thể chuyển sang version khác. [Registry](../../release/registry.json).

## 4. CP3 — Eval gate

- Lệnh `eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/eval-v1-limit10.json` tạo candidate 10 ticket. Chạy `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json` trả **INCONCLUSIVE**, exit 2, vì 10 < 15. Gate dừng ở bước kiểm tra bằng chứng. [Report 10 ticket](../../submission/reports/eval-v1-limit10.json) · [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt).
- Lệnh `eval --bundle scratch/v1-temp.yaml` thử temperature 1,0 thay cho 0,2, giữ các trường pinned khác. Chạy `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-temp-1d133cb0.json` trả **FAIL**, exit 1. Score giảm từ 75,0% xuống 65,0%. `score_drop = 0,10` vượt ngưỡng 0,02. Bốn check còn lại đạt, gồm JSON hợp lệ 100%, lỗi tool 0%, p95 và cost đều có tỉ lệ 1,0. [Bundle thử](../../scratch/v1-temp.yaml) · [Report](../../submission/reports/eval-v1-temp-1d133cb0.json) · [Log gate](../../submission/evidence/cp3-gate-scratch.txt).
- INCONCLUSIVE yêu cầu thu đủ mẫu hoặc kết quả chấm trước khi quyết định. FAIL nghĩa là bằng chứng đủ và đã có ít nhất một vi phạm policy. So `score_drop` với production giúp giới hạn mức suy giảm trên cùng tập ticket. Ví dụ tăng temperature làm mất 10 điểm phần trăm dù cả hai ngưỡng tuyệt đối vẫn đạt.

## 5. CP4 — Candidate và phát hành

v2 thêm tiêu chí P1–P3, quy tắc chuyển cấp theo P1 và một ví dụ giao trễ cho khách VIP. Bundle giữ `logix-mini`, temperature 0,2, giới hạn 256 token và schema `lookup_order`. `T003` chuyển từ P3 thành P1, `T052` chuyển từ P3 thành P2, đều khớp nhãn gold. [Bundle v2](../../release/bundles/v2.yaml).

| Metric | v1 | v2 |
|---|---:|---:|
| Score | 75,00% | 93,33% |
| Category | 85% | 90% |
| Priority | 60% | 95% |
| Escalate | 80% | 95% |
| JSON hợp lệ | 100% | 100% |
| Lỗi tool | 0% | 0% |
| p95 | 1.049,0 ms | 1.080,2 ms |
| Chi phí mỗi ticket | 0,000065 USD | 0,000077 USD |

Prompt dài hơn làm tăng token đầu vào. p95 tăng 31,2 ms, tỉ lệ 1,0297 dưới giới hạn 1,3. Chi phí tăng 0,000012 USD/ticket, tỉ lệ 1,1846 dưới giới hạn 2,0. [Gate promote](../../submission/reports/rel-e784994c36-gate.json) · [CI cục bộ](../../submission/evidence/cp4-ci-local.txt).

- `rel-d00ec234a8` ghi `paused`. Với `--judge-timeout 0.3`, mỗi bên chấm 13/20 ticket (65%, dưới 90%). Production giữ v1. [Report gate](../../submission/reports/rel-d00ec234a8-gate.json).
- `rel-e784994c36` ghi `promoted`. Coverage trở lại 100%, gate PASS và production trỏ v2 `sha256:ab7187f65fce1d85`. [Report candidate](../../submission/reports/rel-e784994c36-candidate.json) · [Audit](../../release/audit_log.jsonl).
- So sánh cùng ticket `T003`. Trace v1 `3a1efb1d5f30f31a4d7362b46156f913` trả P3, field accuracy 0,67. Trace candidate v2 `3970af857ff1610169b64410090c5528` trả P1, field accuracy 1,00. [Ảnh Langfuse v1](../../submission/evidence/cp4-trace-v1-t003.png) · [Ảnh Langfuse v2](../../submission/evidence/cp4-trace-v2-t003.png).
- PR #1 chỉ thêm bundle v2. Workflow `eval-gate` chạy với baseline v1 và báo **Success**. PR được merge vào nhánh `day26-ci-base` sau khi check xanh. [PR v2 #1](https://github.com/wgnamlabs/K5-Track2-DAY26-TranQuangNam-2A202603516-LLMOps-AgentOps-Release-Observability/pull/1) · [GitHub Actions](https://github.com/wgnamlabs/K5-Track2-DAY26-TranQuangNam-2A202603516-LLMOps-AgentOps-Release-Observability/actions/runs/48988755839) · [Ảnh check xanh](../../submission/evidence/cp4-pr-green.png).

## 6. CP5 — Báo cáo sự cố hotfix

### Timeline diễn tập có trace, ngày 12/12/2026 (GMT+7)

- Khoảng 21:33:47, CLI `make-fault` sinh v3 từ production v2, digest `sha256:ed1f36cb22eec8e9`.
- 21:33:55, `rel-50109596f3` ghi `blocked`, giữ production ở v2. [Gate](../../submission/reports/rel-50109596f3-gate.json).
- 21:34:03, `rel-7888873908` ghi `override-promoted` cho incident `INC-2601`. Lý do ghi trong audit là diễn tập yêu cầu khẩn của Sales, chấp nhận tạm thời chi phí và độ trễ tăng để đo ảnh hưởng.
- 21:34:07, eval khi production đang ở v3 ghi nhận p95 1.918,4 ms và 0,001275 USD/ticket. Trace quan sát `40263683adad5db3ca9952c075ce2751` mang nhãn `v3-ed1f36cb`. [Ảnh production v3](../../submission/evidence/cp5-trace-production-v3.png) · [Report production v3](../../submission/reports/eval-v3-hotfix-ed1f36cb.json).
- 21:34:10, `rel-1310f5280d` ghi `rolled-back`. Production về v2 ở cả registry và Langfuse. [Audit](../../release/audit_log.jsonl).

### Nguyên nhân và tác động

`diff` cho thấy thay đổi pinned duy nhất là model `logix-mini` → `logix-pro`. Score tăng từ 93,33% lên 98,33%. Đổi model làm p95 tăng 838,2 ms và chi phí tăng 0,001198 USD/ticket. Gate FAIL vì `p95_latency_ratio = 1,7760` vượt 1,3 và `cost_ratio = 16,5584` vượt 2,0. [Diff bundle](../../submission/evidence/cp5-bundle-diff.txt) · [CI cục bộ](../../submission/evidence/cp5-ci-local.txt) · [Gate](../../submission/reports/rel-50109596f3-gate.json).

- `T003` cần lookup, trace hotfix `97e4318d59c800b0df1a79e580ff1432`. Output phân loại giống v2. Latency tăng từ 1.072,2 lên 1.909,8 ms và chi phí từ 0,00007755 lên 0,00129250 USD. [Ảnh T003](../../submission/evidence/cp5-trace-hotfix-1.png).
- `T007` không cần lookup, trace hotfix `d379ac78fa8e0b5f7f5fc3c3d740b401`. Output phân loại giống v2. Latency tăng từ 913,7 lên 1.749,1 ms và chi phí từ 0,00007590 lên 0,00126500 USD. Chi phí và latency tăng ngay cả với ticket không chạy tool. [Ảnh T007](../../submission/evidence/cp5-trace-hotfix-2.png).
- Hai trace hotfix mang version `cand-ed1f36cb`. Dùng trường `latency_ms_simulated` trong Metadata để đối chiếu độ trễ của mock LLM. Đồng hồ span trên giao diện đo wall time thực thi mã mô phỏng. [Baseline khi block](../../submission/reports/rel-50109596f3-baseline.json) · [Candidate khi block](../../submission/reports/rel-50109596f3-candidate.json).

Chỉ áp dụng hai ngưỡng tuyệt đối hiện có sẽ bỏ sót hotfix. JSON hợp lệ **100% ≥ 95%** và lỗi tool **0% ≤ 5%**. Hai check tương đối về latency và chi phí là lý do chặn.

### Xử lý và phòng ngừa

Lệnh rollback là `python src/run.py rollback --to-version 2 --reason "Khoi phuc v2 vi p95 va chi phi hotfix vuot policy gate-v1" --ticket INC-2601`. CLI mất **2.497 ms** trên máy này, gồm khởi động Python và đồng bộ nhãn lên Langfuse. Version 2 phải tồn tại trong registry, lệnh cần lý do và ticket để lưu vết. Rollback chỉ cập nhật nhãn và audit nên bỏ qua build, deploy và eval. [Log đo rollback](../../submission/evidence/cp5-rollback-live.txt).

Giữ check chi phí và latency tương đối cho mọi thay đổi model. Với override, giới hạn quyền phê duyệt, ghi người duyệt và ticket, đặt thời hạn, theo dõi p95 và chi phí trong cửa sổ diễn tập, rồi rollback khi vượt ngân sách.

PR #2 chỉ thêm hotfix được sinh từ v2. GitHub Actions chạy test công khai thành công. Bước eval gate dùng baseline v2, trả exit code 1 và check đỏ. **PR #2 đang mở và chưa merge.** [PR hotfix #2](https://github.com/wgnamlabs/K5-Track2-DAY26-TranQuangNam-2A202603516-LLMOps-AgentOps-Release-Observability/pull/2) · [GitHub Actions](https://github.com/wgnamlabs/K5-Track2-DAY26-TranQuangNam-2A202603516-LLMOps-AgentOps-Release-Observability/actions/runs/48988840311) · [Ảnh check đỏ](../../submission/evidence/cp5-pr-red.png).

## 7. Bonus

- **B1.** Test tăng canary 5% → 25% → 50% kiểm tra chỉ session mới nhận ngưỡng mới. Ví dụ bucket 10 ở stable khi ngưỡng 5%, nếu tính lại lúc ngưỡng 25% sẽ chuyển sang canary dù bucket cố định. Test abort kiểm tra danh sách drain có thứ tự, session cũ giữ cohort đến khi đóng và session mới luôn đi stable. [Test canary](../../tests/test_my_canary.py).
- **B2.** PSI giữa tập thường 20 ticket và toàn bộ 40 ticket cao điểm là **0,8588**, mức `drift`. Tỉ lệ giao trễ tăng 40% → 57,5%, hàng hỏng giảm 35% → 5%. Với cùng v2, eval hai mẫu 20 ticket cho score 93,33% → 91,67%, escalate 95% → 90%, JSON hợp lệ 100% → 95% và p95 1.080,2 → 1.115,1 ms. `P012` có JSON không hợp lệ, nên cả ba trường của ticket đó được chấm sai. Khác biệt quan sát được giữa hai mẫu nhỏ khi bundle giữ nguyên. Đề xuất theo dõi khi PSI ≥ 0,1, cảnh báo nếu PSI > 0,2 lặp lại trong hai cửa sổ đủ mẫu và kiểm tra coverage cùng metric chất lượng trước khi can thiệp. [Log PSI](../../submission/evidence/b2-drift.txt) · [Report thường](../../submission/reports/eval-v2-main.json) · [Report cao điểm](../../submission/reports/eval-v2-peak.json).

## 8. Khó khăn và cách xử lý

Lúc 21:32 GMT+7 ngày 12/12/2026, Gemini trả `429 RESOURCE_EXHAUSTED` do vượt quota 5 request/phút. Lần chạy lại giãn mỗi request Gemini ít nhất 13 giây trong tiến trình chạy, hoàn thành đủ bốn ví dụ với cùng project. [Log đã che thông tin xác thực](../../submission/evidence/cp1-gemini-quota.txt).

## 9. Tự đánh giá

- 11 test pass, 14 report eval có tổng cộng 270 trace khớp Langfuse, 4 gate report khớp kết quả cục bộ và 5 dòng audit đúng thứ tự.

**Tự chấm tạm thời 96/100 và bonus 10/10**, với giả định các test ẩn đều đạt. Chưa tính nhóm 4 điểm của C6 dành cho bản nộp hoàn chỉnh trên repo và LMS. [Rubric](../../RUBRIC.md).

- **C1 — 10/10.** Có bốn trace ADK với span gọi tool, tên và metadata, pipeline hai agent và score `user-feedback = 1`. Mục 2 giải thích cách `run_async()` giữ context OpenTelemetry và dẫn trace minh họa.
- **C2 — 15/15.** Có digest v1, baseline tái lập được và hai trace lỗi `priority`. Thử sửa bản sao v1 sau đăng ký cho thấy CLI từ chối eval khi digest khác registry. Phần 7 điểm kiểm thử digest chờ test ẩn.
- **C3 — 25/25.** Hai lần chạy gate minh họa INCONCLUSIVE do thiếu mẫu và FAIL do giảm score 10 điểm phần trăm. Mục 4 giải thích khi nào cần thu thêm bằng chứng và vì sao so với baseline. Phần 17 điểm kiểm thử gate chờ test ẩn.
- **C4 — 20/20.** v2 qua gate và tăng accuracy của `priority` từ 60% lên 95%. Có audit `paused` rồi `promoted`, ảnh so sánh cùng ticket và ảnh PR #1 check xanh. Phần 8 điểm kiểm thử release chờ test ẩn.
- **C5 — 20/20.** Hotfix do CLI sinh, có PR #2 check đỏ và audit `blocked`. Diff và hai trace xác nhận hồi quy về chi phí và độ trễ. Override có lý do và mã incident, sau rollback production về v2. Mục 6 dùng số liệu để giải thích vì sao hai ngưỡng tuyệt đối hiện tại bỏ sót hotfix.
- **C6 — 6/10.** Có ảnh để người chấm đối chiếu trace, log xử lý lỗi quota Gemini và phần tự đánh giá. Còn 4 điểm cho việc hoàn tất bản nộp trên repo và nộp link LMS.
- **B1 — 5/5.** Hai test kiểm tra việc giữ cohort khi tăng tỉ lệ canary và drain khi abort. Phần 3 điểm chức năng canary chờ test ẩn.
- **B2 — 5/5.** Có log PSI 0,8588, so sánh metric trên dữ liệu thường và cao điểm, cùng đề xuất cảnh báo theo hai cửa sổ đủ mẫu. Phần 2 điểm hàm PSI chờ test ẩn.

**Điều rút ra.** Qua lần gate `rel-50109596f3`, tôi thấy cần xem điểm phân loại cùng ngân sách độ trễ và chi phí. Hotfix tăng score từ 93,33% lên 98,33%. Riêng với `T007`, hai phiên bản trả cùng kết quả phân loại và đều bỏ qua tool, trong khi độ trễ mô phỏng tăng từ 913,7 lên 1.749,1 ms. Khi review một thay đổi model, tôi sẽ xem check nào vượt ngưỡng rồi đối chiếu cùng một ticket giữa hai phiên bản để xác định phần nào gây chênh lệch. [Report gate](../../submission/reports/rel-50109596f3-gate.json) · [Ảnh trace T007](../../submission/evidence/cp5-trace-hotfix-2.png).

## 10. Tài liệu tham khảo

- Hướng dẫn bài lab [CHECKPOINTS.md](../../CHECKPOINTS.md), [RUBRIC.md](../../RUBRIC.md) và [SUBMISSION.md](../../SUBMISSION.md).
- [Langfuse Google ADK cookbook](https://langfuse.com/integrations/frameworks/google-adk), [Google ADK Workflow](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md).
- Codex hỗ trợ đọc repo, cài TODO, thiết kế bundle thử, chạy CLI/test, thu bằng chứng Langfuse và GitHub Actions, rồi soạn bản tự đánh giá để học viên kiểm tra lại.
