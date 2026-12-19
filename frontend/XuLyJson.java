import java.util.*;

/**
 * Bộ phân tích và đóng gói JSON gọn nhẹ cho giao tiếp Java Swing <-> Python CLI.
 */
public final class XuLyJson {
    private final String chuoiJson;
    private int viTri;

    private XuLyJson(String chuoiJson) {
        this.chuoiJson = chuoiJson;
        this.viTri = 0;
    }

    public static Object phanTich(String json) {
        XuLyJson boPhanTich = new XuLyJson(json.trim());
        return boPhanTich.docGiaTri();
    }

    @SuppressWarnings("unchecked")
    public static Map<String, Object> phanTichDoiTuong(String json) {
        return (Map<String, Object>) phanTich(json);
    }

    public static String chuyenThanhChuoi(Object giaTri) {
        if (giaTri == null) return "null";
        if (giaTri instanceof Boolean || giaTri instanceof Number) return giaTri.toString();
        if (giaTri instanceof String) return bocChuoi((String) giaTri);
        if (giaTri instanceof Map<?, ?>) {
            StringBuilder sb = new StringBuilder("{");
            boolean dauTien = true;
            for (Map.Entry<?, ?> e : ((Map<?, ?>) giaTri).entrySet()) {
                if (!dauTien) sb.append(",");
                dauTien = false;
                sb.append(bocChuoi(String.valueOf(e.getKey()))).append(":").append(chuyenThanhChuoi(e.getValue()));
            }
            sb.append("}");
            return sb.toString();
        }
        if (giaTri instanceof Collection<?>) {
            StringBuilder sb = new StringBuilder("[");
            boolean dauTien = true;
            for (Object phanTu : (Collection<?>) giaTri) {
                if (!dauTien) sb.append(",");
                dauTien = false;
                sb.append(chuyenThanhChuoi(phanTu));
            }
            sb.append("]");
            return sb.toString();
        }
        return bocChuoi(String.valueOf(giaTri));
    }

    private static String bocChuoi(String vanBan) {
        StringBuilder sb = new StringBuilder("\"");
        for (int i = 0; i < vanBan.length(); i++) {
            char c = vanBan.charAt(i);
            switch (c) {
                case '"': sb.append("\\\""); break;
                case '\\': sb.append("\\\\"); break;
                case '\b': sb.append("\\b"); break;
                case '\f': sb.append("\\f"); break;
                case '\n': sb.append("\\n"); break;
                case '\r': sb.append("\\r"); break;
                case '\t': sb.append("\\t"); break;
                default:
                    if (c < 0x20) {
                        sb.append(String.format("\\u%04x", (int) c));
                    } else {
                        sb.append(c);
                    }
            }
        }
        sb.append("\"");
        return sb.toString();
    }

    private void boKhoangTrang() {
        while (viTri < chuoiJson.length() && Character.isWhitespace(chuoiJson.charAt(viTri))) viTri++;
    }

    private Object docGiaTri() {
        boKhoangTrang();
        if (viTri >= chuoiJson.length()) throw new IllegalArgumentException("Chuỗi JSON kết thúc bất ngờ");
        char c = chuoiJson.charAt(viTri);
        if (c == '{') return docDoiTuong();
        if (c == '[') return docMang();
        if (c == '"') return docChuoi();
        if (c == 't') { viTri += 4; return Boolean.TRUE; }
        if (c == 'f') { viTri += 5; return Boolean.FALSE; }
        if (c == 'n') { viTri += 4; return null; }
        return docSo();
    }

    private Map<String, Object> docDoiTuong() {
        Map<String, Object> map = new LinkedHashMap<>();
        viTri++; // '{'
        boKhoangTrang();
        if (viTri < chuoiJson.length() && chuoiJson.charAt(viTri) == '}') {
            viTri++;
            return map;
        }
        while (true) {
            boKhoangTrang();
            String khoa = docChuoi();
            boKhoangTrang();
            if (chuoiJson.charAt(viTri) != ':') throw new IllegalArgumentException("Thiếu dấu ':' tại vị trí " + viTri);
            viTri++;
            Object giaTri = docGiaTri();
            map.put(khoa, giaTri);
            boKhoangTrang();
            char tiepTheo = chuoiJson.charAt(viTri++);
            if (tiepTheo == '}') break;
            if (tiepTheo != ',') throw new IllegalArgumentException("Thiếu dấu ',' hoặc '}' tại vị trí " + viTri);
        }
        return map;
    }

    private List<Object> docMang() {
        List<Object> danhSach = new ArrayList<>();
        viTri++; // '['
        boKhoangTrang();
        if (viTri < chuoiJson.length() && chuoiJson.charAt(viTri) == ']') {
            viTri++;
            return danhSach;
        }
        while (true) {
            danhSach.add(docGiaTri());
            boKhoangTrang();
            char tiepTheo = chuoiJson.charAt(viTri++);
            if (tiepTheo == ']') break;
            if (tiepTheo != ',') throw new IllegalArgumentException("Thiếu dấu ',' hoặc ']' tại vị trí " + viTri);
        }
        return danhSach;
    }

    private String docChuoi() {
        viTri++; // '"'
        StringBuilder sb = new StringBuilder();
        while (viTri < chuoiJson.length()) {
            char c = chuoiJson.charAt(viTri++);
            if (c == '"') break;
            if (c == '\\') {
                char kyTuThoat = chuoiJson.charAt(viTri++);
                switch (kyTuThoat) {
                    case '"': sb.append('"'); break;
                    case '\\': sb.append('\\'); break;
                    case '/': sb.append('/'); break;
                    case 'b': sb.append('\b'); break;
                    case 'f': sb.append('\f'); break;
                    case 'n': sb.append('\n'); break;
                    case 'r': sb.append('\r'); break;
                    case 't': sb.append('\t'); break;
                    case 'u':
                        String hex = chuoiJson.substring(viTri, viTri + 4);
                        sb.append((char) Integer.parseInt(hex, 16));
                        viTri += 4;
                        break;
                    default: sb.append(kyTuThoat);
                }
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }

    private Number docSo() {
        int batDau = viTri;
        while (viTri < chuoiJson.length()) {
            char c = chuoiJson.charAt(viTri);
            if ("-+.eE0123456789".indexOf(c) >= 0) viTri++;
            else break;
        }
        String raw = chuoiJson.substring(batDau, viTri);
        if (raw.contains(".") || raw.contains("e") || raw.contains("E")) {
            return Double.parseDouble(raw);
        }
        return Long.parseLong(raw);
    }
}
