# Phân tích và thiết kế: Viettel Tower Access Log CLI

## 1. Input / Output

| Chức năng | Input | Output / trường hợp thường | Bẫy và thông báo |
|---|---|---|---|
| Xem lượt gần nhất | k là số nguyên dương | In tối đa k lượt theo thứ tự mới nhất trước, định dạng `i. HH:MM | k không phải số nguyên dương: `Lỗi: Số lượt phải là số nguyên dương`; k lớn hơn nhật ký: in tất cả |
| Ghi lượt quẹt | Mã thẻ, giờ HH:MM | Chuẩn hóa mã thẻ thành VT + 4 chữ số in hoa, thêm vào cuối nhật ký | Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`; giờ sai: `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`; giờ sớm hơn lượt cuối: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)`. Dữ liệu sai không làm đổi nhật ký; giờ bằng lượt cuối hợp lệ |
| Tra cứu số lượt | Mã thẻ | In số lượt của thẻ, không phân biệt hoa thường | Mã thẻ sai báo lỗi định dạng mã thẻ |
| Tra cứu giờ đông nhất | Không cần input | In giờ có nhiều lượt nhất và số lượt; nếu hòa chọn giờ sớm hơn | Nhật ký rỗng trả về (None, 0), CLI báo nhật ký chưa có lượt |
| Đo hiệu năng | Không cần input; n=20.000, 40.000, 80.000 | In thời gian trung bình (ms) cho một lần gọi hai hàm và tỉ lệ so với n trước | Thời gian phụ thuộc máy, phiên bản Python và tải hệ thống |
| Menu phụ | 1 hoặc 2 | Chạy tra cứu tương ứng | Khác 1/2: `Lựa chọn không hợp lệ.` |
| Menu chính | 1–5 | Chạy chức năng hoặc thoát | Khác 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; thoát in `Đã lưu nhật ký. Tạm biệt!` |

## 2. Luồng chương trình

1. Khởi tạo nhật ký bằng `make_logs()`.
2. Hiển thị menu chính và đọc lựa chọn.
3. Nếu chọn xem gần nhất: kiểm tra k, lấy lát cắt cuối nhật ký rồi đảo thứ tự; không sửa dữ liệu gốc.
4. Nếu chọn ghi lượt: chuẩn hóa và kiểm tra mã thẻ, phân tích giờ, kiểm tra không lùi thời gian; chỉ khi tất cả hợp lệ mới append.
5. Nếu chọn tra cứu: hiển thị menu phụ; đếm mã thẻ hoặc quét nhật ký để lập 24 bộ đếm giờ.
6. Nếu chọn đo: tạo nhật ký giả lập cho từng n, dùng timeit đo trung bình một lần gọi, in thời gian và hệ số so với dòng trước.
7. Nếu chọn thoát: in lời chào và kết thúc; các lựa chọn sai báo lỗi rồi quay lại menu.

## 3. Big-O

Gọi n là số lượt quẹt trong nhật ký và k là số lượt cần xem.

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt gần nhất | O(k) | O(k) | Cắt k phần tử cuối, đảo thứ tự và tạo bản sao các lượt |
| Ghi lượt | O(1) trung bình | O(1) | Kiểm tra dữ liệu và append; append list có chi phí trung bình hằng số |
| Đếm lượt theo thẻ | O(n) | O(1) | Duyệt toàn bộ nhật ký, chỉ giữ biến đếm |
| Giờ đông nhất | O(n) | O(1) | Duyệt n lượt và dùng đúng 24 bộ đếm cố định |

## 4. Số đo trên máy

- Python: 3.13.5
- Đo bằng timeit, 10 lần lặp; báo thời gian trung bình cho một lần gọi.
- Môi trường thực thi: máy chạy bài trong phiên này.

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---:|---:|---:|
| 20.000 | 0.97 | 1.14 |
| 40.000 | 2.01 (x2.1) | 2.07 (x1.8) |
| 80.000 | 3.84 (x1.9) | 4.27 (x2.1) |

Nhận xét: Khi n tăng gấp đôi, thời gian đo tăng khoảng 1.8–2.1 lần, gần với O(n) của hai thao tác. Sai lệch nhỏ do độ phân giải đo, tải máy, bộ nhớ đệm và dao động hệ thống. Không nên kết luận từ một lần chạy; cần đo nhiều lần, dùng trung bình hoặc trung vị, giữ điều kiện tương tự và so sánh ở nhiều kích thước dữ liệu.
