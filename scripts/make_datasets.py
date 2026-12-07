"""Sinh các file CSV mẫu trong datasets/ (dữ liệu tổng hợp, seed cố định)."""

from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "datasets"


def ba_cum() -> pd.DataFrame:
    rng = np.random.default_rng(2026)
    centers = np.array([[2.0, 2.0], [8.0, 3.0], [5.0, 8.0]])
    X = np.vstack([c + rng.normal(scale=1.0, size=(60, 2)) for c in centers])
    return pd.DataFrame({"id": np.arange(1, len(X) + 1), "x1": X[:, 0].round(3), "x2": X[:, 1].round(3)})


def khach_hang() -> pd.DataFrame:
    rng = np.random.default_rng(7)
    groups = [  # tuổi, thu nhập (triệu/tháng), điểm chi tiêu (1-100)
        ((23, 8, 80), (2.5, 1.5, 6), 50),
        ((34, 28, 75), (3, 3, 6), 45),
        ((44, 26, 20), (3.5, 3, 6), 55),
        ((60, 10, 35), (3.5, 2, 7), 50),
    ]
    parts = [rng.normal(mu, sd, size=(n, 3)) for mu, sd, n in groups]
    X = np.vstack(parts)
    df = pd.DataFrame({
        "ma_kh": [f"KH{i:03d}" for i in range(1, len(X) + 1)],
        "tuoi": X[:, 0].round().astype(int),
        "thu_nhap": X[:, 1].round(1),
        "diem_chi_tieu": X[:, 2].clip(1, 100).round().astype(int),
        "khu_vuc": rng.choice(["Hà Nội", "Hải Phòng", "Nam Định"], size=len(X)),
    })
    df.loc[[5, 61, 140], "thu_nhap"] = np.nan  # vài giá trị thiếu để thử bước loại dòng
    return df


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    ba_cum().to_csv(OUT / "ba_cum.csv", index=False)
    khach_hang().to_csv(OUT / "khach_hang.csv", index=False, encoding="utf-8")
    print("Đã ghi", sorted(p.name for p in OUT.glob("*.csv")))
