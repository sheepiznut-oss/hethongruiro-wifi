import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * Cầu nối gọi backend Python (backend.giao_tiep_cli) bằng Base64 UTF-8 JSON để tránh lỗi mã hóa trên Windows.
 */
public final class CauNoiPython {
    private final File thuMucDuAn;
    private final String duongDanPython;

    public CauNoiPython(File thuMucDuAn) {
        this.thuMucDuAn = thuMucDuAn;
        this.duongDanPython = timTrinhThongDichPython();
    }

    private static String timTrinhThongDichPython() {
        String envPy = System.getenv("WIFI_PYTHON");
        if (envPy != null && !envPy.isBlank() && new File(envPy).exists()) {
            return envPy;
        }
        String localApp = System.getenv("LOCALAPPDATA");
        if (localApp != null) {
            File pyRoot = new File(localApp, "Programs\\Python");
            if (pyRoot.isDirectory()) {
                File[] dirs = pyRoot.listFiles(f -> f.isDirectory() && f.getName().startsWith("Python"));
                if (dirs != null) {
                    Arrays.sort(dirs, Comparator.comparing(File::getName).reversed());
                    for (File d : dirs) {
                        File exe = new File(d, "python.exe");
                        if (exe.exists()) return exe.getAbsolutePath();
                    }
                }
            }
        }
        boolean laWindows = System.getProperty("os.name").toLowerCase().contains("win");
        return laWindows ? "python" : "python3";
    }

    public Object goiBackend(String hanhDong, Map<String, Object> duLieu) throws Exception {
        String json = XuLyJson.chuyenThanhChuoi(duLieu == null ? Collections.emptyMap() : duLieu);
        String maHoaB64 = Base64.getEncoder().encodeToString(json.getBytes(StandardCharsets.UTF_8));

        ProcessBuilder pb = new ProcessBuilder(
            duongDanPython, "-m", "backend.giao_tiep_cli", hanhDong, maHoaB64, "--b64"
        );
        pb.directory(thuMucDuAn);
        pb.redirectErrorStream(true);

        Process proc = pb.start();
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(
                new InputStreamReader(proc.getInputStream(), StandardCharsets.UTF_8))) {
            String line;
            while ((line = br.readLine()) != null) {
                if (!line.isBlank()) {
                    sb.append(line.trim());
                }
            }
        }
        int maThoat = proc.waitFor();
        String ketQuaTho = sb.toString().trim();
        if (maThoat != 0 || ketQuaTho.isEmpty()) {
            throw new RuntimeException("Lỗi backend Python (" + maThoat + "): " + ketQuaTho);
        }

        String jsonGiaiMa;
        try {
            jsonGiaiMa = new String(Base64.getDecoder().decode(ketQuaTho), StandardCharsets.UTF_8);
        } catch (IllegalArgumentException ex) {
            throw new RuntimeException("Phản hồi backend không hợp lệ: " + ketQuaTho);
        }

        Map<String, Object> phanHoi = XuLyJson.phanTichDoiTuong(jsonGiaiMa);
        if (!Boolean.TRUE.equals(phanHoi.get("ok"))) {
            throw new RuntimeException(String.valueOf(phanHoi.getOrDefault("error", "Lỗi không xác định")));
        }
        return phanHoi.get("data");
    }

    public String layDuongDanPython() {
        return duongDanPython;
    }
}
