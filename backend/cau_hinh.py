from pathlib import Path
import yaml

THU_MUC_GOC = Path(__file__).resolve().parent.parent
DUONG_DAN_LAB_YAML = THU_MUC_GOC / "lab.yaml"
THU_MUC_DU_LIEU = THU_MUC_GOC / "data"
DUONG_DAN_CSDL = THU_MUC_DU_LIEU / "wifi_risk.db"
THU_MUC_NHAT_KY = THU_MUC_GOC / "logs"
DUONG_DAN_NHAT_KY_TU_CHOI = THU_MUC_NHAT_KY / "tu_choi.log"
THU_MUC_MO_HINH = THU_MUC_GOC / "models"
DUONG_DAN_MO_HINH = THU_MUC_MO_HINH / "mo_hinh_wifi.pkl"
DUONG_DAN_MA_HOA_NHAN = THU_MUC_MO_HINH / "ma_hoa_nhan.pkl"
DUONG_DAN_CHI_SO = THU_MUC_MO_HINH / "metrics.json"
THU_MUC_XUAT = THU_MUC_GOC / "exports"


def dam_bao_thu_muc() -> None:
    for d in (THU_MUC_DU_LIEU, THU_MUC_NHAT_KY, THU_MUC_MO_HINH, THU_MUC_XUAT):
        d.mkdir(parents=True, exist_ok=True)


def doc_cau_hinh_lab(duong_dan: Path = DUONG_DAN_LAB_YAML) -> dict:
    with open(duong_dan, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def lay_danh_sach_bssid_hop_le(
    ten_dai: str, duong_dan_cau_hinh: Path = DUONG_DAN_LAB_YAML
) -> tuple[set[str], set[str], dict]:
    cfg = doc_cau_hinh_lab(duong_dan_cau_hinh)
    ranges = cfg.get("ranges") or {}
    if ten_dai not in ranges:
        return set(), set(), {}
    rng = ranges[ten_dai] or {}
    hop_le = {str(b).strip().lower() for b in (rng.get("bssid") or []) if str(b).strip()}
    gia_mao = {str(b).strip().lower() for b in (rng.get("bssid_evil_twin") or []) if str(b).strip()}
    return hop_le, gia_mao, rng
