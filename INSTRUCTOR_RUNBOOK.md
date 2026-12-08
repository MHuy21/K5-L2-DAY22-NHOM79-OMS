# Demo 60 phút

Dùng ảnh `d22_d01`–`d22_d06`. Các XML checkpoint minh họa luồng kiểm box offline. Khi demo CVAT, [tạo task và nạp cấu hình nhãn](STUDENT_LAB.md#tạo-task-cvat) trước, rồi dùng ảnh demo thay ảnh bài làm. Chuẩn bị task Pose riêng cho `d22_d02` và `d22_d05`.

| Phút  | Việc                                                                                                                                           | File                                                    |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 40–50 | Chạy checker trên D2. Kỳ vọng ERROR vì một người bị gán S1. Người bị xóa khỏi `d22_d01` và `d22_d05` thì script không tự biết — phải nhìn ảnh. | lệnh bên dưới                                           |
| 50–60 | So D2 với D3. Đi qua phiếu QC 4 và nhắc nhóm xuất đủ bốn XML. Giao `STUDENT_LAB.md` và đúng một gói.                                           | Sáng `class-a-student.zip`, chiều `class-b-student.zip` |

```text
python -m oms_lab normalize --input demo/checkpoints/D2_with_errors.xml --manifest data/manifests/images.jsonl --out work/demo-before
python -m oms_lab check --input work/demo-before --out reports/demo-before --config config/lab.yaml
python -m oms_lab normalize --input demo/checkpoints/D3_corrected.xml --manifest data/manifests/images.jsonl --out work/demo-after
python -m oms_lab check --input work/demo-after --out reports/demo-after --config config/lab.yaml
python -m oms_lab compare --before reports/demo-before --after reports/demo-after --out reports/demo-compare
```

`demo reset` từ chối mọi task không nằm trong `demo_allowlist` của `config/lab.yaml`.

Đọc README của repo Coach riêng để xem hướng dẫn phát gói và chấm.
