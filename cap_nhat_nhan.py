
import database

nhan = {
    1: ("thap", "WPA2 WPA3, su dung CCMP"),
    2: ("trung_binh", "Su dung WPA2 va CCMP"),
    3: ("cao", "Co WPA1 va TKIP, ma hoa cu"),
    4: ("cao", "Mang mo, khong co ma hoa"),
    6: ("thap", "Su dung WPA3 va CCMP"),
    7: ("trung_binh", "Su dung WPA2 va CCMP, du lieu beacon it")
}

with database.get_connection() as conn:
    for ma, (label, ly_do) in nhan.items():
        conn.execute(
            """UPDATE ap_observations
               SET nhan_rui_ro = ?,
                   nguon_nhan = 'human',
                   ly_do_nhan = ?
               WHERE id = ?""",
            (label, ly_do, ma)
        )

    conn.execute(
        """UPDATE ap_observations
           SET nhan_rui_ro = NULL,
               nguon_nhan = NULL,
               ly_do_nhan = NULL
           WHERE id = 5"""
    )

print("Da cap nhat nhan thanh cong!")
