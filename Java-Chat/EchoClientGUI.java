// EchoClientGUI.java
import javax.swing.*;
import java.awt.*;
import java.io.*;
import java.net.InetSocketAddress;
import java.net.Socket;

public class EchoClientGUI extends JFrame {

    private static final String ADDRESS = "127.0.0.1"; // Server IP
    private static final int PORT = 12346; // Server Port

    private JTextArea textArea;
    private JTextField textField;
    private Socket client;
    private PrintWriter writer;

    public EchoClientGUI() {
        super("Echo Client");

        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(400, 300);
        setLocationRelativeTo(null);

        textArea = new JTextArea();
        textArea.setEditable(false);

        textField = new JTextField();
        textField.addActionListener(e -> sendMessage());

        JButton sendButton = new JButton("Send");
        sendButton.addActionListener(e -> sendMessage());

        JPanel panel = new JPanel();
        panel.setLayout(new BorderLayout());
        panel.add(textField, BorderLayout.CENTER);
        panel.add(sendButton, BorderLayout.EAST);

        add(textArea, BorderLayout.CENTER);
        add(panel, BorderLayout.SOUTH);

        setVisible(true);
        connectToServer();
    }

    private void connectToServer() {
        try {
            client = new Socket();
            client.connect(new InetSocketAddress(ADDRESS, PORT));

            OutputStream out = client.getOutputStream();
            writer = new PrintWriter(out, true);

            new Thread(() -> {
                try {
                    BufferedReader reader = new BufferedReader(new InputStreamReader(client.getInputStream()));
                    String serverResponse;
                    while ((serverResponse = reader.readLine()) != null) {
                        updateTextArea("Server echoed: " + serverResponse);
                    }
                } catch (IOException e) {
                    System.out.println(e);
                }
            }).start();
        } catch (IOException e) {
            System.out.println(e);
        }
    }

    private void sendMessage() {
        String message = textField.getText();
        if (!message.isEmpty()) {
            updateTextArea("You: " + message);
            if (client != null && !client.isClosed()) {
                writer.println(message);
            } else {
                updateTextArea("Error: Not connected to the server");
            }
            textField.setText("");
        }
    }

    private void updateTextArea(String message) {
        SwingUtilities.invokeLater(() -> textArea.append(message + "\n"));
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(EchoClientGUI::new);
    }
}
