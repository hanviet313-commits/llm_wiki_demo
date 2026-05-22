# Schema

## Cấu trúc wiki

- `raw/`: lưu nguồn dữ liệu thô.
- `wiki/concepts/`: lưu khái niệm nghiệp vụ.
- `wiki/entities/`: lưu thực thể như vật tư, chứng thư, nguồn dữ liệu.
- `wiki/sources/`: lưu trang tóm tắt nguồn.
- `wiki/index.md`: mục lục điều hướng.
- `wiki/log.md`: nhật ký ingest.

## Quy tắc

1. Không sửa dữ liệu gốc trong `raw/`.
2. Mỗi trang vật tư phải liên kết tới concept liên quan.
3. Giá tham chiếu không phải kết luận định giá cuối cùng.
4. Nếu dữ liệu thiếu, cần chuyên viên kiểm tra.
