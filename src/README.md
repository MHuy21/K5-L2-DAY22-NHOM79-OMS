# Mã bài làm

Công cụ bonus của NHOM79. Chạy từ gốc repo, trong `.venv` đã cài `requirements.txt`.

## compare_double — liệt kê bất đồng giữa hai lượt gán độc lập

```text
python -m src.compare_double --first exports/before --second work/double --manifest work/images.jsonl --out reports/double
```

**Đầu vào**

- `--first`: thư mục chứa `oms.xml` và `pose.xml` của lượt gán đầu.
- `--second`: thư mục chứa các XML gán độc lập. Tên tệp bắt đầu bằng `oms` (box) hoặc `pose` (skeleton).
- Chỉ so các ảnh có trong lượt hai.

**Kết quả**

- `reports/double/disagreements.csv`: mỗi dòng một bất đồng, gồm ảnh, loại, seat, chi tiết và mã annotation của hai bên.
  - Box: thiếu hoặc thừa, lệch lớp, `seat`, `age`, `belt`, `can_review`, `occluded`, IoU dưới ngưỡng trong `config/thresholds.yaml`.
  - Pose: thiếu hoặc thừa skeleton theo seat, lệch trạng thái điểm, điểm cách nhau quá ngưỡng pixel.
- `reports/double/summary.json`: phạm vi ảnh đã so và tỷ lệ trùng của từng cặp skeleton.

**Cách review đối chiếu**

Mở ảnh của từng dòng trong CVAT, quyết định bên nào đúng, rồi ghi vào `qc/review_log.csv` với `status` và `reason` do người kiểm điền.

**Giới hạn**

- Không biết bên nào đúng.
- Đối tượng mà cả hai người cùng bỏ sót hoặc cùng gán sai thì không phát hiện được.
- Box ghép theo IoU từ 0,50 trở lên. Hai box lệch quá xa sẽ hiện thành một thiếu và một thừa.
- Skeleton ghép theo `seat`. Gán khác seat sẽ hiện thành một thiếu và một thừa.

## merge_exports — gộp export từ hai máy

Mỗi thành viên gán phần ảnh của mình trong CVAT riêng, export **CVAT for images 1.1**, rồi gộp:

```text
python -m src.merge_exports --out exports/before/oms.xml work/parts/before/oms_A.xml work/parts/before/oms_B.xml
python -m src.merge_exports --out exports/before/pose.xml work/parts/before/pose_A.xml work/parts/before/pose_B.xml
```

- `oms.xml` phải đủ 20 ảnh bài làm và không có skeleton; `pose.xml` phải đủ 8 ảnh pose và không có box.
- Báo lỗi nếu thiếu ảnh, trùng ảnh giữa hai phần hoặc kích thước ảnh lệch manifest.
- Nhãn được chép nguyên, đánh lại `id` ảnh theo thứ tự tên, bỏ khối `<meta>`.

## verify_two_members — kiểm bài nộp cho nhóm 2 người

```text
python -m src.verify_two_members
```

Lệnh `python -m oms_lab verify-submission` yêu cầu 4–5 thành viên và dừng ở đó, chưa kiểm phiếu QC, review log và XML. Công cụ này chỉ thay quy tắc sĩ số thành đúng 2 người, rồi chạy nguyên `validate_submission` của đề. Không sửa mã trong `oms_lab/`.

## Test

```text
python -m pytest src -q
```

## Nguồn

Mã được viết với sự hỗ trợ của AI (Claude), dùng lại các hàm trong `oms_lab/`. Nhóm chịu trách nhiệm kiểm lại kết quả trên ảnh.
