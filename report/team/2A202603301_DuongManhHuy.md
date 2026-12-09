# Báo cáo cá nhân Day 22 OMS

Dương Mạnh Huy · 2A202603301 · NHOM79.

## Phần việc phụ trách

- **OMS lượt đầu:** `d22_wb01`–`d22_wb10`, bắt đầu từ nhãn nháp của model, kiểm và sửa trên ảnh.
- **Pose lượt đầu:** `d22_wb08`, `d22_wb09`, `d22_wb13`, `d22_wb20`, bắt đầu từ nhãn nháp của model, kiểm và sửa trên ảnh.
- **OMS độc lập lần hai:** `d22_wb11`, `d22_wb13`, `d22_wb15`, `d22_wb17`, gán tay, không dùng model.
- **Review chéo:** OMS `d22_wb11`–`d22_wb20`, pose `d22_wb01`, `d22_wb03`, `d22_wb04`, `d22_wb05`.
- **Khác:** cài gói ảnh, `TEAM.md`, công cụ trong `src/`, gộp XML của hai người, phiếu QC, báo cáo nhóm.

## Đóng góp và kiểm chéo

**Ca đã giải quyết — `d22_wb08.jpg`, ghế S3**

- Lượt đầu tôi giữ người ở S3 là `adult` theo nhãn nháp của model và không có `child_seat`.
- Bản gán độc lập của Quân gán `child` và có `child_seat`.
- Tôi mở lại ảnh, đổi thành `child`, bật `can_review` và vẽ thêm `child_seat`.
- Căn cứ nhìn thấy trên ảnh: người ở S3 ngồi trong ghế trẻ em. Guideline coi người nhỏ ngồi trên ghế trẻ là căn cứ để gán `child`.
- Bài học: nhãn nháp của model có thể sai tuổi và sót ghế trẻ, phải soát từng người trên ảnh.

**Kiểm chéo phần của Quân**

Tôi đối chiếu bằng checker, công cụ `compare_double` và việc so `seat` giữa skeleton với box `person`. Quân sửa trong task của mình, tôi gộp và chạy lại checker. Riêng `belt` ở w13 chốt sau cùng và được đổi trực tiếp trong XML.

| Ảnh | Phát hiện | Kết quả ở bản sau sửa |
|---|---|---|
| w03 | Hai skeleton cùng ghi S3, trong khi hai box người là S3 và S5 | Đã sửa skeleton bên phải thành S5 |
| w13, w15, w17, w18, w20 | Box trẻ chưa bật `can_review` | Đã bật cả 5 box |
| w01 | Skeleton S3 ngoài scope vì không có điểm đầu nào (ID 1–5) | Quân chỉnh vị trí vai, hông, gối; 5 điểm đầu vẫn là `outside`, nên vẫn ngoài scope |
| w13 | `belt` của trẻ S3 lệch giữa hai lượt (`not_fastened` / `unknown`) | Chốt `unknown` vì chỉ thấy đai của ghế trẻ em |
| w13, w15 | Box người lệch giữa hai lượt, IoU 0,83 và 0,84, dưới ngưỡng 0,85 | Giữ box của lượt đầu |

## Bằng chứng

| Nội dung | Ảnh và mã annotation |
|---|---|
| Ca w08 | `d22_wb08.jpg`: person `845c2db7baf30990-b3`, child_seat `845c2db7baf30990-b1` |
| Skeleton w03 | `d22_wb03.jpg`: `736df97a23bc2eb4-p2` |
| Skeleton w01 | `d22_wb01.jpg`: `e8e680bd647e83b3-p1` |
| `can_review` | `b3c031e8f6ed0651-b3`, `1d68e48fb28ae4c4-b2`, `6ff1d6acf6ed5832-b2`, `7056a4b8651142f5-b1`, `899305b791615060-b1` |

- Phiếu QC: [qc/qc_form.csv](../../qc/qc_form.csv). Review log: [qc/review_log.csv](../../qc/review_log.csv).
- Commit liên quan: `852cad4` (manifest, `TEAM.md`), `8a004ea` và `360d982` (công cụ), `fa16e27` (gộp lượt đầu), `dff9d09` và `b7db7f4` (bản sau sửa), `25fa4b9` (phiếu QC).
