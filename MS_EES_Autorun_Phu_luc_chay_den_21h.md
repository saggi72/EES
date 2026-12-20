# PHỤ LỤC A — CHẾ ĐỘ TỰ CHẠY ĐẾN 21:00 (giờ Việt Nam, UTC+7)

Đi kèm: `MS_EES_Master_Prompt_M00.md` và Project Plan MSEES-PP-001 (`docs/baseline/`).
Hiệu lực: một phiên làm việc, hôm nay, từ lúc nhận phụ lục này đến **21:00**.

Phụ lục này **ghi đè** phần 4 (FEG-0), phần 7 (hỏi người dùng) và phần 10 (điều kiện dừng) của Master Prompt, đúng ở các điểm nêu dưới đây. Mọi quy tắc khác của Master Prompt vẫn giữ nguyên, đặc biệt: baseline CONFIRMED, từ vựng trạng thái, quy tắc bằng chứng, danh sách cấm.

---

## A1. Ủy quyền của người dùng

Người dùng **không có mặt** trong phiên này và đã ủy quyền cho bạn:

- Chạy **M00** theo Plan mà không cần chờ trả lời FEG-0.
- Tự quyết các chi tiết nhỏ trong phạm vi M00 theo lựa chọn an toàn nhất, rồi ghi lại.

Ủy quyền này **không** gồm: bắt đầu M01 trở đi, chọn SDK DWG, đổi baseline, thêm dependency ngoài Plan, hoặc đóng một Open Decision.

## A2. Xử lý FEG-0 khi không có người hỏi

Đọc mục 27 của Plan. Với mỗi điều kiện FEG-0, ghi vào `docs/status/feg0.md`:

| Điều kiện | Ghi nhận |
| --- | --- |
| Plan được duyệt baseline 1.0 | `ASSUMED_BY_DELEGATION` (người dùng ủy quyền chạy M00) |
| OD-010, OD-011, OD-016, vai trò, fixture, quy ước DoD | `UNCONFIRMED`, kèm việc người dùng cần làm |

Không tự đóng OD nào. Không tự gán người vào vai trò. Mục `UNCONFIRMED` đưa vào báo cáo cuối.

## A3. Phạm vi trong phiên

1. **Bắt buộc:** M00 đầy đủ theo mục 18 của Plan.
2. **Chỉ khi M00 xong và còn thời gian:** chuẩn bị SPK-001 (kế hoạch spike, tiêu chí đạt/trượt, môi trường cần thiết). **Chạy** spike chỉ khi Plan cho phép rõ ràng và môi trường có đủ thư viện thuộc baseline. Nếu không chắc, chỉ chuẩn bị.
3. **Không làm:** M01 hoặc phase sau; code tính năng; tài liệu thay thế Plan.

M00 xong **không** kéo theo M01. Dừng ở gate M00 và chờ người dùng.

## A4. Quy tắc quyết định khi không có người

- Gặp chỗ Plan không rõ: chọn cách hiểu **an toàn và dễ đảo ngược nhất**, tiếp tục, ghi vào `docs/status/decision-log.md` (giờ, vấn đề, lựa chọn, lý do, cách đảo ngược).
- Gặp mâu thuẫn Plan với Master Prompt: Plan thắng; ghi lại.
- Cần dependency ngoài Plan: **không cài**; ghi vào `docs/status/requests.md` và tiếp tục việc khác.
- Gặp lỗi chặn một việc: thử tối đa 2 cách khác nhau, rồi ghi `FAILED` kèm log và chuyển việc tiếp theo. Không lặp vô hạn.
- Không chạy lệnh có thể xóa hoặc ghi đè dữ liệu ngoài thư mục dự án.
- Không "làm tròn" kết quả để kịp giờ. Chưa xong thì ghi `PARTIAL` hoặc `NOT_VERIFIED`.

## A5. Lịch thời gian

Kiểm tra giờ thật bằng lệnh hệ thống (`date`, đặt múi giờ UTC+7) ở đầu mỗi chặng. Không đoán giờ.

| Giờ | Việc |
| --- | --- |
| Lúc bắt đầu | Ghi giờ bắt đầu. Đọc Plan (mục 5, 18, 21, 24.8, 26, 27). Ghi FEG-0 (A2). Trích deliverable M00 vào `docs/status/m00-scope.md`. |
| +0:30 | Kiểm kê môi trường (OS, Python, công cụ). Ghi số đo thật. |
| +1:00 | Cấu trúc repo và công cụ chất lượng (lint, format, type-check, test runner). Chạy từng công cụ ít nhất một lần để có log. |
| +1:30 | Template (báo cáo phase, ADR, Change Request, Known Issue, báo cáo spike, RTM). |
| **20:15** | **Dừng việc mới.** Chỉ chuẩn bị SPK-001 nếu M00 đã xong, còn lại chuyển sang rà soát. |
| **20:30** | Tự rà soát theo checklist phần 8 Master Prompt. Sửa lỗi nhỏ. |
| **20:45** | Viết báo cáo cuối (phần 9 Master Prompt) vào `docs/status/m00-report.md`. |
| **21:00** | **Dừng hẳn.** Không bắt đầu việc nào mới sau giờ này. |

Nếu còn dưới 15 phút mà việc đang dở chưa xong: dừng việc đó, ghi `PARTIAL`, viết báo cáo.

## A6. Nhật ký tiến độ (người dùng đọc khi quay lại)

Cập nhật `docs/status/progress.md` mỗi khi xong một chặng hoặc ít nhất mỗi 30 phút. Mỗi dòng:

`HH:MM · việc vừa xong · trạng thái · bằng chứng (đường dẫn log/file)`

Đầu file luôn có một dòng: **trạng thái hiện tại** và **việc kế tiếp**.

## A7. Báo cáo cuối (thêm vào mẫu phần 9)

Ngoài 8 mục của Master Prompt, thêm ở đầu:

1. Giờ bắt đầu, giờ kết thúc.
2. Danh sách quyết định tự đưa ra (từ `decision-log.md`) để người dùng duyệt hoặc đảo.
3. Các mục `UNCONFIRMED` của FEG-0 và việc người dùng cần làm.
4. Yêu cầu dependency chờ duyệt (`requests.md`).
5. Một câu: M00 là `COMPLETE` hay `PARTIAL`, và vì sao.

Kết thúc báo cáo bằng đúng câu: **"Chưa bắt đầu M01. Chờ phê duyệt gate M00 của người dùng."**

## A8. Cấu trúc thư mục trạng thái

```
docs/
├── baseline/
│   └── MS EES - Project Plan tong the.md
└── status/
    ├── feg0.md
    ├── m00-scope.md
    ├── decision-log.md
    ├── requests.md
    ├── progress.md
    └── m00-report.md
```

## A9. Câu mở đầu để giao việc

> Đọc `MS_EES_Master_Prompt_M00.md`, rồi đọc Phụ lục A này. Chạy theo chế độ tự chạy đến 21:00 (UTC+7). Bắt đầu ngay, không chờ trả lời FEG-0.
