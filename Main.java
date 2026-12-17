
import javax.swing.*;
import javax.swing.border.EmptyBorder;
import java.awt.*;
import java.io.*;
import java.util.LinkedHashMap;
import java.util.Map;
import java.nio.charset.StandardCharsets;
import java.util.Base64;

public class Main extends JFrame {

    private final Map<String, JTextField> fields = new LinkedHashMap<>();
    private JLabel riskLabel;
    private JLabel noteLabel;
	private String noiDungBaoCao = "";
    public Main() {
        setTitle("WIFI RISK PREDICTION");
        setSize(950, 750);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        JPanel main = new JPanel(new BorderLayout(15, 15));
        main.setBorder(new EmptyBorder(20, 25, 20, 25));
        main.setBackground(new Color(245, 247, 250));

        JLabel title = new JLabel("WI-FI RISK PREDICTION");
        title.setFont(new Font("Arial", Font.BOLD, 27));
        title.setForeground(new Color(30, 55, 90));

        JLabel subtitle = new JLabel(
            "HE THONG PHAN TICH VA DANH GIA RUI RO WI-FI"
        );

        JPanel header = new JPanel(new GridLayout(2, 1, 5, 5));
        header.setOpaque(false);
        header.add(title);
        header.add(subtitle);

        // Thong tin Wi-Fi
        JPanel info = new JPanel(new GridLayout(2, 2, 10, 10));
        info.setBackground(Color.WHITE);
        info.setBorder(BorderFactory.createTitledBorder("THONG TIN WI-FI"));

        JTextField ssid = new JTextField("LAB-GUEST");
        JTextField bssid = new JTextField("02:4C:41:42:00:05");

        info.add(new JLabel("Ten Wi-Fi (SSID):"));
        info.add(ssid);
        info.add(new JLabel("Dia chi BSSID:"));
        info.add(bssid);

        // 14 dac trung dau vao
        JPanel inputPanel = new JPanel(new GridLayout(0, 2, 10, 10));
        inputPanel.setBackground(Color.WHITE);
        inputPanel.setBorder(
            BorderFactory.createTitledBorder("14 DAC TRUNG DANH GIA")
        );

        addField(inputPanel, "Kenh Wi-Fi:", "6", "kenh");
        addField(inputPanel, "Cuong do (dBm):", "-44", "cuong_do_dbm");
        addField(inputPanel, "So Beacon:", "121", "so_beacon");

        addField(inputPanel, "PMF ho tro (0/1):", "0", "pmf_ho_tro");
        addField(inputPanel, "PMF bat buoc (0/1):", "0", "pmf_bat_buoc");
        addField(inputPanel, "Co WPS (0/1):", "0", "co_wps");

        addField(inputPanel, "Mang mo (0/1):", "1", "mang_mo");
        addField(inputPanel, "Su dung WEP (0/1):", "0", "wep");
        addField(inputPanel, "Su dung WPA1 (0/1):", "0", "wpa1");
        addField(inputPanel, "Su dung WPA2 (0/1):", "0", "wpa2");
        addField(inputPanel, "Su dung WPA3 (0/1):", "0", "wpa3");

        addField(inputPanel, "Su dung TKIP (0/1):", "0", "tkip");
        addField(inputPanel, "Su dung CCMP (0/1):", "0", "ccmp");
        addField(inputPanel, "Evil Twin (0/1):", "0", "evil_twin");

        JPanel resultPanel = new JPanel(new GridLayout(2, 1, 10, 10));
        resultPanel.setBackground(Color.WHITE);
        resultPanel.setBorder(
            BorderFactory.createTitledBorder("KET QUA DU DOAN")
        );

        riskLabel = new JLabel("CHUA DU DOAN");
        riskLabel.setFont(new Font("Arial", Font.BOLD, 23));

        noteLabel = new JLabel("Nhap thong tin va nhan DU DOAN RUI RO.");

        resultPanel.add(riskLabel);
        resultPanel.add(noteLabel);


        
JButton predictButton = new JButton("DU DOAN RUI RO");
predictButton.setFont(new Font("Arial", Font.BOLD, 16));

JButton reportButton = new JButton("XEM BAO CAO");
reportButton.setFont(new Font("Arial", Font.BOLD, 16));

JButton historyButton = new JButton("LICH SU DU DOAN");
historyButton.setFont(new Font("Arial", Font.BOLD, 16));

JButton pdfButton = new JButton("XUAT BAO CAO PDF");
pdfButton.setFont(new Font("Arial", Font.BOLD, 16));

pdfButton.addActionListener(e -> {
    if (noiDungBaoCao.isEmpty()) {
        JOptionPane.showMessageDialog(
            this,
            "Vui long bam XEM BAO CAO truoc!",
            "THONG BAO",
            JOptionPane.INFORMATION_MESSAGE
        );
        return;
    }

    JTextArea area = new JTextArea(noiDungBaoCao);

    try {
        boolean ketQua = area.print(
            null, null, true, null, null, true
        );

        if (ketQua) {
            JOptionPane.showMessageDialog(
                this,
                "Da gui bao cao den may in!"
            );
        }
    } catch (Exception ex) {
        JOptionPane.showMessageDialog(
            this,
            "Loi xuat PDF: " + ex.getMessage()
        );
    }
});

historyButton.addActionListener(e -> {
    try {
        showPredictionHistory();
    } catch (Exception ex) {
        JOptionPane.showMessageDialog(null, ex.getMessage());
    }
});

        JButton resetButton = new JButton("DAT LAI");

        predictButton.addActionListener(e -> {
            try {
                String json = createJson();
System.out.println("JSON JAVA GUI: " + json);

String result = callPython(json);
savePrediction(json, result, ssid.getText(), bssid.getText());

                riskLabel.setText("MUC DO RUI RO: " + result.toUpperCase());

                if (result.equals("cao")) {
                    riskLabel.setForeground(Color.RED);
                } else if (result.equals("trung_binh")) {
                    riskLabel.setForeground(new Color(220, 140, 0));
                } else if (result.equals("thap")) {
                    riskLabel.setForeground(new Color(30, 150, 80));
                } else {
                    riskLabel.setForeground(Color.BLACK);
                }

                noteLabel.setText("Ket qua tu mo hinh Python.");

            } catch (Exception ex) {
                JOptionPane.showMessageDialog(
                    this,
                    ex.getMessage(),
                    "LOI DU DOAN",
                    JOptionPane.ERROR_MESSAGE
                );
            }
        });


reportButton.addActionListener(e -> {
    String ketQua = riskLabel.getText();

    if (ketQua.equals("CHUA DU DOAN")) {
        JOptionPane.showMessageDialog(
            this,
            "Vui long du doan rui ro truoc!",
            "THONG BAO",
            JOptionPane.INFORMATION_MESSAGE
        );
        return;
    }

    StringBuilder report = new StringBuilder();

    report.append("BAO CAO DANH GIA RUI RO WI-FI\n");
    report.append("====================================\n\n");

    report.append("TEN WI-FI: ").append(ssid.getText()).append("\n");
    report.append("BSSID: ").append(bssid.getText()).append("\n");
    report.append("KET QUA: ").append(ketQua).append("\n");

    report.append("THOI GIAN: ")
        .append(java.time.LocalDateTime.now().format(
            java.time.format.DateTimeFormatter.ofPattern(
                "dd/MM/yyyy HH:mm:ss"
            )
        ))
        .append("\n\n");

    report.append("1. CAC DAU HIEU RUI RO\n");

    boolean coNguyenNhan = false;

    if (fields.get("mang_mo").getText().trim().equals("1")) {
        report.append("- Wi-Fi dang la mang mo, khong co ma hoa.\n");
        coNguyenNhan = true;
    }

    if (fields.get("wep").getText().trim().equals("1")) {
        report.append("- Wi-Fi dang su dung WEP, phuong thuc bao mat cu.\n");
        coNguyenNhan = true;
    }

    if (fields.get("wpa1").getText().trim().equals("1")) {
        report.append("- Wi-Fi dang su dung WPA1, nen nang cap.\n");
        coNguyenNhan = true;
    }

    if (fields.get("co_wps").getText().trim().equals("1")) {
        report.append("- Wi-Fi dang bat WPS.\n");
        coNguyenNhan = true;
    }

    if (fields.get("tkip").getText().trim().equals("1")) {
        report.append("- Wi-Fi dang su dung TKIP.\n");
        coNguyenNhan = true;
    }

    if (fields.get("pmf_ho_tro").getText().trim().equals("0")) {
        report.append("- Wi-Fi khong ho tro PMF.\n");
        coNguyenNhan = true;
    }

    if (fields.get("evil_twin").getText().trim().equals("1")) {
        report.append("- Co dau hieu Evil Twin can kiem tra.\n");
        coNguyenNhan = true;
    }

    if (!coNguyenNhan) {
        report.append("- Khong phat hien cac dau hieu rui ro tren.\n");
    }

    report.append("\n2. DE XUAT KHAC PHUC\n");

    if (fields.get("mang_mo").getText().trim().equals("1")
            || fields.get("wep").getText().trim().equals("1")
            || fields.get("wpa1").getText().trim().equals("1")) {
        report.append("- Su dung WPA2-AES hoac WPA3.\n");
        report.append("- Dat mat khau Wi-Fi manh.\n");
    }

    if (fields.get("co_wps").getText().trim().equals("1")) {
        report.append("- Tat WPS neu khong can su dung.\n");
    }

    if (fields.get("tkip").getText().trim().equals("1")) {
        report.append("- Chuyen sang ma hoa AES/CCMP.\n");
    }

    if (fields.get("pmf_ho_tro").getText().trim().equals("0")) {
        report.append("- Su dung thiet bi ho tro PMF neu co the.\n");
    }

    if (fields.get("evil_twin").getText().trim().equals("1")) {
        report.append("- Kiem tra diem truy cap va xac nhan dung mang Wi-Fi.\n");
    }

    if (!coNguyenNhan) {
        report.append("- Tiep tuc duy tri cau hinh bao mat hien tai.\n");
        report.append("- Kiem tra va cap nhat firmware dinh ky.\n");
    }

    report.append("\n3. THONG SO PHAN TICH\n");

    for (Map.Entry<String, JTextField> entry : fields.entrySet()) {
        report.append(entry.getKey())
            .append(": ")
            .append(entry.getValue().getText())
            .append("\n");
    }

    report.append("\nLuu y: Nguyen nhan tren duoc xac dinh tu cac quy tac ");
    report.append("phan tich dac trung, khong phai loi giai thich tu mo hinh AI.");

	noiDungBaoCao = report.toString();
    JTextArea area = new JTextArea(report.toString());
    area.setEditable(false);
    area.setFont(new Font("Monospaced", Font.PLAIN, 13));
    area.setLineWrap(true);
    area.setWrapStyleWord(true);
    area.setCaretPosition(0);

    JScrollPane scroll = new JScrollPane(area);
    scroll.setPreferredSize(new Dimension(650, 500));

    JOptionPane.showMessageDialog(
        this,
        scroll,
        "BAO CAO RUI RO WI-FI",
        JOptionPane.INFORMATION_MESSAGE
    );
});



        resetButton.addActionListener(e -> {
            for (JTextField field : fields.values()) {
                field.setText("0");
            }

            riskLabel.setText("CHUA DU DOAN");
            riskLabel.setForeground(Color.BLACK);
            noteLabel.setText("Nhap thong tin va nhan DU DOAN RUI RO.");
        });

        JPanel buttons = new JPanel(new FlowLayout());
	buttons.setOpaque(false);
	buttons.add(predictButton);
	buttons.add(reportButton);
	buttons.add(historyButton);
	buttons.add(pdfButton);
	buttons.add(resetButton);

        JPanel center = new JPanel(new BorderLayout(10, 10));
        center.setOpaque(false);
        center.add(info, BorderLayout.NORTH);
        center.add(new JScrollPane(inputPanel), BorderLayout.CENTER);

        JPanel bottom = new JPanel(new BorderLayout(10, 10));
        bottom.setOpaque(false);
        bottom.add(resultPanel, BorderLayout.CENTER);
        bottom.add(buttons, BorderLayout.SOUTH);

        main.add(header, BorderLayout.NORTH);
        main.add(center, BorderLayout.CENTER);
        main.add(bottom, BorderLayout.SOUTH);

        add(main);
    }

    private void addField(
        JPanel panel, String label, String value, String key
    ) {
        panel.add(new JLabel(label));

        JTextField field = new JTextField(value);
        fields.put(key, field);

        panel.add(field);
    }

   
private String createJson() {
    StringBuilder json = new StringBuilder("{");

    for (Map.Entry<String, JTextField> entry : fields.entrySet()) {
        String key = entry.getKey();
        String value = entry.getValue().getText().trim();

        double number = Double.parseDouble(value);

        json.append("\"").append(key).append("\":");

        if (key.equals("cuong_do_dbm")) {
            json.append(number);
        } else {
            if (number != Math.floor(number)) {
                throw new IllegalArgumentException(
                    key + " phai la so nguyen."
                );
            }

            if (!key.equals("kenh") && !key.equals("so_beacon")
                    && number != 0 && number != 1) {
                throw new IllegalArgumentException(
                    key + " chi duoc nhap 0 hoac 1."
                );
            }

            json.append((long) number);
        }

        json.append(",");
    }

    if (!fields.isEmpty()) {
        json.deleteCharAt(json.length() - 1);
    }

    json.append("}");
    return json.toString();
}


   
private String callPython(String json) throws Exception {

    File folder = new File(System.getProperty("user.dir"));
    File script = new File(folder, "du_doan.py");

    if (!script.exists()) {
        throw new Exception("Khong tim thay file du_doan.py");
    }

    // Ma hoa JSON thanh Base64
    String encoded = Base64.getEncoder().encodeToString(
        json.getBytes(StandardCharsets.UTF_8)
    );

    ProcessBuilder builder = new ProcessBuilder(
        "python",
        script.getAbsolutePath(),
        encoded
    );

    builder.directory(folder);
    builder.redirectErrorStream(true);

    Process process = builder.start();

    String output;

    try (BufferedReader reader = new BufferedReader(
        new InputStreamReader(process.getInputStream()))) {

        StringBuilder text = new StringBuilder();
        String line;

        while ((line = reader.readLine()) != null) {
            text.append(line).append("\n");
        }

        output = text.toString().trim();
    }

    int exitCode = process.waitFor();

    if (exitCode != 0) {
        throw new Exception(output);
    }

    if (!output.equals("cao")
            && !output.equals("thap")
            && !output.equals("trung_binh")) {
        throw new Exception("Ket qua Python khong hop le: " + output);
    }

    return output;
}

private void savePrediction(
    String json,
    String result,
    String ssid,
    String bssid
) throws Exception {

    String data = "{"
        + "\"predicted_label\":\"" + result + "\","
        + "\"ssid\":\"" + ssid + "\","
        + "\"bssid\":\"" + bssid + "\","
        + "\"features\":" + json
        + "}";

    String encoded = Base64.getEncoder().encodeToString(
        data.getBytes(StandardCharsets.UTF_8)
    );

    ProcessBuilder builder = new ProcessBuilder(
        "python",
        "luu_du_doan.py",
        encoded
    );

    builder.directory(new File(System.getProperty("user.dir")));
    builder.redirectErrorStream(true);

    Process process = builder.start();

    String output;
    try (BufferedReader reader = new BufferedReader(
        new InputStreamReader(process.getInputStream()))) {

        StringBuilder text = new StringBuilder();
        String line;

        while ((line = reader.readLine()) != null) {
            text.append(line);
        }

        output = text.toString().trim();
    }

    int exitCode = process.waitFor();

    if (exitCode != 0) {
        throw new Exception("Loi luu SQLite: " + output);
    }

    System.out.println("DA LUU DU DOAN ID: " + output);
}


public static void showPredictionHistory() throws Exception {
    ProcessBuilder builder = new ProcessBuilder(
        "python", "doc_lich_su.py"
    );

    builder.directory(new java.io.File(
        System.getProperty("user.dir")
    ));

    builder.redirectErrorStream(true);

    Process process = builder.start();

    java.io.BufferedReader reader =
        new java.io.BufferedReader(
            new java.io.InputStreamReader(process.getInputStream())
        );

    StringBuilder result = new StringBuilder();
    String line;

    while ((line = reader.readLine()) != null) {
        result.append(line).append("\n");
    }

    process.waitFor();

    javax.swing.JTextArea area =
        new javax.swing.JTextArea(result.toString(), 15, 45);

    area.setEditable(false);

    javax.swing.JOptionPane.showMessageDialog(
        null,
        new javax.swing.JScrollPane(area),
        "LICH SU DU DOAN",
        javax.swing.JOptionPane.INFORMATION_MESSAGE
    );
}
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            new Main().setVisible(true);
        });
    }
}
