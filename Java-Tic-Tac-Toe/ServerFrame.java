import javax.swing.*;
import java.awt.*;

public class ServerFrame extends JFrame {

    private static ServerFrame instance;

    private JLabel messageLabel;
    private JButton[][] gridButtons;

    private ServerFrame() {
        super("Tic Tac Toe Server");
        initializeUI();
    }

    public static synchronized ServerFrame getInstance() {
        if (instance == null) {
            instance = new ServerFrame();
        }
        return instance;
    }

    private void initializeUI() {
        this.setSize(300, 350);
        this.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);

        JPanel contentPane = new JPanel();
        contentPane.setLayout(new BorderLayout());

        messageLabel = new JLabel("Server is running.");
        messageLabel.setHorizontalAlignment(JLabel.CENTER);
        contentPane.add(messageLabel, BorderLayout.NORTH);

        JPanel gridPanel = new JPanel();
        gridPanel.setLayout(new GridLayout(3, 3));

        gridButtons = new JButton[3][3];
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                gridButtons[i][j] = new JButton("");
                gridButtons[i][j].setFont(new Font("Arial", Font.BOLD, 40));
                gridPanel.add(gridButtons[i][j]);
            }
        }

        contentPane.add(gridPanel, BorderLayout.CENTER);

        this.setContentPane(contentPane);
        this.setVisible(true);
    }

    public void setBoard(char[] updatedBoard) {
        SwingUtilities.invokeLater(() -> {
            int index = 0;
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    gridButtons[i][j].setText(String.valueOf(updatedBoard[index++]));
                }
            }
        });
    }
}