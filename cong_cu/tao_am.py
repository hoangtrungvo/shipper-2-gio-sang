# -*- coding: utf-8 -*-
"""Tổng hợp toàn bộ âm thanh của game vào am/*.wav (22050 Hz, mono, 16 bit).
Chạy:  python cong_cu/tao_am.py          (sinh và tự kiểm)
Tiếng lặp được dựng "vòng tròn" (nhiễu lọc bằng FFT, sự kiện quấn đuôi về đầu,
tần số là bội của 1/độ dài) nên điểm nối không giật."""
import os, sys, wave
import numpy as np

HZ = 22050
RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "am")
rng = np.random.default_rng(7)
DS = {}                                  # tên -> (mảng, có lặp)


def n_(s):
    return int(round(s * HZ))


def tg(n):
    return np.arange(n) / HZ


def loc(x, thap=0.0, cao=11000.0, doc=2.0):
    """Lọc dải vòng tròn (miền tần số): không làm hỏng điểm nối."""
    f = np.fft.rfftfreq(len(x), 1 / HZ)
    g = 1.0 / np.sqrt(1.0 + (f / cao) ** (2 * doc))
    if thap > 0:
        g *= 1.0 / np.sqrt(1.0 + (thap / np.maximum(f, 1e-3)) ** (2 * doc))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def cong_huong(x, ds):
    """Cộng hưởng (formant): ds = [(tần, rộng, mạnh), ...]"""
    f = np.fft.rfftfreq(len(x), 1 / HZ)
    g = np.zeros_like(f)
    for tan, rong, manh in ds:
        g += manh / np.sqrt(1.0 + ((f - tan) / rong) ** 2)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def chuan(x, dinh):
    x = x - np.mean(x)
    return x * (dinh / max(np.max(np.abs(x)), 1e-9))


def on_(n, thap=0.0, cao=11000.0, doc=2.0):
    return chuan(loc(rng.standard_normal(n), thap, cao, doc), 1.0)


def dat(x, y, luc, to=1.0, quan=True):
    """Cộng y vào x từ giây `luc`; quan=True thì đuôi thừa quấn về đầu."""
    i = n_(luc)
    if quan:
        np.add.at(x, (np.arange(len(y)) + i) % len(x), y * to)
    else:
        m = min(len(y), len(x) - i)
        if m > 0:
            x[i:i + m] += y[:m] * to


def bao(n, vao=0.005, ra=0.02):
    e = np.ones(n)
    a, b = min(n_(vao), n), min(n_(ra), n)
    if a:
        e[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b:
        e[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return e


def sin_(f, n, pha=0.0):
    """sóng sin, f là số hoặc mảng tần số"""
    if np.isscalar(f):
        return np.sin(2 * np.pi * f * tg(n) + pha)
    return np.sin(2 * np.pi * np.cumsum(f) / HZ + pha)


def khop(f, dai):
    """làm tròn tần số cho tròn chu kỳ trong đoạn lặp"""
    return max(1, round(f * dai)) / dai


def cham(n, moi, lo=0.0, hi=1.0):
    """đường biến thiên chậm, lặp được: `moi` lần mỗi đoạn"""
    t = np.arange(n) / n
    y = np.zeros(n)
    for k in range(1, moi + 1):
        y += np.sin(2 * np.pi * k * t + rng.uniform(0, 6.28)) / k
    y = (y - y.min()) / (np.ptp(y) + 1e-9)
    return lo + (hi - lo) * y


def vong(x, ds):
    """tiếng vọng: ds = [(trễ giây, mạnh)] (vòng tròn)"""
    y = x.copy()
    for tre, manh in ds:
        y += np.roll(x, n_(tre)) * manh
    return y


def go_(tan, dai, tat, on=0.0, loc_on=3000.0):
    """một cú gõ: vài mốt cộng hưởng tắt dần + tiếng tách"""
    n = n_(dai)
    t = tg(n)
    y = np.zeros(n)
    for f, m, k in tan:
        y += m * np.sin(2 * np.pi * f * t) * np.exp(-t * tat * k)
    if on:
        y += on * on_(n, 150, loc_on) * np.exp(-t * tat * 5)
    return y * bao(n, 0.0012, min(0.02, dai / 4))


def luu(ten, x, dinh, lap=False):
    x = chuan(x, dinh)
    if not lap:                          # đầu đuôi về 0 để không "bụp"
        x *= bao(len(x), 0.002, 0.012)
    DS[ten] = (x, lap)


# ------------------------------------------------------------------ xe máy
def may(no_giay, dai, sang):
    """máy xe số một xi-lanh: chuỗi tiếng nổ qua ống pô"""
    n = n_(dai)
    x = np.zeros(n)
    so = max(1, round(no_giay * dai))
    for k in range(so):
        m = n_(0.06)
        t = tg(m)
        p = (np.sin(2 * np.pi * 92 * t) * np.exp(-t * 70) + 0.65 * np.sin(2 * np.pi * 190 * t + 1) * np.exp(-t * 110)
             + sang * 0.45 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 180)
             + (0.28 + sang * 0.3) * on_(m, 200, 1800 + 1800 * sang) * np.exp(-t * 140))
        p *= bao(m, 0.0015, 0.01)
        lech = rng.uniform(-0.035, 0.035) / no_giay
        dat(x, p, k / no_giay + lech, (1.0 if k % 2 == 0 else 0.82) * rng.uniform(0.88, 1.08))
    x += 0.05 * on_(n, 90, 900) + 0.06 * sin_(khop(no_giay * 2, dai), n) + 0.05 * sin_(khop(no_giay * 4, dai), n)
    x = np.tanh(chuan(x, 1.0) * 1.7)
    return loc(x, 45, 2600 + 1500 * sang)


def xe_co():
    # xe người khác chạy ngang (nghe từ ngoài, tròn hơn xe mình)
    luu("xe_ngang", loc(may(41.0, 2.0, 0.3), 70, 1500), 0.45, True)
    luu("may_cham", may(22.0, 2.0, 0.0), 0.5, True)
    luu("may_nhanh", may(64.0, 2.0, 1.0), 0.45, True)
    n = n_(4.0)
    luu("gio_xe", on_(n, 120, 900) * cham(n, 5, 0.7, 1.0), 0.4, True)
    # còi: hai nốt chênh nhau, hơi vuông
    n = n_(0.48)
    y = sum(np.tanh(2.6 * sin_(f, n)) * m for f, m in [(415, 1.0), (522, 0.8)])
    luu("coi", loc(y, 250, 4200) * bao(n, 0.012, 0.05), 0.6)
    # va quẹt: cú đập, nhựa vỡ, sắt rê
    n = n_(0.9)
    t = tg(n)
    x = sin_(95 * np.exp(-t * 4) + 40, n) * np.exp(-t * 11) * 1.3
    x += on_(n, 300, 5000) * np.exp(-t * 20)
    x += on_(n, 1800, 6000) * np.exp(-t * 4.5) * (0.5 + 0.5 * np.sign(sin_(37 + 20 * t, n))) * 0.35
    for f in [610, 987, 1530, 2210]:
        x += 0.16 * sin_(f, n) * np.exp(-t * 7)
    for _ in range(9):
        dat(x, go_([(rng.uniform(1500, 4000), 1, 1)], 0.06, 70, 0.6, 6000), rng.uniform(0.05, 0.45), 0.35, False)
    luu("va", np.tanh(x * 1.2), 0.85)
    # thắng rít
    n = n_(0.6)
    t = tg(n)
    f = 2350 - 500 * t + 25 * sin_(31, n)
    x = (sin_(f, n) + 0.4 * sin_(f * 1.51, n)) * (0.6 + 0.4 * sin_(47, n)) + on_(n, 2000, 5000) * 0.5
    luu("thang_rit", x * bao(n, 0.08, 0.25), 0.22)


# ------------------------------------------------------------------ đêm
def de(dai):
    n = n_(dai)
    x = np.zeros(n)
    for f, moi, to in [(4300, 0.62, 1.0), (4750, 0.91, 0.45), (3900, 1.37, 0.3)]:
        so = round(dai / moi)
        for k in range(so):
            luc = k * dai / so + rng.uniform(-0.05, 0.05)
            for j in range(4):
                m = n_(0.022)
                dat(x, sin_(f, m) * np.sin(np.linspace(0, np.pi, m)) ** 2, luc + j * 0.034, to * rng.uniform(0.7, 1.0))
    return x


def ech_mot(f, dai=0.16):
    n = n_(dai)
    t = tg(n)
    xung = (sin_(f * (1 - 0.25 * t / dai), n) > 0.55).astype(float) * (0.5 + 0.5 * sin_(38, n))
    return cong_huong(xung, [(f * 4.5, 140, 1.0), (f * 9, 300, 0.4)]) * bao(n, 0.012, 0.06)


def cho_sua():
    n = n_(1.9)
    x = np.zeros(n)
    for luc, cao in [(0.05, 1.0), (0.34, 0.92), (0.95, 1.05)]:
        m = n_(0.17)
        t = tg(m)
        f = (330 + 260 * np.sin(np.pi * np.minimum(t / 0.17, 1))) * cao
        goc = sum(sin_(f * k, m) / k for k in range(1, 14)) + 0.9 * on_(m, 300, 3000)
        dat(x, cong_huong(goc, [(700, 120, 1), (1250, 180, 0.7), (2400, 400, 0.15)]) * bao(m, 0.012, 0.07), luc, 1.0, False)
    x = loc(x, 200, 1900)
    return vong(x, [(0.13, 0.28), (0.27, 0.14), (0.41, 0.07)])


def cho_gan():
    """chó rượt sát chân: hai tiếng gâu gắt, khô"""
    n = n_(0.55)
    x = np.zeros(n)
    for luc, cao in [(0.0, 1.0), (0.24, 0.9)]:
        m = n_(0.19)
        t = tg(m)
        f = (270 + 230 * np.sin(np.pi * np.minimum(t / 0.16, 1))) * cao
        goc = sum(sin_(f * k, m) / k ** 0.8 for k in range(1, 18)) + 2.2 * on_(m, 300, 4000)
        goc *= 0.75 + 0.25 * sin_(55, m)
        dat(x, np.tanh(chuan(cong_huong(goc, [(760, 140, 1), (1350, 200, 0.9), (2700, 450, 0.3)]), 1.6)) * bao(m, 0.008, 0.08), luc, 1.0, False)
    return loc(x, 180, 5000)


def cu_keu():
    n = n_(1.6)
    x = np.zeros(n)
    for luc, dai in [(0.05, 0.28), (0.55, 0.6)]:
        m = n_(dai)
        f = 390 - 60 * tg(m) / dai + 5 * sin_(6, m)
        dat(x, (sin_(f, m) + 0.15 * sin_(f * 2, m)) * bao(m, 0.07, 0.15), luc, 1.0, False)
    return vong(x, [(0.17, 0.25), (0.35, 0.1)])


def dem():
    d = 12.0
    n = n_(d)
    gio = on_(n, 60, 500) * cham(n, 4, 0.25, 1.0)
    luu("dem", chuan(de(d), 0.5) + gio * 0.5, 0.26, True)
    x = np.zeros(n)
    for f, so, to in [(150, 11, 1.0), (205, 8, 0.55), (118, 5, 0.8), (260, 7, 0.3)]:
        goc = rng.uniform(0, d)
        for k in range(so):
            luc = goc + k * d / so + rng.uniform(-0.15, 0.15)
            y = ech_mot(f)
            dat(x, y, luc % d, to)
            if rng.random() < 0.6:
                dat(x, y, (luc + 0.23) % d, to * 0.75)
    luu("ech", vong(loc(x, 150, 2800), [(0.11, 0.2)]), 0.3, True)
    luu("cho_sua", cho_sua(), 0.32)
    luu("cu", cu_keu(), 0.2)
    luu("cho_gan", cho_gan(), 0.7)
    # "cốc" của xe hủ tiếu gõ: thanh tre
    luu("coc", go_([(1180, 1, 1), (2390, 0.35, 1.6), (590, 0.3, 1.2)], 0.16, 45, 0.25, 5000), 0.6)
    # mưa: lớp rào rào + giọt lộp độp trên mái tôn
    d = 6.0
    n = n_(d)
    x = on_(n, 700, 6000, 1.5) * cham(n, 7, 0.8, 1.0) * 0.5 + on_(n, 100, 700) * 0.3
    for _ in range(int(d * 140)):
        g = go_([(rng.uniform(900, 3800), 1, 1)], 0.018, 260, 0.7, 5000)
        dat(x, g, rng.uniform(0, d), rng.uniform(0.05, 0.22))
    luu("mua", loc(x, 100, 6500), 0.42, True)


# ------------------------------------------------------------------ nền theo khu
def dan(f, dai, uon=0.0, rung=5.5, tat=2.2):
    """dây gảy kiểu đàn bầu: có uốn cao độ và rung"""
    n = n_(dai)
    t = tg(n)
    ff = f * (2 ** (uon * np.clip((t - 0.25) / 0.6, 0, 1) / 12)) * (1 + 0.012 * sin_(rung, n) * np.clip(t * 1.5, 0, 1))
    y = sin_(ff, n) + 0.4 * sin_(ff * 2, n) * np.exp(-t * 3) + 0.2 * sin_(ff * 3, n) * np.exp(-t * 6)
    return y * np.exp(-t * tat) * bao(n, 0.004, 0.08)


def nen(dai, ds, moi=3, rung=0.0):
    """thảm nốt ngân: ds = [(tần, mạnh)], mỗi nốt phồng xẹp riêng"""
    n = n_(dai)
    x = np.zeros(n)
    for f, m in ds:
        for lech in (-1, 0, 1):                  # ba giọng lệch nhau chút
            ff = khop(f, dai) + lech / dai
            y = sin_(ff, n, rng.uniform(0, 6.28)) + 0.22 * sin_(ff * 2, n, rng.uniform(0, 6.28)) + 0.08 * sin_(ff * 3, n)
            x += y * m * cham(n, moi, 0.25, 1.0) / 3
    return x


def khu():
    d = 16.0
    n = n_(d)
    # hẻm cũ: trầm đục, nước nhỏ giọt
    x = nen(d, [(73.4, 1.0), (110, 0.45), (155.6, 0.22), (220, 0.06)])
    for luc in [1.3, 4.9, 6.1, 10.4, 13.8]:
        m = n_(0.09)
        g = sin_(900 + 900 * tg(m) / 0.09, m) * np.exp(-tg(m) * 45) * bao(m, 0.002, 0.02)
        dat(x, vong(np.pad(g, (0, n_(0.5))), [(0.17, 0.4), (0.33, 0.18)]), luc, 0.5)
    luu("khu_hem", loc(x + on_(n, 40, 260) * 0.15, 35, 5000), 0.3, True)
    # đại lộ neon: điện rè rè + hợp âm thứ lạnh
    u = sum(sin_(khop(100 * k, d), n) / k ** 1.3 for k in range(1, 14))
    chop = cham(n, 9, 0.0, 1.0) ** 3
    x = nen(d, [(110, 0.9), (130.8, 0.6), (164.8, 0.5), (246.9, 0.18)], 4) * 0.8
    x += u * (0.06 + 0.22 * chop) + on_(n, 3000, 7000) * chop * 0.1
    luu("khu_neon", loc(x, 40, 5000), 0.28, True)
    # chợ đêm: người xì xào xa, đàn bầu lẻ loi
    x = np.zeros(n)
    for f in [320, 520, 760]:
        x += chuan(loc(rng.standard_normal(n), f * 0.8, f * 1.2, 4), 0.16) * cham(n, 40, 0.0, 1.0) ** 2
    for luc, f, uon in [(0.5, 293.7, 0), (2.6, 349.2, 2), (5.2, 261.6, 0), (8.0, 440, -2), (10.1, 392, 0), (12.4, 293.7, -1)]:
        dat(x, dan(f, 3.0, uon), luc, 0.3)
    for luc in [1.9, 7.1, 11.3, 14.6]:       # chén muỗng
        dat(x, go_([(2600, 1, 1), (3950, 0.6, 1.3)], 0.25, 22), luc, 0.07)
    x += nen(d, [(73.4, 0.18), (146.8, 0.08)])
    luu("khu_cho", vong(loc(x, 60, 5000), [(0.21, 0.2), (0.43, 0.1)]), 0.34, True)
    # cầu sắt: gió rít, sắt rên
    gio = on_(n, 80, 450) * cham(n, 5, 0.3, 1.0) * 0.8
    rit = np.zeros(n)
    for f in [560, 830]:
        rit += chuan(cong_huong(rng.standard_normal(n), [(f, 9, 1.0)]), 0.3) * cham(n, 6, 0.0, 1.0) ** 2
    x = gio + rit + nen(d, [(55, 0.5), (77.8, 0.3)])
    for luc, f in [(3.2, 180), (9.7, 143), (13.1, 215)]:
        m = n_(1.4)
        ff = f + 18 * sin_(0.9, m) + 3 * sin_(23, m)
        ren = sum(sin_(ff * k, m) / k for k in (1, 2.76, 5.4)) * (0.6 + 0.4 * sin_(17, m)) * bao(m, 0.4, 0.6)
        dat(x, ren, luc, 0.16)
    luu("khu_cau", loc(x, 35, 4500), 0.36, True)
    # nghĩa địa: giọng ngân lệch, chuông gió xa
    x = nen(d, [(87.3, 0.8), (92.5, 0.5), (174.6, 0.35), (261.6, 0.14), (370, 0.1)], 4)
    for luc, f in [(1.0, 1174), (1.4, 1397), (6.8, 988), (11.5, 1245), (11.9, 932)]:
        dat(x, go_([(f, 1, 1), (f * 2.76, 0.35, 2), (f * 5.4, 0.1, 4)], 3.0, 1.7), luc, 0.08)
    x += on_(n, 300, 900) * cham(n, 5, 0.0, 0.2) ** 2
    luu("khu_mo", vong(loc(x, 40, 6000), [(0.37, 0.25), (0.71, 0.14)]), 0.3, True)


# ------------------------------------------------------------------ ma
def giong(dai, f0, formant, tho=0.5, rung=7.0):
    n = n_(dai)
    f = f0 * (1 + 0.03 * sin_(rung, n) + 0.02 * chuan(loc(rng.standard_normal(n), 0, 8), 1.0))
    goc = sum(sin_(f * k, n) / k for k in range(1, 22)) + tho * on_(n, 300, 5000)
    return chuan(cong_huong(goc, formant), 1.0)


def ma_():
    # "rú": rên trầm kéo dài + gió lạnh
    n = n_(1.8)
    t = tg(n)
    f0 = 118 - 30 * t / 1.8 + 22 * np.sin(np.pi * t / 1.8)
    x = giong(1.8, f0, [(520, 70, 1), (950, 110, 0.6), (2500, 250, 0.15)], 0.6, 5.5)
    x += 0.7 * giong(1.8, f0 * 1.06, [(420, 80, 1), (800, 120, 0.5)], 0.2, 8.0)
    x += 0.5 * sin_(47, n) + 0.3 * on_(n, 1500, 5000) * (t / 1.8) ** 2
    luu("ru", x * bao(n, 0.25, 0.5), 0.72)
    # hét vồ mặt
    n = n_(1.5)
    t = tg(n)
    f0 = 620 + 380 * np.clip(t * 6, 0, 1) - 260 * t + 60 * sin_(27, n)
    x = giong(1.5, f0, [(900, 200, 0.7), (1700, 300, 1), (3100, 500, 0.6)], 1.2, 13)
    x += 0.7 * giong(1.5, f0 * 1.414, [(1200, 300, 1), (2800, 500, 0.7)], 0.5, 19)
    x += on_(n, 800, 7000) * np.exp(-t * 5) * 1.4 + sin_(52 * np.exp(-t) + 20, n) * np.exp(-t * 3) * 1.2
    luu("het", np.tanh(x * 1.1) * bao(n, 0.006, 0.45), 0.9)
    # thì thầm / thở sát tai (lặp)
    d = 6.0
    n = n_(d)
    x = np.zeros(n)
    luc = 0.1
    nguyen = [[(700, 1200), 0], [(400, 2000), 1], [(500, 900), 2], [(300, 2300), 3]]
    while luc < d - 0.2:
        a, b = nguyen[rng.integers(4)][0]
        dai = rng.uniform(0.09, 0.28)
        m = n_(dai)
        y = chuan(cong_huong(rng.standard_normal(m), [(a, 90, 1), (b, 160, 0.7), (5200, 900, 0.25)]), 1.0)
        dat(x, y * bao(m, 0.03, 0.07), luc, rng.uniform(0.3, 1.0))
        luc += dai + rng.choice([0.03, 0.06, 0.45], p=[0.5, 0.3, 0.2])
    tho = on_(n, 250, 1400) * np.maximum(0, np.sin(2 * np.pi * 2 * tg(n) / d)) ** 2
    luu("thi_tham", loc(x + tho * 0.35, 220, 7000), 0.4, True)
    # tim đập: một nhịp đôi, lặp
    n = n_(0.9)
    x = np.zeros(n)
    for lucx, to in [(0.04, 1.0), (0.27, 0.65)]:
        m = n_(0.16)
        tt = tg(m)
        dat(x, (sin_(66 * np.exp(-tt * 5) + 36, m) + 0.35 * sin_(132, m) * np.exp(-tt * 30)) * np.exp(-tt * 24) * bao(m, 0.006, 0.03), lucx, to, False)
    luu("tim", x, 0.65, True)
    # căng thẳng khi bị đuổi: dây rít nửa cung + nhịp trầm
    d = 4.0
    n = n_(d)
    x = np.zeros(n)
    for f, m in [(440, 1), (466.2, 0.9), (622.3, 0.5)]:
        x += m * sum(sin_(khop(f * k, d), n, rng.uniform(0, 6)) / k ** 1.5 for k in range(1, 7))
    x *= (0.55 + 0.45 * sin_(11.0, n)) * 0.12
    for k in range(8):
        dat(x, go_([(58, 1, 1), (87, 0.5, 1.5)], 0.4, 11), k * 0.5, 0.8 if k % 2 == 0 else 0.45)
    luu("duoi", loc(x, 35, 3800), 0.42, True)
    # móng cào: 4 biến thể, sắt/nền xi măng
    for i in range(4):
        dai = rng.uniform(0.12, 0.17)
        n = n_(dai)
        t = tg(n)
        rang = np.maximum(0, sin_(rng.uniform(90, 160) + 500 * t, n)) ** 3
        x = on_(n, 1200, 7000) * rang
        for f in rng.uniform(1900, 4600, 3):
            x += 0.22 * sin_(f + 900 * t, n) * (0.3 + rang)
        x += go_([(210, 1, 1), (480, 0.6, 1.4)], dai, 45) * 0.9
        luu("cao_%d" % i, x * bao(n, 0.003, 0.035), 0.42)


# ------------------------------------------------------------------ đồ vật, nhà
def do_vat():
    # app báo đơn: hai nốt
    n = n_(0.75)
    x = np.zeros(n)
    for luc, f in [(0.0, 1046.5), (0.12, 1568.0)]:
        dat(x, go_([(f, 1, 1), (f * 2, 0.25, 2), (f * 3.01, 0.08, 3)], 0.6, 7), luc, 1.0, False)
    luu("ting", x, 0.42)
    n = n_(0.9)
    x = np.zeros(n)
    for k, f in enumerate([784, 987.8, 1174.7, 1568]):
        dat(x, go_([(f, 1, 1), (f * 2, 0.2, 2)], 0.5, 8), k * 0.085, 1.0, False)
    for k in range(5):
        dat(x, go_([(rng.uniform(3000, 5200), 1, 1)], 0.08, 55, 0.3, 8000), 0.34 + k * 0.035, 0.35, False)
    luu("xong", x, 0.4)
    # thua: ba nốt tụt xuống
    n = n_(2.4)
    x = np.zeros(n)
    for luc, f in [(0.0, 196), (0.45, 185), (0.9, 138.6)]:
        m = n_(1.4)
        y = sum(sin_(f * k * (1 - 0.01 * tg(m)), m) / k for k in range(1, 8)) * np.exp(-tg(m) * 2.2) * bao(m, 0.03, 0.3)
        dat(x, y, luc, 1.0, False)
    luu("thua", loc(x, 40, 1800), 0.55)
    # gõ cửa gỗ
    for i in range(2):
        k = 1 + 0.06 * i
        luu("go_%d" % i, vong(go_([(132 * k, 1, 1), (247 * k, 0.7, 1.4), (430 * k, 0.4, 2), (890, 0.15, 3)], 0.35, 22, 0.55, 2500),
                               [(0.031, 0.2), (0.067, 0.09)]) , 0.85)
    # bước chân dép trên gạch
    for i in range(4):
        n = n_(0.16)
        t = tg(n)
        x = go_([(rng.uniform(85, 120), 1, 1), (rng.uniform(200, 280), 0.4, 1.5)], 0.16, 40, 0.7, 2200)
        x += on_(n, 900, 4500) * np.exp(-((t - 0.055) / 0.018) ** 2) * 0.22
        luu("buoc_%d" % i, vong(x, [(0.043, 0.15)]), 0.22)
    # nút bấm
    x = np.zeros(n_(0.14))
    dat(x, go_([(1850, 1, 1), (3100, 0.5, 1.3), (330, 0.7, 0.8)], 0.07, 85, 0.6, 6000), 0.0, 1.0, False)
    dat(x, go_([(1400, 1, 1), (260, 0.6, 1)], 0.06, 100, 0.4, 5000), 0.055, 0.5, False)
    luu("tach", x, 0.5)
    # chuông thang
    luu("ting_thang", vong(go_([(830, 1, 1), (1661, 0.3, 1.8), (2290, 0.15, 2.5), (833, 0.6, 1)], 1.5, 3.2), [(0.09, 0.18)]), 0.45)
    # chuông rè khi cửa bật ra
    n = n_(0.4)
    y = np.tanh(3 * sin_(118, n)) + 0.6 * np.tanh(3 * sin_(157, n))
    luu("re", loc(y, 60, 2500) * bao(n, 0.01, 0.05), 0.35)
    # cửa thang trượt
    n = n_(1.15)
    t = tg(n)
    x = on_(n, 150, 1400) * (0.6 + 0.4 * sin_(26, n)) * bao(n, 0.15, 0.25)
    x += 0.35 * sin_(170 + 60 * np.sin(np.pi * t / 1.15), n) * bao(n, 0.2, 0.2)
    dat(x, go_([(95, 1, 1), (260, 0.5, 1.5), (720, 0.2, 2)], 0.22, 24, 0.4), 0.9, 2.2, False)
    luu("cua_thang", x, 0.45)
    # mô-tơ thang + cáp (lặp)
    d = 4.0
    n = n_(d)
    x = sin_(50, n) + 0.6 * sin_(100, n) + 0.3 * sin_(150, n) + 0.12 * sin_(khop(617, d), n) * cham(n, 5, 0.2, 1)
    x += on_(n, 40, 420) * cham(n, 9, 0.6, 1.0) * 1.6
    for k in range(6):
        dat(x, go_([(140, 1, 1), (390, 0.4, 2)], 0.15, 35, 0.5), k * d / 6 + 0.1, 0.9)
    luu("may_thang", loc(x, 30, 2000), 0.33, True)
    # nền hành lang: đèn tuýp rè, mưa dột, ống nước
    d = 12.0
    n = n_(d)
    u = sum(sin_(100 * k, n) / k ** 1.6 for k in range(1, 20))
    x = u * cham(n, 11, 0.04, 0.09) + on_(n, 40, 300) * 0.35 + nen(d, [(65.4, 0.25), (98, 0.1)])
    for luc in [0.7, 3.9, 4.5, 8.8]:
        m = n_(0.07)
        dat(x, sin_(1100 + 700 * tg(m) / 0.07, m) * np.exp(-tg(m) * 60) * bao(m, 0.002, 0.015), luc, 0.18)
    for luc in [2.2, 9.6]:
        dat(x, go_([(188, 1, 1), (517, 0.5, 1.2)], 1.1, 5), luc, 0.18)
    luu("hanh_lang", vong(loc(x, 35, 5000), [(0.23, 0.18)]), 0.22, True)
    # tầng 13: nền rợn
    d = 12.0
    x = nen(d, [(49, 1.0), (51.9, 0.8), (103.8, 0.4), (293.7, 0.08), (311.1, 0.08)], 3)
    n = n_(d)
    x += on_(n, 30, 200) * cham(n, 5, 0.2, 1.0) * 0.4
    for k in range(6):
        dat(x, go_([(44, 1, 1)], 0.6, 7), k * 2.0, 0.7)
    luu("tang_13", x, 0.45, True)


# ------------------------------------------------------------------ giao diện, menu
def giao_dien_am():
    # rê chuột qua nút: một tiếng "tích" tròn
    luu("ui_chon", go_([(1320, 1, 1), (1980, 0.35, 1.6)], 0.07, 70, 0.15, 5000), 0.22)
    # bấm nhận: hai nốt đi lên
    x = np.zeros(n_(0.34))
    dat(x, go_([(660, 1, 1), (1320, 0.25, 2)], 0.2, 18), 0.0, 1.0, False)
    dat(x, go_([(990, 1, 1), (1980, 0.25, 2)], 0.25, 15), 0.075, 1.0, False)
    luu("ui_nhan", x, 0.34)
    # tin nhắn tới: tiếng giấy in + chuông nhỏ
    x = np.zeros(n_(0.9))
    for k in range(9):
        dat(x, go_([(rng.uniform(2400, 3400), 0.2, 1)], 0.03, 150, 1.0, 7000), k * 0.026, 0.28, False)
    for luc, f in [(0.27, 1174.7), (0.39, 880.0)]:
        dat(x, go_([(f, 1, 1), (f * 2.01, 0.2, 2)], 0.45, 9), luc, 1.0, False)
    luu("tin_nhan", x, 0.38)
    # tiền vào: đồng xu leng keng
    x = np.zeros(n_(0.8))
    for luc, f in [(0.0, 2093), (0.07, 2637), (0.15, 3136)]:
        dat(x, go_([(f, 1, 1), (f * 1.48, 0.5, 1.4), (f * 2.32, 0.2, 2)], 0.5, 10, 0.25, 8000), luc, 1.0, False)
    luu("tien", x, 0.34)
    # bị trừ tiền: hai nốt trầm tụt
    x = np.zeros(n_(0.55))
    for luc, f in [(0.0, 233.1), (0.14, 174.6)]:
        dat(x, go_([(f, 1, 1), (f * 2, 0.5, 1.5), (f * 3, 0.25, 2)], 0.35, 11), luc, 1.0, False)
    luu("phat", loc(x, 60, 2200), 0.4)
    # sấm xa: tiếng nổ trầm rền dần tắt
    n = n_(3.6)
    t = tg(n)
    rum = on_(n, 25, 160) * (0.55 + 0.45 * cham(n, 14, 0.0, 1.0))
    x = rum * np.minimum(t / 0.25, 1) * np.exp(-t * 1.05) + on_(n, 180, 900) * np.exp(-t * 6) * 0.35
    luu("sam", loc(x, 25, 900) * bao(n, 0.05, 0.6), 0.6)
    # nhạc nền menu: đàn bầu ngũ cung trên thảm nốt trầm, đồng hồ tích tắc xa
    d = 24.0
    n = n_(d)
    x = nen(d, [(73.4, 0.55), (110.0, 0.32), (146.8, 0.16), (174.6, 0.1)], 3)
    for luc, f, uon, to in [(0.6, 293.7, 0, 1.0), (2.4, 349.2, 2, 0.8), (4.2, 440.0, 0, 0.9), (6.6, 392.0, -2, 0.75),
                            (9.0, 349.2, 0, 0.8), (10.2, 293.7, 0, 0.7), (12.6, 261.6, 2, 0.95), (14.4, 293.7, 0, 0.7),
                            (16.8, 523.3, -3, 0.85), (18.6, 440.0, 0, 0.7), (20.4, 392.0, -2, 0.6), (22.2, 293.7, 0, 0.9)]:
        y = dan(f, 3.4, uon, 5.0, 1.5)
        dat(x, y, luc, 0.34 * to)
        dat(x, y, (luc + 0.45) % d, 0.09 * to)                 # vọng hẻm
    for luc, f in [(0.0, 73.4), (6.0, 87.3), (12.0, 65.4), (18.0, 73.4)]:
        dat(x, dan(f, 4.0, 0, 3.0, 0.8), luc, 0.3)
    for k in range(24):
        dat(x, go_([(2100 if k % 2 == 0 else 1700, 1, 1)], 0.03, 190, 0.4, 5000), k * 1.0 + 0.3, 0.035)
    luu("nhac_menu", loc(x, 45, 4500), 0.4, True)


# ------------------------------------------------------------------ ghi + kiểm
def ghi_kiem():
    os.makedirs(RA, exist_ok=True)
    loi = 0
    print("%-12s %6s %6s %6s %5s %8s %8s" % ("tên", "giây", "đỉnh", "rms", "lặp", "nối", "bước99.9"))
    for ten, (x, lap) in sorted(DS.items()):
        i16 = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
        duong = os.path.join(RA, ten + ".wav")
        with wave.open(duong, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(HZ)
            w.writeframes(i16.tobytes())
        with wave.open(duong, "rb") as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32767.0
        dinh = np.max(np.abs(y))
        rms = np.sqrt(np.mean(y * y))
        buoc = np.abs(np.diff(y))
        p = np.percentile(buoc, 99.9)
        noi = abs(y[0] - y[-1])
        sai = []
        if dinh > 0.95 or np.sum(np.abs(y) > 0.99) > 0:
            sai.append("vỡ")
        if rms < 0.01:
            sai.append("quá nhỏ")
        if abs(np.mean(y)) > 0.01:
            sai.append("lệch DC")
        if lap and noi > max(p, 0.02):
            sai.append("nối giật")
        if not lap and (abs(y[0]) > 0.005 or abs(y[-1]) > 0.005):
            sai.append("đầu/đuôi bụp")
        loi += len(sai)
        print("%-12s %6.2f %6.2f %6.3f %5s %8.4f %8.4f %s" % (ten, len(y) / HZ, dinh, rms, "có" if lap else "", noi, p, ", ".join(sai)))
    print("%d tệp, %d lỗi" % (len(DS), loi))
    return loi


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    xe_co()
    dem()
    khu()
    ma_()
    do_vat()
    giao_dien_am()
    sys.exit(1 if ghi_kiem() else 0)
