"""Xếp hạng chuyến cho mục "Được khách khen nhiều nhất" trên ứng dụng FUTA."""


def comes_first(a, b):
    """True nếu chuyến a đứng trước hoặc ngang hàng chuyến b (giữ thứ tự mở bán khi bằng nhau)."""
    return a[3] > b[3] or (a[3] == b[3] and a[2] <= b[2])


def rank_trips(trips):
    """Trả list mới: điểm đánh giá giảm dần, cùng điểm thì giá thấp trước, cùng nữa giữ thứ tự mở bán."""
    if len(trips) <= 1:
        return list(trips)
    mid = len(trips) // 2
    left = rank_trips(trips[:mid])
    right = rank_trips(trips[mid:])
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if comes_first(left[i], right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def rank_trips_v2(trips):
    """Giải pháp thứ hai dùng sorted() (Timsort) với key (-điểm, giá); ổn định và luôn trả list mới."""
    return sorted(trips, key=lambda trip: (-trip[3], trip[2]))


if __name__ == "__main__":
    trips = [("FT110", "10:00", 275, 4.6), ("FT108", "06:30", 290, 4.9), ("FT102", "07:00", 310, 4.8)]
    print([t[0] for t in rank_trips(trips)])
