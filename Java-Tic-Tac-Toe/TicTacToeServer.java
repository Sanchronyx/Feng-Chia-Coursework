import javax.swing.*;
import java.awt.*;
import java.io.IOException;
import java.io.PrintWriter;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.Scanner;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class TicTacToeServer {

    public static final int SERVER_PORT = 12345;

    public static void main(String[] args) {
        SwingUtilities.invokeLater(ServerFrame::getInstance);
        new TicTacToeServerLogic().startServer();
    }
}

class TicTacToeServerLogic {
    private char[] board;
    private int currentPlayer;
    private PrintWriter[] playerOuts;
    private Scanner[] playerIns;
    private char[] playerSymbols;
    private ExecutorService executorService;

    public TicTacToeServerLogic() {
        initializeGame();
    }

    public void startServer() {
        executorService = Executors.newFixedThreadPool(2);
        setupNetworking();
        startGame();
    }

    private void initializeGame() {
        board = "         ".toCharArray(); // Blank 3x3 grid
        currentPlayer = 1;

        playerOuts = new PrintWriter[2];
        playerIns = new Scanner[2];
        playerSymbols = new char[]{'X', 'O'};
    }

    private void setupNetworking() {
        try (ServerSocket serverSocket = new ServerSocket(TicTacToeServer.SERVER_PORT)) {
            System.out.println("Server is running. Waiting for players...");

            for (int i = 0; i < 2; i++) {
                Socket playerSocket = serverSocket.accept();
                System.out.println("Player " + (i + 1) + " connected.");

                playerOuts[i] = new PrintWriter(playerSocket.getOutputStream(), true);
                playerIns[i] = new Scanner(playerSocket.getInputStream());

                // Send player symbol to the respective player
                playerOuts[i].println("You are player " + (i + 1) + ". Your symbol is: " + playerSymbols[i]);
            }

            System.out.println("Both players connected. Let the game begin!");
        } catch (IOException e) {
            handleException(e, "Error setting up server networking.");
        }
    }

    private void startGame() {
        while (true) {
            for (int i = 0; i < 2; i++) {
                int finalI = i;
                executorService.submit(() -> performGameTurn(finalI));
            }
        }
    }

    private void performGameTurn(int currentPlayerIndex) {
        synchronized (board) {
            playerOuts[currentPlayerIndex].println("Your move");
            playerOuts[1 - currentPlayerIndex].println("Wait for opponent's move");

            String playerMove = playerIns[currentPlayerIndex].nextLine();
            int move = Integer.parseInt(playerMove);

            if (isValidMove(move) && board[move - 1] == ' ') {
                updateBoardAndCheckResult(move);
            } else {
                handleInvalidMove(currentPlayerIndex);
            }
        }
    }

    private void updateBoardAndCheckResult(int move) {
        synchronized (board) {
            board[move - 1] = currentPlayer == 1 ? 'X' : 'O';
            currentPlayer = 3 - currentPlayer;

            if (isWinner('X')) {
                notifyWinner("Player 1");
                endGame();
            } else if (isWinner('O')) {
                notifyWinner("Player 2");
                endGame();
            } else if (isBoardFull()) {
                notifyTie();
                endGame();
            }

            // Additional actions after each move
            ServerFrame.getInstance().setBoard(board);
        }
    }

    private void endGame() {
        for (PrintWriter playerOut : playerOuts) {
            playerOut.println("Game Over");
        }
        closeSockets();
        executorService.shutdownNow();
        // Additional actions after the game ends
        // ...
    }

    private void closeSockets() {
        for (PrintWriter playerOut : playerOuts) {
            playerOut.close();
        }
        for (Scanner playerIn : playerIns) {
            playerIn.close();
        }
    }

    private void handleInvalidMove(int currentPlayerIndex) {
        playerOuts[currentPlayerIndex].println("Invalid move. Try again.");
    }

    private void handleException(Exception e, String message) {
        e.printStackTrace();
        JOptionPane.showMessageDialog(null, message + "\n" + e.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
    }

    private boolean isValidMove(int move) {
        return move >= 1 && move <= 9 && board[move - 1] == ' ';
    }

    private boolean isWinner(char player) {
        // Check rows, columns, and diagonals
        return (board[0] == player && board[1] == player && board[2] == player) ||
                (board[3] == player && board[4] == player && board[5] == player) ||
                (board[6] == player && board[7] == player && board[8] == player) ||
                (board[0] == player && board[3] == player && board[6] == player) ||
                (board[1] == player && board[4] == player && board[7] == player) ||
                (board[2] == player && board[5] == player && board[8] == player) ||
                (board[0] == player && board[4] == player && board[8] == player) ||
                (board[2] == player && board[4] == player && board[6] == player);
    }

    private boolean isBoardFull() {
        for (char cell : board) {
            if (cell == ' ') {
                return false;
            }
        }
        return true;
    }

    private void notifyWinner(String winner) {
        playerOuts[0].println("Winner: " + winner);
        playerOuts[1].println("Winner: " + winner);
    }

    private void notifyTie() {
        playerOuts[0].println("It's a tie!");
        playerOuts[1].println("It's a tie!");
    }
}