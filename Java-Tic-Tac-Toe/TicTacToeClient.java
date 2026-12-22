import javax.swing.*;
import java.awt.*;
import java.io.IOException;
import java.io.PrintWriter;
import java.net.Socket;
import java.util.Scanner;

public class TicTacToeClient {

    public static void main(String[] args) {
        SwingUtilities.invokeLater(ClientFrame::new);
    }
}

class TicTacToeClientLogic {
    private PrintWriter serverOut;
    private Scanner serverIn;
    private ClientFrame clientFrame;

    public TicTacToeClientLogic(ClientFrame clientFrame) {
        this.clientFrame = clientFrame;
        setupNetworking();
        startGame();
    }

    private void setupNetworking() {
        try (Socket socket = new Socket("localhost", TicTacToeServer.SERVER_PORT)) {
            serverOut = new PrintWriter(socket.getOutputStream(), true);
            serverIn = new Scanner(socket.getInputStream());

            // Receive player information from the server
            String playerInfo = serverIn.nextLine();
            clientFrame.updateMessage(playerInfo);
        } catch (IOException e) {
            handleException(e, "Error setting up client networking.");
        }
    }

    private void startGame() {
        SwingWorker<Void, Void> gameWorker = new SwingWorker<>() {
            @Override
            protected Void doInBackground() {
                while (true) {
                    performGameTurn();
                }
            }
        };

        gameWorker.execute();
    }

    private void performGameTurn() {
        // Wait for the server to respond
        String serverResponse = serverIn.nextLine();
        if ("Your move".equals(serverResponse)) {
            clientFrame.setYourTurn(true);
        } else if (serverResponse.startsWith("Wait for opponent")) {
            clientFrame.setYourTurn(false);
        } else if ("Game Over".equals(serverResponse)) {
            endGame();
        } else {
            // Handle opponent's move
            clientFrame.handleOpponentMove(serverResponse);
            clientFrame.setYourTurn(true);
        }
    }

    public void sendMove(int move) {
        serverOut.println(move);
    }

    private void endGame() {
        closeResources();
        // Additional actions after the game ends
        // ...
    }

    private void closeResources() {
        serverOut.close();
        serverIn.close();
    }

    private void handleException(Exception e, String message) {
        e.printStackTrace();  // For simplicity, print the stack trace to console
        JOptionPane.showMessageDialog(null, message + "\n" + e.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
    }
}

class ClientFrame extends JFrame {
    private JLabel messageLabel;
    private JButton[][] gridButtons;
    private TicTacToeClientLogic clientLogic;

    public ClientFrame() {
        super("Tic Tac Toe Client");
        initializeUI();
        clientLogic = new TicTacToeClientLogic(this);
    }

    private void initializeUI() {
        this.setSize(300, 350);
        this.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);

        JPanel contentPane = new JPanel();
        contentPane.setLayout(new BorderLayout());

        messageLabel = new JLabel("");
        messageLabel.setHorizontalAlignment(JLabel.CENTER);
        contentPane.add(messageLabel, BorderLayout.NORTH);

        JPanel gridPanel = new JPanel();
        gridPanel.setLayout(new GridLayout(3, 3));

        gridButtons = new JButton[3][3];
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                gridButtons[i][j] = new JButton("");
                gridButtons[i][j].setFont(new Font("Arial", Font.BOLD, 40));
                int finalI = i;
                int finalJ = j;
                gridButtons[i][j].addActionListener(e -> makeMove(finalI, finalJ));
                gridPanel.add(gridButtons[i][j]);
            }
        }

        contentPane.add(gridPanel, BorderLayout.CENTER);

        this.setContentPane(contentPane);
        this.setVisible(true);
    }

    public void updateMessage(String message) {
        SwingUtilities.invokeLater(() -> messageLabel.setText(message));
    }

    public void setYourTurn(boolean yourTurn) {
        enableGridButtons(yourTurn);
    }

    public void handleOpponentMove(String move) {
        // Handle opponent's move
        // Assuming the opponent's move is already handled elsewhere
    }

    private void makeMove(int i, int j) {
        // Handle making a move
        // Assuming the move is already handled elsewhere
    }

    public void handleGameEnd(String message) {
        updateMessage(message);
        disableGridButtons();
    }

    private void enableGridButtons(boolean enable) {
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                gridButtons[i][j].setEnabled(enable);
            }
        }
    }

    private void disableGridButtons() {
        enableGridButtons(false);
    }
}
