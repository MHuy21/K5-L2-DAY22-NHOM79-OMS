# Báo cáo cá nhân Day 22 OMS

- Họ tên: Phạm Minh Quân
- MSSV: 2A202603307
- Nhóm: NHOM79 — Level L2, ca chiều, gói `class-b`

## Phần việc phụ trách

**OMS chính (job 3–4, sửa prelabel):** `d22_wb11.jpg`–`d22_wb20.jpg`. Soát lại box prelabel trên từng ảnh: đổi `seat` đúng theo hông người (S3 trái ảnh, S4 giữa, S5 phải ảnh), đặt `age=child` và bật `can_review` cho trẻ, chuẩn hoá `belt` theo quy ước calibration (chỉ `fastened` khi thấy dây chéo vai–hông; chỉ thấy đai ghế trẻ thì `unknown`), bổ sung box người / `child_seat` / `item` bị thiếu và xoá box thừa.

**Pose chính (pose job 1):** `d22_wb01.jpg`, `d22_wb03.jpg`, `d22_wb04.jpg`, `d22_wb05.jpg`. Vẽ skeleton 17 điểm theo ID phía ảnh (số chẵn 2–16 bên phải ảnh, số lẻ 3–17 bên trái, 1 = mũi); điểm che là `occluded`, ngoài khung là `outside`; `seat` khớp với box người tương ứng trong OMS.

**Gán độc lập lần 2:** OMS `d22_wb08.jpg` (task `OMS2-B`); pose `d22_wb08.jpg`, `d22_wb13.jpg`, `d22_wb20.jpg` (task `Pose2-B`). Không mở job hay XML của A trước khi cả hai export xong bản lần 2.

**Hồ sơ QC:** tổng hợp review log từ nháp hai người thành `qc/review_log.csv` (Mốc C7).

## Đóng góp và kiểm chéo

**Review chéo phần của A:** OMS `d22_wb01.jpg`–`d22_wb10.jpg` và pose job 2 (`d22_wb08.jpg`, `d22_wb09.jpg`, `d22_wb13.jpg`, `d22_wb20.jpg`), mở ảnh thật đối chiếu theo 8 câu QC, không chỉ dựa vào checker.

**Ca đã giải quyết:** tại `d22_wb04.jpg`, box người có `can_review` bị checker báo `R_PENDING` (mã annotation `92258c17549c4aac-b2`) — đối chiếu ảnh xác nhận đây là trẻ đúng quy ước, giữ flag và ghi rõ căn cứ trong review log, không xoá flag theo phản xạ.

**Phân xử G2:** cùng A ngồi chung xử lý các bất đồng từ `reports/double`: belt trẻ `d22_wb13.jpg` chốt `unknown` (chỉ thấy đai ghế trẻ), box người `d22_wb13.jpg` / `d22_wb15.jpg` chọn bên ôm sát phần nhìn thấy hơn, và bật `can_review` cho các box trẻ ở `d22_wb13.jpg`, `d22_wb15.jpg`, `d22_wb17.jpg`, `d22_wb18.jpg`, `d22_wb20.jpg`.

**Sửa sau phân xử (GĐ6):** áp các quyết định trên vào job 3–4 và pose job 1 của mình, rồi export `exports/after/pose.xml`.

## Bằng chứng

- `qc/review_log.csv` — 12 dòng ghi nhận vấn đề và trạng thái, reviewer là người kiểm chéo (Dương Mạnh Huy với phần của tôi).
- `reports/after/summary.json` — `n_error: 0`, `n_poses: 10`; các cờ `R_PENDING` còn lại là `can_review is set` cho box trẻ đã xác nhận đúng: `d22_wb04.jpg` (`92258c17549c4aac-b2`), `d22_wb08.jpg` (`845c2db7baf30990-b3`), `d22_wb13.jpg` (`b3c031e8f6ed0651-b3`), `d22_wb15.jpg` (`1d68e48fb28ae4c4-b2`), `d22_wb17.jpg` (`6ff1d6acf6ed5832-b2`), `d22_wb18.jpg` (`7056a4b8651142f5-b1`), `d22_wb20.jpg` (`899305b791615060-b1`).
- `reports/before/` và `reports/compare/` — trước/sau khi sửa theo phân xử. Thư mục `reports/` không đưa lên fork; chạy lại bằng lệnh trong `group_report.md`.
- `exports/after/pose.xml` — bản pose sau sửa (Mốc C5, commit `dff9d09`).
- `exports/before/pose.xml` — bản pose lần đầu (Mốc C3, commit `951e224`).
