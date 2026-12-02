"""Nghiệp vụ nhật ký quẹt thẻ Viettel Tower."""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Tạo n lượt quẹt giả lập theo thời gian."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Đổi số phút thành HH:MM."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi HH:MM thành phút từ 00:00."""
    text = text.strip()
    if len(text) != 5 or text[2] != ":" or any(char not in "0123456789" for char in text[:2] + text[3:]):
        raise ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")
    hour = int(text[:2])
    minute = int(text[3:])
    if hour > 23 or minute > 59:
        raise ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")
    return hour * 60 + minute


def latest(logs, k):
    """Trả về k lượt gần nhất, mới nhất trước."""
    if k <= 0:
        return []
    return [log[:] for log in logs[-k:][::-1]]


def add_swipe(logs, card, time_text):
    """Kiểm tra toàn bộ dữ liệu trước khi thêm lượt."""
    card = card.strip().upper()
    if len(card) != 6 or not card.startswith("VT") or any(char not in "0123456789" for char in card[2:]):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    minute = parse_time(time_text)
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    swipe = [card, minute]
    logs.append(swipe)
    return swipe


def count_card(logs, card):
    """Đếm số lượt theo mã thẻ, không phân biệt hoa thường."""
    card = card.strip().upper()
    count = 0
    for log in logs:
        if log[0].upper() == card:
            count += 1
    return count


def busiest_hour(logs):
    """Tìm giờ đông nhất bằng 24 bộ đếm cố định."""
    counts = [0] * 24
    for log in logs:
        counts[log[1] // 60] += 1
    if not logs:
        return None, 0
    best_hour = 0
    for hour in range(1, 24):
        if counts[hour] > counts[best_hour]:
            best_hour = hour
    return best_hour, counts[best_hour]


def benchmark(sizes, number=10):
    """Đo mili giây trung bình cho một lần gọi mỗi thao tác."""
    rows = []
    for n in sizes:
        logs = make_big_logs(n)
        count_ms = timeit.timeit(lambda: count_card(logs, "VT1000"), number=number) * 1000 / number
        hour_ms = timeit.timeit(lambda: busiest_hour(logs), number=number) * 1000 / number
        rows.append((n, count_ms, hour_ms))
    return rows
