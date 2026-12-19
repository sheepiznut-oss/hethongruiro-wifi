import javax.swing.*;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.io.File;
import java.util.*;
import java.util.List;

/**
 * Hệ thống Dự đoán Rủi ro Wi-Fi
 * Giao diện Desktop Java Swing: Quét Wi-Fi, Gán nhãn, Dự đoán & Giải thích AI, Báo cáo & Huấn luyện.
 * Nhóm 1: Nguyễn Thị Mộng Kiều (DH52300975) & Trần Hải Yến (DH52302382).
 */
public class GiaoDienChinh extends JFrame {
    private final CauNoiPython cauNoi;
    private JTabbedPane cacTheChucNang;

    // Tab 1: Quét Wi-Fi
    private JComboBox<String> hopChonDaiMang;
    private JTextField oNguoiThucHien;
    private JLabel nhanTrangThaiQuet;
    private DefaultTableModel duLieuBangQuet;
    private JTable bangQuet;
    private JLabel nhanApDangChon;
    private JButton nutChuyenSangDuDoan;
    private final List<Map<String, Object>> danhSachApVuaQuet = new ArrayList<>();

    // Tab 2: Gán nhãn
    private JComboBox<String> hopChonPhienGanNhan;
    private DefaultTableModel duLieuBangGanNhan;
    private JTable bangGanNhan;
    private JTextField oBssidDangChon;
    private JComboBox<String> hopChonMucRuiRo;
    private JTextField oLyDo;
    private JTextField oNguoiGanNhan;

    // Tab 3: Dự đoán & Giải thích
    private final Map<String, JTextField> cacOThongSo = new LinkedHashMap<>();
    private JTextField oSsidDuDoan;
    private JTextField oBssidDuDoan;
    private JLabel nhanKetQuaRuiRo;
    private JTextArea vungGiaiThich;
    private Map<String, Object> ketQuaDuDoanGanNhat;

    // Tab 4: Báo cáo & Huấn luyện
    private JComboBox<String> hopChonPhienBaoCao;
    private DefaultTableModel duLieuBangBaoCao;
    private JTextField oHatGiong;
    private JTextField oTyLeKiemThu;
    private JTextArea vungChiSoHuanLuyen;
    private DefaultTableModel duLieuBangLichSuHuanLuyen;

    public GiaoDienChinh() {
        File thuMucHienTai = new File(System.getProperty("user.dir"));
        File thuMucDuAn = new File(thuMucHienTai, "lab.yaml").exists() ? thuMucHienTai : thuMucHienTai.getParentFile();
        this.cauNoi = new CauNoiPython(thuMucDuAn);

        setTitle("HỆ THỐNG DỰ ĐOÁN RỦI RO WI-FI — Nhóm 1");
        setSize(1140, 770);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        JPanel khungGoc = new JPanel(new BorderLayout(10, 10));
        khungGoc.setBorder(new EmptyBorder(12, 16, 12, 16));
        khungGoc.setBackground(new Color(245, 247, 250));

        // Tiêu đề chính
        JPanel phanDau = new JPanel(new BorderLayout());
        phanDau.setOpaque(false);
        JLabel tieuDe = new JLabel("HỆ THỐNG DỰ ĐOÁN RỦI RO WI-FI");
        tieuDe.setFont(new Font("Segoe UI", Font.BOLD, 24));
        tieuDe.setForeground(new Color(25, 52, 92));
        JLabel moTaPhu = new JLabel("Quét Wi-Fi thụ động  |  Gán nhãn dữ liệu  |  Dự đoán & Giải thích AI  |  Báo cáo & Huấn luyện mô hình");
        moTaPhu.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        moTaPhu.setForeground(new Color(80, 90, 105));
        phanDau.add(tieuDe, BorderLayout.NORTH);
        phanDau.add(moTaPhu, BorderLayout.SOUTH);

        // 4 thẻ chức năng chính
        cacTheChucNang = new JTabbedPane();
        cacTheChucNang.setFont(new Font("Segoe UI", Font.BOLD, 13));
        cacTheChucNang.addTab("Quét Wi-Fi", taoTabQuetWifi());
        cacTheChucNang.addTab("Gán nhãn", taoTabGanNhan());
        cacTheChucNang.addTab("Dự đoán & Giải thích", taoTabDuDoan());
        cacTheChucNang.addTab("Báo cáo & Huấn luyện", taoTabBaoCaoVaHuanLuyen());

        khungGoc.add(phanDau, BorderLayout.NORTH);
        khungGoc.add(cacTheChucNang, BorderLayout.CENTER);
        add(khungGoc);

        lamMoiTatCa();
    }

    // ==================== TAB 1: QUÉT WI-FI ====================
    private JPanel taoTabQuetWifi() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBorder(new EmptyBorder(10, 10, 10, 10));

        JPanel thanhDieuKhien = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 6));
        thanhDieuKhien.setBorder(BorderFactory.createTitledBorder("Chọn dải mạng phòng lab (lab.yaml) — Mọi điểm phát ngoài phạm vi sẽ bị chặn"));

        hopChonDaiMang = new JComboBox<>(new String[]{"lab-a", "lab-mau", "lab-b", "ngoai-lab"});
        hopChonDaiMang.setEditable(true);
        oNguoiThucHien = new JTextField("mongkieu", 12);

        JButton nutQuetTrucTiep = new JButton("Quét Wi-Fi thụ động");
        JButton nutNapCsv = new JButton("Nạp tệp CSV airodump-ng");
        JButton nutXemNhatKy = new JButton("Xem nhật ký từ chối");

        thanhDieuKhien.add(new JLabel("Dải mạng:"));
        thanhDieuKhien.add(hopChonDaiMang);
        thanhDieuKhien.add(new JLabel("Người thực hiện:"));
        thanhDieuKhien.add(oNguoiThucHien);
        thanhDieuKhien.add(nutQuetTrucTiep);
        thanhDieuKhien.add(nutNapCsv);
        thanhDieuKhien.add(nutXemNhatKy);

        nhanTrangThaiQuet = new JLabel("Chọn dải mạng và nhấn Quét Wi-Fi hoặc Nạp tệp CSV airodump-ng. (Thử 'lab-b' hoặc 'ngoai-lab' để kiểm tra chặn ngoài phạm vi)");
        nhanTrangThaiQuet.setForeground(new Color(40, 70, 110));

        duLieuBangQuet = new DefaultTableModel(
            new String[]{"Tên Wi-Fi (SSID)", "Địa chỉ BSSID", "Mã hóa", "Kênh", "Cường độ (dBm)", "Thuật toán (Cipher)", "Xác thực", "Số Beacon"}, 0
        ) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        bangQuet = new JTable(duLieuBangQuet);
        bangQuet.setRowHeight(24);
        bangQuet.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);

        // Thanh thao tác nhanh phía dưới bảng quét
        JPanel thanhThaoTac = new JPanel(new BorderLayout(10, 6));
        thanhThaoTac.setBorder(BorderFactory.createTitledBorder("Thao tác nhanh với điểm phát (BSSID) đang chọn"));
        nhanApDangChon = new JLabel("Nhấp vào một dòng BSSID trong bảng phía trên để chuyển sang trang Dự đoán & Giải thích.");
        nhanApDangChon.setForeground(new Color(60, 70, 85));

        nutChuyenSangDuDoan = new JButton("Chuyển sang Dự đoán & Giải thích →");
        nutChuyenSangDuDoan.setFont(new Font("Segoe UI", Font.BOLD, 13));
        nutChuyenSangDuDoan.setEnabled(false);

        thanhThaoTac.add(nhanApDangChon, BorderLayout.CENTER);
        thanhThaoTac.add(nutChuyenSangDuDoan, BorderLayout.EAST);

        bangQuet.getSelectionModel().addListSelectionListener(e -> {
            if (e.getValueIsAdjusting()) return;
            int dong = bangQuet.getSelectedRow();
            if (dong >= 0 && dong < danhSachApVuaQuet.size()) {
                Map<String, Object> ap = danhSachApVuaQuet.get(dong);
                String ssid = chuoi(ap.get("ssid"));
                String bssid = chuoi(ap.get("bssid"));
                nhanApDangChon.setText(String.format(
                    "Đang chọn: %s  (BSSID: %s  |  Mã hóa: %s  |  Kênh: %s  |  Cường độ: %s dBm)",
                    ssid.isBlank() ? "(Ẩn tên)" : ssid,
                    bssid,
                    chuoi(ap.get("ma_hoa")),
                    chuoi(ap.get("kenh")),
                    chuoi(ap.get("cuong_do_dbm"))
                ));
                nutChuyenSangDuDoan.setEnabled(true);
            } else {
                nhanApDangChon.setText("Nhấp vào một dòng BSSID trong bảng phía trên để chuyển sang trang Dự đoán & Giải thích.");
                nutChuyenSangDuDoan.setEnabled(false);
            }
        });

        bangQuet.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                if (e.getClickCount() == 2 && bangQuet.getSelectedRow() >= 0) {
                    moApDaChonSangTabDuDoan();
                }
            }
        });

        nutChuyenSangDuDoan.addActionListener(e -> moApDaChonSangTabDuDoan());

        nutQuetTrucTiep.addActionListener(e -> {
            String dai = String.valueOf(hopChonDaiMang.getSelectedItem()).trim();
            String nguoi = oNguoiThucHien.getText().trim();
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("dai_mang", dai);
                req.put("nguoi_chay", nguoi);
                @SuppressWarnings("unchecked")
                Map<String, Object> data = (Map<String, Object>) cauNoi.goiBackend("quet_truc_tiep", req);
                dienBangQuet(data);
                lamMoiDanhSachPhien();
            } catch (Exception ex) {
                nhanTrangThaiQuet.setText("BỊ TỪ CHỐI: " + ex.getMessage());
                JOptionPane.showMessageDialog(this, ex.getMessage(), "Chặn quét ngoài phạm vi phòng lab", JOptionPane.WARNING_MESSAGE);
            }
        });

        nutNapCsv.addActionListener(e -> {
            JFileChooser fc = new JFileChooser(new File(System.getProperty("user.dir")).getParentFile());
            fc.setDialogTitle("Chọn tệp CSV từ airodump-ng");
            if (fc.showOpenDialog(this) != JFileChooser.APPROVE_OPTION) return;
            String dai = String.valueOf(hopChonDaiMang.getSelectedItem()).trim();
            String nguoi = oNguoiThucHien.getText().trim();
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("csv_path", fc.getSelectedFile().getAbsolutePath());
                req.put("dai_mang", dai);
                req.put("nguoi_chay", nguoi);
                @SuppressWarnings("unchecked")
                Map<String, Object> data = (Map<String, Object>) cauNoi.goiBackend("nhap_csv", req);
                dienBangQuet(data);
                lamMoiDanhSachPhien();
            } catch (Exception ex) {
                nhanTrangThaiQuet.setText("BỊ TỪ CHỐI: " + ex.getMessage());
                JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi / Từ chối nạp dữ liệu", JOptionPane.WARNING_MESSAGE);
            }
        });

        nutXemNhatKy.addActionListener(e -> {
            try {
                @SuppressWarnings("unchecked")
                Map<String, Object> data = (Map<String, Object>) cauNoi.goiBackend("xem_nhat_ky_tu_choi", null);
                String log = String.valueOf(data.getOrDefault("log", ""));
                if (log.isBlank()) log = "(Chưa có lần quét nào bị từ chối)";
                JTextArea ta = new JTextArea(log, 16, 70);
                ta.setEditable(false);
                ta.setFont(new Font("Consolas", Font.PLAIN, 12));
                JOptionPane.showMessageDialog(this, new JScrollPane(ta), "Nhật ký từ chối quét", JOptionPane.INFORMATION_MESSAGE);
            } catch (Exception ex) {
                hienThiLoi(ex);
            }
        });

        JPanel phanTren = new JPanel(new BorderLayout(5, 5));
        phanTren.add(thanhDieuKhien, BorderLayout.NORTH);
        phanTren.add(nhanTrangThaiQuet, BorderLayout.SOUTH);

        panel.add(phanTren, BorderLayout.NORTH);
        panel.add(new JScrollPane(bangQuet), BorderLayout.CENTER);
        panel.add(thanhThaoTac, BorderLayout.SOUTH);
        return panel;
    }

    @SuppressWarnings("unchecked")
    private void dienBangQuet(Map<String, Object> duLieu) {
        duLieuBangQuet.setRowCount(0);
        danhSachApVuaQuet.clear();
        nutChuyenSangDuDoan.setEnabled(false);
        nhanApDangChon.setText("Nhấp vào một dòng BSSID trong bảng phía trên để chuyển sang trang Dự đoán & Giải thích.");

        List<Object> aps = (List<Object>) duLieu.get("aps");
        if (aps != null) {
            for (Object obj : aps) {
                Map<String, Object> ap = (Map<String, Object>) obj;
                danhSachApVuaQuet.add(ap);
                duLieuBangQuet.addRow(new Object[]{
                    ap.get("ssid"), ap.get("bssid"), ap.get("ma_hoa"),
                    ap.get("kenh"), ap.get("cuong_do_dbm"), ap.get("cipher"),
                    ap.get("xac_thuc"), ap.get("so_beacon")
                });
            }
        }
        nhanTrangThaiQuet.setText(String.format(
            "Phiên %s (dải %s): Giữ lại %s / %s điểm phát nghe được (đã loại bỏ các điểm phát ngoài phạm vi lab).",
            duLieu.get("ma_phien"), duLieu.get("dai_mang"), duLieu.get("so_ap_lab"), duLieu.get("tong_ap_nghe_duoc")
        ));
    }

    @SuppressWarnings("unchecked")
    private void moApDaChonSangTabDuDoan() {
        int dong = bangQuet.getSelectedRow();
        if (dong < 0 || dong >= danhSachApVuaQuet.size()) {
            JOptionPane.showMessageDialog(this, "Vui lòng chọn một BSSID trong bảng quét trước!");
            return;
        }
        Map<String, Object> ap = danhSachApVuaQuet.get(dong);
        String ssid = chuoi(ap.get("ssid"));
        String bssid = chuoi(ap.get("bssid"));

        Map<String, Object> dt = null;
        if (ap.get("dac_trung") instanceof Map) {
            dt = (Map<String, Object>) ap.get("dac_trung");
        }

        int kenh = chuyenSoNguyen(dt != null ? dt.get("kenh") : ap.get("kenh"), 0);
        double cuongDo = chuyenSoThuc(dt != null ? dt.get("cuong_do_dbm") : ap.get("cuong_do_dbm"), -70.0);
        int soBeacon = chuyenSoNguyen(dt != null ? dt.get("so_beacon") : ap.get("so_beacon"), 0);
        int pmfHoTro = chuyenSoNguyen(dt != null ? dt.get("pmf_ho_tro") : ap.get("pmf_ho_tro"), 0);
        int pmfBatBuoc = chuyenSoNguyen(dt != null ? dt.get("pmf_bat_buoc") : ap.get("pmf_bat_buoc"), 0);
        int coWps = chuyenSoNguyen(dt != null ? dt.get("co_wps") : ap.get("co_wps"), 0);
        int evilTwin = chuyenSoNguyen(dt != null ? dt.get("evil_twin") : ap.get("evil_twin"), 0);

        int mangMo, wep, wpa1, wpa2, wpa3, tkip, ccmp;
        if (dt != null) {
            mangMo = chuyenSoNguyen(dt.get("mang_mo"), 0);
            wep = chuyenSoNguyen(dt.get("wep"), 0);
            wpa1 = chuyenSoNguyen(dt.get("wpa1"), 0);
            wpa2 = chuyenSoNguyen(dt.get("wpa2"), 0);
            wpa3 = chuyenSoNguyen(dt.get("wpa3"), 0);
            tkip = chuyenSoNguyen(dt.get("tkip"), 0);
            ccmp = chuyenSoNguyen(dt.get("ccmp"), 0);
        } else {
            String maHoa = chuoi(ap.get("ma_hoa")).toUpperCase();
            String cipher = chuoi(ap.get("cipher")).toUpperCase();
            String xacThuc = chuoi(ap.get("xac_thuc")).toUpperCase();
            wep = maHoa.contains("WEP") ? 1 : 0;
            wpa1 = (maHoa.contains("WPA1") || maHoa.trim().equals("WPA")) ? 1 : 0;
            wpa2 = maHoa.contains("WPA2") ? 1 : 0;
            wpa3 = (maHoa.contains("WPA3") || xacThuc.contains("SAE")) ? 1 : 0;
            boolean khongMaHoa = maHoa.trim().isEmpty() || maHoa.trim().equals("--") || maHoa.trim().equals("OPN") || maHoa.trim().equals("OPEN");
            mangMo = (khongMaHoa && wep == 0 && wpa1 == 0 && wpa2 == 0 && wpa3 == 0) ? 1 : 0;
            tkip = cipher.contains("TKIP") ? 1 : 0;
            ccmp = (cipher.contains("CCMP") || cipher.contains("AES") || (wpa2 == 1 && tkip == 0)) ? 1 : 0;
        }

        dienMauThu(ssid, bssid, kenh, cuongDo, soBeacon, pmfHoTro, pmfBatBuoc, coWps, mangMo, wep, wpa1, wpa2, wpa3, tkip, ccmp, evilTwin);
        this.ketQuaDuDoanGanNhat = null;
        nhanKetQuaRuiRo.setText("ĐÃ ĐIỀN SẴN THÔNG SỐ — SẴN SÀNG DỰ ĐOÁN");
        nhanKetQuaRuiRo.setForeground(new Color(25, 52, 92));
        vungGiaiThich.setText(String.format(
            "Đã nạp sẵn 14 thông số của điểm phát %s (%s) từ màn hình Quét Wi-Fi.\nNhấn nút \"DỰ ĐOÁN RỦI RO\" bên dưới để xem kết quả phân loại và giải thích AI.",
            ssid.isBlank() ? "(Ẩn tên)" : ssid, bssid
        ));

        cacTheChucNang.setSelectedIndex(2);
    }

    // ==================== TAB 2: GÁN NHÃN ====================
    private JPanel taoTabGanNhan() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBorder(new EmptyBorder(10, 10, 10, 10));

        JPanel phanTren = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 6));
        hopChonPhienGanNhan = new JComboBox<>();
        JButton nutTai = new JButton("Tải danh sách điểm phát");
        JButton nutTuDongGan = new JButton("Gán nhãn gợi ý cả phiên (theo bảng luật)");
        phanTren.add(new JLabel("Chọn phiên quét:"));
        phanTren.add(hopChonPhienGanNhan);
        phanTren.add(nutTai);
        phanTren.add(nutTuDongGan);

        duLieuBangGanNhan = new DefaultTableModel(
            new String[]{"Tên Wi-Fi (SSID)", "Địa chỉ BSSID", "Mã hóa", "Kênh", "Cường độ (dBm)", "Mức rủi ro", "Lý do", "Người gán"}, 0
        ) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        bangGanNhan = new JTable(duLieuBangGanNhan);
        bangGanNhan.setRowHeight(24);
        bangGanNhan.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);

        JPanel bieuMau = new JPanel(new GridLayout(2, 4, 8, 8));
        bieuMau.setBorder(BorderFactory.createTitledBorder("Gán nhãn rủi ro cho điểm phát đã chọn (tối đa 1 nhãn / phiên / BSSID)"));

        oBssidDangChon = new JTextField();
        oBssidDangChon.setEditable(false);
        hopChonMucRuiRo = new JComboBox<>(new String[]{"Thấp", "Trung bình", "Cao"});
        oLyDo = new JTextField();
        oNguoiGanNhan = new JTextField("mongkieu");
        JButton nutLuuNhan = new JButton("Lưu nhãn");

        bieuMau.add(new JLabel("Địa chỉ BSSID:"));
        bieuMau.add(oBssidDangChon);
        bieuMau.add(new JLabel("Mức rủi ro:"));
        bieuMau.add(hopChonMucRuiRo);
        bieuMau.add(new JLabel("Lý do (bắt buộc):"));
        bieuMau.add(oLyDo);
        bieuMau.add(new JLabel("Người gán:"));
        JPanel oBenPhai = new JPanel(new BorderLayout(6, 0));
        oBenPhai.add(oNguoiGanNhan, BorderLayout.CENTER);
        oBenPhai.add(nutLuuNhan, BorderLayout.EAST);
        bieuMau.add(oBenPhai);

        bangGanNhan.getSelectionModel().addListSelectionListener(e -> {
            int dong = bangGanNhan.getSelectedRow();
            if (dong >= 0) {
                oBssidDangChon.setText(chuoi(duLieuBangGanNhan.getValueAt(dong, 1)));
                String mucHienTai = chuoi(duLieuBangGanNhan.getValueAt(dong, 5));
                if (!mucHienTai.isBlank()) hopChonMucRuiRo.setSelectedItem(mucHienTai);
                oLyDo.setText(chuoi(duLieuBangGanNhan.getValueAt(dong, 6)));
            }
        });

        nutTai.addActionListener(e -> taiBangGanNhan());
        hopChonPhienGanNhan.addActionListener(e -> {
            if (hopChonPhienGanNhan.getSelectedItem() != null) taiBangGanNhan();
        });

        nutLuuNhan.addActionListener(e -> {
            String phien = chuoi(hopChonPhienGanNhan.getSelectedItem());
            String bssid = oBssidDangChon.getText().trim();
            if (phien.isBlank() || bssid.isBlank()) {
                JOptionPane.showMessageDialog(this, "Vui lòng chọn 1 điểm phát (AP) trong bảng trước!");
                return;
            }
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("ma_phien", phien);
                req.put("bssid", bssid);
                req.put("muc_rui_ro", chuyenMaMucRuiRo(chuoi(hopChonMucRuiRo.getSelectedItem())));
                req.put("ly_do", oLyDo.getText().trim());
                req.put("nguoi_gan", oNguoiGanNhan.getText().trim());
                cauNoi.goiBackend("gan_nhan", req);
                taiBangGanNhan();
                JOptionPane.showMessageDialog(this, "Đã lưu nhãn cho " + bssid);
            } catch (Exception ex) {
                hienThiLoi(ex);
            }
        });

        nutTuDongGan.addActionListener(e -> {
            String phien = chuoi(hopChonPhienGanNhan.getSelectedItem());
            if (phien.isBlank()) return;
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("ma_phien", phien);
                req.put("nguoi_gan", oNguoiGanNhan.getText().trim());
                cauNoi.goiBackend("tu_dong_gan_nhan", req);
                taiBangGanNhan();
                JOptionPane.showMessageDialog(this, "Đã gán nhãn gợi ý theo bảng luật cho phiên " + phien);
            } catch (Exception ex) {
                hienThiLoi(ex);
            }
        });

        panel.add(phanTren, BorderLayout.NORTH);
        panel.add(new JScrollPane(bangGanNhan), BorderLayout.CENTER);
        panel.add(bieuMau, BorderLayout.SOUTH);
        return panel;
    }

    @SuppressWarnings("unchecked")
    private void taiBangGanNhan() {
        String phien = chuoi(hopChonPhienGanNhan.getSelectedItem());
        if (phien.isBlank()) return;
        try {
            Map<String, Object> req = new LinkedHashMap<>();
            req.put("ma_phien", phien);
            List<Object> aps = (List<Object>) cauNoi.goiBackend("lay_ap_phien", req);
            duLieuBangGanNhan.setRowCount(0);
            for (Object obj : aps) {
                Map<String, Object> ap = (Map<String, Object>) obj;
                duLieuBangGanNhan.addRow(new Object[]{
                    ap.get("ssid"), ap.get("bssid"), ap.get("ma_hoa"),
                    ap.get("kenh"), ap.get("cuong_do_dbm"),
                    ap.get("muc_rui_ro") == null ? "" : dinhDangMucRuiRo(chuoi(ap.get("muc_rui_ro"))),
                    ap.get("ly_do") == null ? "" : ap.get("ly_do"),
                    ap.get("nguoi_gan") == null ? "" : ap.get("nguoi_gan")
                });
            }
        } catch (Exception ex) {
            hienThiLoi(ex);
        }
    }

    // ==================== TAB 3: DỰ ĐOÁN & GIẢI THÍCH ====================
    private JPanel taoTabDuDoan() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBorder(new EmptyBorder(10, 10, 10, 10));

        JPanel thongTinAp = new JPanel(new GridLayout(1, 4, 8, 8));
        thongTinAp.setBorder(BorderFactory.createTitledBorder("Thông tin điểm phát Wi-Fi cần dự đoán"));
        oSsidDuDoan = new JTextField("LAB-GUEST");
        oBssidDuDoan = new JTextField("02:4c:41:42:00:05");
        thongTinAp.add(new JLabel("Tên Wi-Fi (SSID):"));
        thongTinAp.add(oSsidDuDoan);
        thongTinAp.add(new JLabel("Địa chỉ BSSID:"));
        thongTinAp.add(oBssidDuDoan);

        JPanel luoiThongSo = new JPanel(new GridLayout(0, 4, 8, 8));
        luoiThongSo.setBorder(BorderFactory.createTitledBorder("14 thông số đặc trưng đầu vào"));
        themOThongSoDuDoan(luoiThongSo, "Kênh Wi-Fi:", "6", "kenh");
        themOThongSoDuDoan(luoiThongSo, "Cường độ (dBm):", "-44", "cuong_do_dbm");
        themOThongSoDuDoan(luoiThongSo, "Số khung Beacon:", "121", "so_beacon");
        themOThongSoDuDoan(luoiThongSo, "Hỗ trợ PMF (0/1):", "0", "pmf_ho_tro");
        themOThongSoDuDoan(luoiThongSo, "Bắt buộc PMF (0/1):", "0", "pmf_bat_buoc");
        themOThongSoDuDoan(luoiThongSo, "Bật WPS (0/1):", "0", "co_wps");
        themOThongSoDuDoan(luoiThongSo, "Mạng mở không mật khẩu (0/1):", "1", "mang_mo");
        themOThongSoDuDoan(luoiThongSo, "Mã hóa WEP (0/1):", "0", "wep");
        themOThongSoDuDoan(luoiThongSo, "Mã hóa WPA1 (0/1):", "0", "wpa1");
        themOThongSoDuDoan(luoiThongSo, "Mã hóa WPA2 (0/1):", "0", "wpa2");
        themOThongSoDuDoan(luoiThongSo, "Mã hóa WPA3 (0/1):", "0", "wpa3");
        themOThongSoDuDoan(luoiThongSo, "Thuật toán TKIP (0/1):", "0", "tkip");
        themOThongSoDuDoan(luoiThongSo, "Thuật toán CCMP/AES (0/1):", "0", "ccmp");
        themOThongSoDuDoan(luoiThongSo, "Giả mạo Evil Twin (0/1):", "0", "evil_twin");

        JPanel khungKetQua = new JPanel(new BorderLayout(8, 8));
        khungKetQua.setBorder(BorderFactory.createTitledBorder("Kết quả dự đoán & 3 yếu tố giải thích quan trọng nhất từ mô hình AI"));
        nhanKetQuaRuiRo = new JLabel("CHƯA DỰ ĐOÁN");
        nhanKetQuaRuiRo.setFont(new Font("Segoe UI", Font.BOLD, 20));
        vungGiaiThich = new JTextArea("Nhập các thông số (hoặc chọn từ màn hình Quét Wi-Fi) rồi nhấn DỰ ĐOÁN RỦI RO.", 5, 50);
        vungGiaiThich.setEditable(false);
        vungGiaiThich.setFont(new Font("Consolas", Font.PLAIN, 13));
        khungKetQua.add(nhanKetQuaRuiRo, BorderLayout.NORTH);
        khungKetQua.add(new JScrollPane(vungGiaiThich), BorderLayout.CENTER);

        JButton nutDuDoan = new JButton("DỰ ĐOÁN RỦI RO");
        nutDuDoan.setFont(new Font("Segoe UI", Font.BOLD, 14));
        JButton nutXemBaoCao = new JButton("Xem báo cáo chi tiết");
        JButton nutMauThap = new JButton("Mẫu STU_2 (Thấp)");
        JButton nutMauTrungBinh = new JButton("Mẫu STU_7 kênh 3 (Trung bình)");
        JButton nutMauCao = new JButton("Mẫu Mạng Mở (Cao)");

        nutDuDoan.addActionListener(e -> chayDuDoanDonLe());
        nutXemBaoCao.addActionListener(e -> hienThiBaoCaoChiTiet());
        nutMauThap.addActionListener(e -> dienMauThu("STU_2", "58:c1:7a:de:f0:d1", 1, -50, 204, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0));
        nutMauTrungBinh.addActionListener(e -> dienMauThu("STU_7", "58:d9:d5:00:d3:74", 3, -62, 10, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0));
        nutMauCao.addActionListener(e -> dienMauThu("LAB-GUEST", "02:4c:41:42:00:05", 6, -44, 121, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0));

        JPanel thanhNut = new JPanel(new FlowLayout(FlowLayout.CENTER, 8, 5));
        thanhNut.add(nutDuDoan);
        thanhNut.add(nutXemBaoCao);
        thanhNut.add(nutMauThap);
        thanhNut.add(nutMauTrungBinh);
        thanhNut.add(nutMauCao);

        JPanel phanGiua = new JPanel(new BorderLayout(8, 8));
        phanGiua.add(thongTinAp, BorderLayout.NORTH);
        phanGiua.add(luoiThongSo, BorderLayout.CENTER);

        JPanel phanDuoi = new JPanel(new BorderLayout(8, 8));
        phanDuoi.add(khungKetQua, BorderLayout.CENTER);
        phanDuoi.add(thanhNut, BorderLayout.SOUTH);

        panel.add(phanGiua, BorderLayout.CENTER);
        panel.add(phanDuoi, BorderLayout.SOUTH);
        return panel;
    }

    private void themOThongSoDuDoan(JPanel panel, String nhan, String giaTriMacDinh, String khoa) {
        panel.add(new JLabel(nhan));
        JTextField tf = new JTextField(giaTriMacDinh);
        cacOThongSo.put(khoa, tf);
        panel.add(tf);
    }

    private void dienMauThu(String ssid, String bssid, int kenh, double cuongDo, int soBeacon,
                            int pmfHoTro, int pmfBatBuoc, int coWps, int mangMo, int wep, int wpa1,
                            int wpa2, int wpa3, int tkip, int ccmp, int evilTwin) {
        oSsidDuDoan.setText(ssid);
        oBssidDuDoan.setText(bssid);
        cacOThongSo.get("kenh").setText(String.valueOf(kenh));
        cacOThongSo.get("cuong_do_dbm").setText(cuongDo == Math.floor(cuongDo) ? String.valueOf((long) cuongDo) : String.valueOf(cuongDo));
        cacOThongSo.get("so_beacon").setText(String.valueOf(soBeacon));
        cacOThongSo.get("pmf_ho_tro").setText(String.valueOf(pmfHoTro));
        cacOThongSo.get("pmf_bat_buoc").setText(String.valueOf(pmfBatBuoc));
        cacOThongSo.get("co_wps").setText(String.valueOf(coWps));
        cacOThongSo.get("mang_mo").setText(String.valueOf(mangMo));
        cacOThongSo.get("wep").setText(String.valueOf(wep));
        cacOThongSo.get("wpa1").setText(String.valueOf(wpa1));
        cacOThongSo.get("wpa2").setText(String.valueOf(wpa2));
        cacOThongSo.get("wpa3").setText(String.valueOf(wpa3));
        cacOThongSo.get("tkip").setText(String.valueOf(tkip));
        cacOThongSo.get("ccmp").setText(String.valueOf(ccmp));
        cacOThongSo.get("evil_twin").setText(String.valueOf(evilTwin));
    }

    @SuppressWarnings("unchecked")
    private void chayDuDoanDonLe() {
        try {
            Map<String, Object> req = new LinkedHashMap<>();
            for (Map.Entry<String, JTextField> e : cacOThongSo.entrySet()) {
                String k = e.getKey();
                double v = Double.parseDouble(e.getValue().getText().trim());
                if (k.equals("cuong_do_dbm")) {
                    req.put(k, v);
                } else {
                    if (v != Math.floor(v)) throw new IllegalArgumentException(k + " phải là số nguyên.");
                    if (!k.equals("kenh") && !k.equals("so_beacon") && v != 0 && v != 1) {
                        throw new IllegalArgumentException(k + " chỉ được nhập 0 hoặc 1.");
                    }
                    req.put(k, (long) v);
                }
            }
            Map<String, Object> res = (Map<String, Object>) cauNoi.goiBackend("du_doan", req);
            this.ketQuaDuDoanGanNhat = res;
            String muc = chuoi(res.get("muc_rui_ro"));
            nhanKetQuaRuiRo.setText("MỨC ĐỘ RỦI RO: " + dinhDangMucRuiRo(muc).toUpperCase());
            if ("cao".equals(muc)) nhanKetQuaRuiRo.setForeground(Color.RED);
            else if ("trung_binh".equals(muc)) nhanKetQuaRuiRo.setForeground(new Color(210, 125, 0));
            else nhanKetQuaRuiRo.setForeground(new Color(25, 145, 75));

            StringBuilder sb = new StringBuilder();
            sb.append("Xác suất dự đoán: ").append(dinhDangXacSuat(res.get("xac_suat"))).append("\n");
            sb.append("3 yếu tố đóng góp cao nhất từ mô hình AI:\n");
            List<Object> factors = (List<Object>) res.get("yeu_to_giai_thich");
            int stt = 1;
            if (factors != null) {
                for (Object fObj : factors) {
                    Map<String, Object> f = (Map<String, Object>) fObj;
                    sb.append(String.format("  %d. %s [%s=%s, mức đóng góp=%s]\n",
                        stt++, f.get("mo_ta"), f.get("dac_trung"), f.get("gia_tri"), f.get("dong_gop")));
                }
            }
            vungGiaiThich.setText(sb.toString());
        } catch (Exception ex) {
            hienThiLoi(ex);
        }
    }

    private void hienThiBaoCaoChiTiet() {
        if (ketQuaDuDoanGanNhat == null) {
            JOptionPane.showMessageDialog(this, "Vui lòng nhấn DỰ ĐOÁN RỦI RO trước!");
            return;
        }
        StringBuilder r = new StringBuilder();
        r.append("BÁO CÁO ĐÁNH GIÁ RỦI RO WI-FI\n");
        r.append("=============================================\n");
        r.append("Tên Wi-Fi (SSID): ").append(oSsidDuDoan.getText()).append("\n");
        r.append("Địa chỉ BSSID: ").append(oBssidDuDoan.getText()).append("\n");
        r.append("KẾT QUẢ: ").append(nhanKetQuaRuiRo.getText()).append("\n\n");
        r.append(vungGiaiThich.getText()).append("\n");
        r.append("Chi tiết 14 thông số đầu vào:\n");
        for (Map.Entry<String, JTextField> e : cacOThongSo.entrySet()) {
            r.append("  - ").append(e.getKey()).append(": ").append(e.getValue().getText()).append("\n");
        }
        JTextArea ta = new JTextArea(r.toString(), 20, 62);
        ta.setEditable(false);
        ta.setFont(new Font("Consolas", Font.PLAIN, 13));
        JOptionPane.showMessageDialog(this, new JScrollPane(ta), "Báo cáo chi tiết", JOptionPane.INFORMATION_MESSAGE);
    }

    // ==================== TAB 4: BÁO CÁO & HUẤN LUYỆN ====================
    private JPanel taoTabBaoCaoVaHuanLuyen() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBorder(new EmptyBorder(10, 10, 10, 10));

        // Phần trên: Báo cáo phiên đã lưu & Xuất CSV
        JPanel khungBaoCao = new JPanel(new BorderLayout(6, 6));
        khungBaoCao.setBorder(BorderFactory.createTitledBorder("Báo cáo phiên quét đã lưu & Xuất tệp CSV"));

        JPanel thanhBaoCao = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 4));
        hopChonPhienBaoCao = new JComboBox<>();
        JButton nutMoBaoCao = new JButton("Mở báo cáo phiên");
        JButton nutXuatCsv = new JButton("Xuất tệp CSV");
        thanhBaoCao.add(new JLabel("Chọn phiên:"));
        thanhBaoCao.add(hopChonPhienBaoCao);
        thanhBaoCao.add(nutMoBaoCao);
        thanhBaoCao.add(nutXuatCsv);

        duLieuBangBaoCao = new DefaultTableModel(
            new String[]{"Tên Wi-Fi (SSID)", "Địa chỉ BSSID", "Mã hóa", "Kênh", "Cường độ (dBm)", "Nhãn người gán", "Dự đoán AI", "Giải thích (tối đa 3 yếu tố)"}, 0
        ) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        JTable bangBaoCao = new JTable(duLieuBangBaoCao);
        bangBaoCao.setRowHeight(24);
        khungBaoCao.add(thanhBaoCao, BorderLayout.NORTH);
        khungBaoCao.add(new JScrollPane(bangBaoCao), BorderLayout.CENTER);

        // Phần dưới: Huấn luyện & Đánh giá mô hình
        JPanel khungHuanLuyen = new JPanel(new BorderLayout(6, 6));
        khungHuanLuyen.setBorder(BorderFactory.createTitledBorder("Huấn luyện & Đánh giá mô hình học máy"));

        JPanel thanhHuanLuyen = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 4));
        oHatGiong = new JTextField("42", 6);
        oTyLeKiemThu = new JTextField("0.2", 6);
        JButton nutHuanLuyen = new JButton("Huấn luyện & Đánh giá (so với bảng luật)");
        thanhHuanLuyen.add(new JLabel("Hạt giống (Seed):"));
        thanhHuanLuyen.add(oHatGiong);
        thanhHuanLuyen.add(new JLabel("Tỷ lệ kiểm thử:"));
        thanhHuanLuyen.add(oTyLeKiemThu);
        thanhHuanLuyen.add(nutHuanLuyen);

        vungChiSoHuanLuyen = new JTextArea(4, 60);
        vungChiSoHuanLuyen.setEditable(false);
        vungChiSoHuanLuyen.setFont(new Font("Consolas", Font.PLAIN, 12));

        duLieuBangLichSuHuanLuyen = new DefaultTableModel(
            new String[]{"ID", "Thời điểm", "Seed", "Tỷ lệ", "Huấn luyện/Kiểm thử", "Độ chính xác (AI)", "F1 (AI)", "Độ chính xác (Luật)", "Mã băm dữ liệu"}, 0
        ) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        JTable bangLichSu = new JTable(duLieuBangLichSuHuanLuyen);
        bangLichSu.setRowHeight(22);

        JPanel thanHuanLuyen = new JPanel(new GridLayout(1, 2, 8, 8));
        thanHuanLuyen.add(new JScrollPane(vungChiSoHuanLuyen));
        thanHuanLuyen.add(new JScrollPane(bangLichSu));
        thanHuanLuyen.setPreferredSize(new Dimension(900, 150));

        khungHuanLuyen.add(thanhHuanLuyen, BorderLayout.NORTH);
        khungHuanLuyen.add(thanHuanLuyen, BorderLayout.CENTER);

        nutMoBaoCao.addActionListener(e -> taiBaoCaoPhien());
        hopChonPhienBaoCao.addActionListener(e -> {
            if (hopChonPhienBaoCao.getSelectedItem() != null) taiBaoCaoPhien();
        });

        nutXuatCsv.addActionListener(e -> {
            String phien = chuoi(hopChonPhienBaoCao.getSelectedItem());
            if (phien.isBlank()) return;
            JFileChooser fc = new JFileChooser();
            fc.setSelectedFile(new File("bao_cao_" + phien + ".csv"));
            if (fc.showSaveDialog(this) != JFileChooser.APPROVE_OPTION) return;
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("ma_phien", phien);
                req.put("output_path", fc.getSelectedFile().getAbsolutePath());
                @SuppressWarnings("unchecked")
                Map<String, Object> res = (Map<String, Object>) cauNoi.goiBackend("xuat_csv", req);
                JOptionPane.showMessageDialog(this, "Đã xuất tệp CSV thành công:\n" + res.get("path"));
            } catch (Exception ex) {
                hienThiLoi(ex);
            }
        });

        nutHuanLuyen.addActionListener(e -> {
            try {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("hat_giong", Integer.parseInt(oHatGiong.getText().trim()));
                req.put("ty_le_tach", Double.parseDouble(oTyLeKiemThu.getText().trim()));
                @SuppressWarnings("unchecked")
                Map<String, Object> m = (Map<String, Object>) cauNoi.goiBackend("huan_luyen", req);
                vungChiSoHuanLuyen.setText(String.format(
                    "Phương pháp tách: %s | Seed=%s | Tỷ lệ kiểm thử=%s\n"
                    + "Số mẫu: Tổng=%s (Huấn luyện=%s, Kiểm thử=%s)\n"
                    + "Mô hình AI: Độ chính xác=%s | F1-macro=%s\n"
                    + "So sánh bảng luật: Độ chính xác=%s | F1-macro=%s | Mã băm=%s",
                    m.get("phuong_phap_tach"), m.get("hat_giong"), m.get("ty_le_tach"),
                    m.get("tong_mau"), m.get("so_mau_train"), m.get("so_mau_test"),
                    m.get("accuracy"), m.get("f1_macro"),
                    m.get("baseline_accuracy"), m.get("baseline_f1_macro"), m.get("hash_du_lieu")
                ));
                lamMoiLichSuHuanLuyen();
                taiBaoCaoPhien();
            } catch (Exception ex) {
                hienThiLoi(ex);
            }
        });

        JSplitPane chiaKhung = new JSplitPane(JSplitPane.VERTICAL_SPLIT, khungBaoCao, khungHuanLuyen);
        chiaKhung.setResizeWeight(0.62);
        panel.add(chiaKhung, BorderLayout.CENTER);
        return panel;
    }

    @SuppressWarnings("unchecked")
    private void taiBaoCaoPhien() {
        String phien = chuoi(hopChonPhienBaoCao.getSelectedItem());
        if (phien.isBlank()) return;
        try {
            Map<String, Object> req = new LinkedHashMap<>();
            req.put("ma_phien", phien);
            Map<String, Object> res = (Map<String, Object>) cauNoi.goiBackend("bao_cao_phien", req);
            List<Object> aps = (List<Object>) res.get("danh_sach_ap");
            duLieuBangBaoCao.setRowCount(0);
            if (aps != null) {
                for (Object obj : aps) {
                    Map<String, Object> ap = (Map<String, Object>) obj;
                    duLieuBangBaoCao.addRow(new Object[]{
                        ap.get("ssid"), ap.get("bssid"), ap.get("ma_hoa"),
                        ap.get("kenh"), ap.get("cuong_do_dbm"),
                        ap.get("nhan_nguoi_gan") == null ? "" : dinhDangMucRuiRo(chuoi(ap.get("nhan_nguoi_gan"))),
                        ap.get("du_doan") == null ? "" : dinhDangMucRuiRo(chuoi(ap.get("du_doan"))),
                        ap.get("giai_thich_ngan")
                    });
                }
            }
        } catch (Exception ex) {
            hienThiLoi(ex);
        }
    }

    private void lamMoiTatCa() {
        lamMoiDanhSachPhien();
        lamMoiLichSuHuanLuyen();
    }

    @SuppressWarnings("unchecked")
    private void lamMoiDanhSachPhien() {
        try {
            List<Object> cacPhien = (List<Object>) cauNoi.goiBackend("danh_sach_phien", null);
            hopChonPhienGanNhan.removeAllItems();
            hopChonPhienBaoCao.removeAllItems();
            for (Object obj : cacPhien) {
                Map<String, Object> s = (Map<String, Object>) obj;
                String id = chuoi(s.get("ma_phien"));
                hopChonPhienGanNhan.addItem(id);
                hopChonPhienBaoCao.addItem(id);
            }
            if (hopChonPhienGanNhan.getItemCount() > 0) {
                taiBangGanNhan();
                taiBaoCaoPhien();
            }
        } catch (Exception ignored) {
        }
    }

    @SuppressWarnings("unchecked")
    private void lamMoiLichSuHuanLuyen() {
        try {
            List<Object> lichSu = (List<Object>) cauNoi.goiBackend("lich_su_huan_luyen", null);
            duLieuBangLichSuHuanLuyen.setRowCount(0);
            for (Object obj : lichSu) {
                Map<String, Object> r = (Map<String, Object>) obj;
                duLieuBangLichSuHuanLuyen.addRow(new Object[]{
                    r.get("id"), r.get("thoi_diem"), r.get("hat_giong"), r.get("ty_le_tach"),
                    r.get("so_mau_train") + "/" + r.get("so_mau_test"),
                    r.get("accuracy"), r.get("f1_macro"),
                    r.get("baseline_accuracy"), r.get("hash_du_lieu")
                });
            }
        } catch (Exception ignored) {
        }
    }

    private static String dinhDangMucRuiRo(String ma) {
        if (ma == null) return "";
        switch (ma.trim().toLowerCase()) {
            case "thap": return "Thấp";
            case "trung_binh": return "Trung bình";
            case "cao": return "Cao";
            default: return ma;
        }
    }

    private static String chuyenMaMucRuiRo(String hienThi) {
        if (hienThi == null) return "thap";
        switch (hienThi.trim().toLowerCase()) {
            case "thấp":
            case "thap":
                return "thap";
            case "trung bình":
            case "trung_binh":
                return "trung_binh";
            case "cao":
                return "cao";
            default:
                return hienThi.trim().toLowerCase();
        }
    }

    @SuppressWarnings("unchecked")
    private static String dinhDangXacSuat(Object xacSuatObj) {
        if (!(xacSuatObj instanceof Map)) return chuoi(xacSuatObj);
        Map<String, Object> m = (Map<String, Object>) xacSuatObj;
        List<String> phan = new ArrayList<>();
        for (Map.Entry<String, Object> e : m.entrySet()) {
            double p = chuyenSoThuc(e.getValue(), 0.0) * 100.0;
            phan.add(String.format("%s: %.1f%%", dinhDangMucRuiRo(e.getKey()), p));
        }
        return String.join("  |  ", phan);
    }

    private static int chuyenSoNguyen(Object o, int macDinh) {
        if (o == null) return macDinh;
        try {
            return (int) Math.round(Double.parseDouble(String.valueOf(o).trim()));
        } catch (Exception e) {
            return macDinh;
        }
    }

    private static double chuyenSoThuc(Object o, double macDinh) {
        if (o == null) return macDinh;
        try {
            return Double.parseDouble(String.valueOf(o).trim());
        } catch (Exception e) {
            return macDinh;
        }
    }

    private static String chuoi(Object o) {
        return o == null ? "" : String.valueOf(o);
    }

    private void hienThiLoi(Exception ex) {
        JOptionPane.showMessageDialog(this, ex.getMessage(), "Thông báo lỗi", JOptionPane.ERROR_MESSAGE);
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
            } catch (Exception ignored) {}
            new GiaoDienChinh().setVisible(true);
        });
    }
}
