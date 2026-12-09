# Báo cáo nhóm Day 22 OMS

NHOM79 · L2 ca chiều · 2 thành viên.

## Seat map và bộ dữ liệu

- **Ca và gói:** ca chiều, gói `class-b`, 20 ảnh `d22_wb01.jpg`–`d22_wb20.jpg`, kích thước 960×640. Pose trên 8 ảnh: w01, w03, w04, w05, w08, w09, w13, w20.
- **Manifest:** [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl), giữ nguyên bản do `install-pack` tạo. SHA-256 của 20 ảnh khớp manifest.
- **Seat map:** `config/seat_maps/zoe_rear.json` (`zoe_rear_v1`), camera nhìn hàng ghế sau Renault Zoe.

  | Ghế | Trạng thái |
  |---|---|
  | S1, S2 | `not_present`, không gán |
  | S3 | bên trái ảnh, quan sát được |
  | S4 | giữa băng sau, quan sát được |
  | S5 | bên phải ảnh, quan sát được |

  Ghế của người được xác định theo vị trí hông trên bệ ghế.
- **Giấy phép:** SVIRO (Dias da Cruz và cộng sự, WACV 2020; DFKI), CC BY-NC-SA 4.0, dùng phi thương mại. Ảnh là render tổng hợp, không có người thật.
- **Phạm vi dữ liệu trong fork:** không đưa ảnh lớp, gói ZIP hay prelabel lên repo.

## Before/after và ca khó

**Số liệu checker**

| | Ảnh | Box | Skeleton | ERROR | REVIEW |
|---|---|---|---|---|---|
| Before | 20 | 31 | 10 | 0 | 6 |
| After | 20 | 32 | 10 | 0 | 7 |

**Bất đồng giữa hai lượt gán độc lập** (OMS: w08, w11, w13, w15, w17; pose: w08, w13, w20)

`compare_double` liệt kê 14 bất đồng. Hai lượt gán trùng nhau ở w11.

| Ảnh | Seat | Bất đồng (lượt đầu / độc lập) | Cách xử lý và lý do |
|---|---|---|---|
| w08 | S3 | `age`: adult / child | Sửa thành `child`, bật `can_review`. Lượt đầu giữ nguyên `adult` của nhãn nháp từ model |
| w08 | S3 | `child_seat`: không có / có | Thêm `child_seat` ở S3, model đã bỏ sót |
| w13 | S3 | `belt`: not_fastened / unknown | Chốt `unknown`: chỉ thấy đai của ghế trẻ em, không đủ căn cứ về dây an toàn của xe |
| w13 | S3 | `can_review`: tắt / bật | Bật: guideline yêu cầu mọi ca `child` phải bật |
| w13 | S3 | Box lệch, IoU 0,83 | Giữ box của lượt đầu |
| w15 | S5 | `can_review`: tắt / bật | Bật, cùng lý do |
| w15 | S5 | Box lệch, IoU 0,84 | Giữ box của lượt đầu |
| w17 | S3 | `can_review`: tắt / bật | Bật, cùng lý do |
| w08 | S3 | Pose lệch điểm và trạng thái điểm (tỷ lệ điểm visible khớp 63%) | Giữ skeleton của lượt đầu |
| w13 | S3 | Pose lệch điểm và trạng thái điểm (tỷ lệ điểm visible khớp 31%) | Giữ vị trí điểm của lượt đầu, đổi điểm 6 và 15 từ `occluded` sang `visible` |
| w08 | S3/S5 | Skeleton bên phải khác seat: S5 / S3 | Giữ S5: cùng ghế với box người bên phải. Bản độc lập còn để giá trị mặc định S3 |
| w20 | S3/S5 | Skeleton khác seat: S5 / S3 | Giữ S5: cùng ghế với box người. Bản độc lập còn để giá trị mặc định S3 |

**Ca khó và pose chưa đủ scope**

| Ảnh | Mã annotation | Vấn đề | Bằng chứng nhìn thấy |
|---|---|---|---|
| w08 | `845c2db7baf30990-b3`, `845c2db7baf30990-b1` | Trẻ bị gán `adult`, sót `child_seat`; đã sửa | Người ở S3 ngồi trong ghế trẻ em |
| w01 | `e8e680bd647e83b3-p1` | Skeleton chưa đủ scope: không có điểm đầu nào (ID 1–5) | 10 điểm thân và chân `visible`; 5 điểm đầu đánh `outside` |
| w03 | `736df97a23bc2eb4-p2` | Skeleton bên phải ghi nhầm S3; đã sửa S5 | Người bên phải ảnh, trùng ghế với box person S5 |
| w13 | `b3c031e8f6ed0651-b3` | Hai lượt gán bất đồng về `belt` của trẻ; chốt `unknown` | Chỉ thấy đai của ghế trẻ em |

## QC và quyết định bàn giao

- Phiếu QC: [qc/qc_form.csv](../../qc/qc_form.csv)
- Review log: [qc/review_log.csv](../../qc/review_log.csv)
- **Quyết định:** Release (đề xuất của nhóm).
- **Căn cứ:**
  - Checker bản sau sửa: 0 ERROR; 7 dòng REVIEW đều là `R_PENDING` của các ca trẻ đã bật `can_review`.
  - Lỗi trẻ bị gán `adult` ở w08 (`845c2db7baf30990-b3`) đã sửa trước khi bàn giao.
  - Phiếu QC: cả 8 mục `yes`.
  - Nhóm không có gold nên không tự tính được tỷ lệ lỗi box và độ đúng thuộc tính; Coach tính theo gold của ca.
  - Còn tồn tại: skeleton w01 chưa đủ scope (nêu ở trên).

**Giới hạn**

- Nhóm 2 người nên không có reviewer riêng: mỗi người review phần của người kia. Với w11, w13, w15, w17, người gán độc lập lần hai cũng là người review.
- Hai người cùng bỏ sót một đối tượng thì cả đối chiếu lẫn công cụ đều không phát hiện được.
- Nguồn dữ liệu không có nhãn dây an toàn đã xác nhận; `belt` được gán theo những gì nhìn thấy.

## Phân công và lệnh chạy lại

Phân công chi tiết: [TEAM.md](../../TEAM.md).

**Lệnh chạy lại** (từ gốc repo, sau khi cài `requirements.txt` và gói `class-b`):

```text
python -m oms_lab install-pack --pack "../class-b-student"
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m src.verify_two_members
python -m pytest src -q
```

**Gộp nhãn từ hai máy**

Mỗi thành viên gán phần ảnh của mình trong CVAT chạy trên máy riêng, nên bốn XML nộp được gộp bằng `python -m src.merge_exports` (nhãn chép nguyên, bỏ khối `<meta>`). Riêng `belt` của trẻ ở w13 (`b3c031e8f6ed0651-b3`) được đổi thành `unknown` trực tiếp trong XML sau khi chốt, không export lại từ CVAT. Các tệp export từng người nằm trong `work/`, không đưa lên fork.

**Kiểm bài nộp cho nhóm 2 người**

Coach đã đồng ý nhóm làm 2 người. Lệnh `python -m oms_lab verify-submission` yêu cầu 4–5 thành viên nên dừng với thông báo:

```text
invalid input: TEAM.md: list 4 or 5 members with distinct MSSVs in the Thành viên table
```

Lệnh dừng ở bước đó và chưa kiểm phiếu QC, review log, XML. Vì vậy nhóm dùng `python -m src.verify_two_members`: chỉ thay quy tắc sĩ số, còn lại chạy nguyên `validate_submission` của đề.

**Công cụ bonus**

`compare_double` liệt kê bất đồng giữa hai lượt gán độc lập, dùng để chọn chỗ cần mở ảnh kiểm lại. Cách dùng, đầu vào và giới hạn: [src/README.md](../../src/README.md).

```text
python -m src.compare_double --first exports/before --second work/double --manifest work/images.jsonl --out reports/double
```

Lệnh này cần các XML gán độc lập trong `work/double/`, vốn không nằm trong fork.

**Công cụ AI:** nhóm dùng Claude để viết công cụ trong `src/`, gộp XML, đọc lỗi checker, soạn bằng chứng phiếu QC từ XML và soạn nháp báo cáo; thành viên kiểm lại trên ảnh và quyết định.

**Nhãn nháp từ model:** lượt gán đầu của thành viên A (OMS w01–w10, pose w08, w09, w13, w20) bắt đầu từ nhãn nháp do model chạy trên máy cá nhân tạo ra, sau đó thành viên kiểm và sửa trên ảnh:

- người: `yolo11x-seg` (Ultralytics, COCO);
- ghế trẻ và đồ vật: `yoloe-26s-seg` với mô tả bằng chữ;
- pose: `rtmo-l` (OpenMMLab).

Lượt gán độc lập lần hai không dùng model. Ảnh không được gửi ra ngoài máy.
