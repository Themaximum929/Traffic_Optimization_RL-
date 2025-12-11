package com.federated.traffic;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.os.Build;
import android.os.Bundle;
import android.widget.TextView;
import android.widget.Button;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.NotificationCompat;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import android.os.Handler;

public class MainActivity extends AppCompatActivity {
    
    private static final String SERVER_URL = "http://192.168.1.100:5000";  // Your server IP
    private static final String CHANNEL_ID = "traffic_alerts";
    
    private TextView statusText;
    private TextView trafficText;
    private TextView predictionText;
    private Button refreshButton;
    
    private Handler handler = new Handler();
    private Runnable updateRunnable;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        // Initialize views
        statusText = findViewById(R.id.statusText);
        trafficText = findViewById(R.id.trafficText);
        predictionText = findViewById(R.id.predictionText);
        refreshButton = findViewById(R.id.refreshButton);
        
        // Create notification channel
        createNotificationChannel();
        
        // Set up refresh button
        refreshButton.setOnClickListener(v -> fetchTrafficData());
        
        // Auto-refresh every 30 seconds
        updateRunnable = new Runnable() {
            @Override
            public void run() {
                fetchTrafficData();
                handler.postDelayed(this, 30000);
            }
        };
        handler.post(updateRunnable);
        
        // Initial fetch
        fetchTrafficData();
    }
    
    private void fetchTrafficData() {
        new Thread(() -> {
            try {
                // Fetch traffic status from FL server
                URL url = new URL(SERVER_URL + "/traffic/status");
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod("GET");
                conn.setConnectTimeout(5000);
                
                BufferedReader reader = new BufferedReader(
                    new InputStreamReader(conn.getInputStream()));
                StringBuilder response = new StringBuilder();
                String line;
                while ((line = reader.readLine()) != null) {
                    response.append(line);
                }
                reader.close();
                
                // Parse JSON response
                JSONObject data = new JSONObject(response.toString());
                String status = data.getString("status");
                double avgSpeed = data.getDouble("avg_speed");
                int vehicles = data.getInt("vehicle_count");
                String prediction = data.getString("prediction");
                boolean alert = data.getBoolean("alert");
                
                // Update UI
                runOnUiThread(() -> {
                    statusText.setText("Status: " + status);
                    trafficText.setText(String.format(
                        "Speed: %.1f km/h\nVehicles: %d", avgSpeed, vehicles));
                    predictionText.setText("Prediction: " + prediction);
                    
                    // Show notification if alert
                    if (alert) {
                        showNotification("Traffic Alert", 
                            "Heavy congestion detected! Avg speed: " + avgSpeed + " km/h");
                    }
                });
                
            } catch (Exception e) {
                e.printStackTrace();
                runOnUiThread(() -> 
                    statusText.setText("Error: " + e.getMessage()));
            }
        }).start();
    }
    
    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            CharSequence name = "Traffic Alerts";
            String description = "Federated learning traffic notifications";
            int importance = NotificationManager.IMPORTANCE_HIGH;
            
            NotificationChannel channel = new NotificationChannel(
                CHANNEL_ID, name, importance);
            channel.setDescription(description);
            
            NotificationManager notificationManager = 
                getSystemService(NotificationManager.class);
            notificationManager.createNotificationChannel(channel);
        }
    }
    
    private void showNotification(String title, String message) {
        NotificationCompat.Builder builder = new NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle(title)
            .setContentText(message)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true);
        
        NotificationManager notificationManager = 
            (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        notificationManager.notify(1, builder.build());
    }
    
    @Override
    protected void onDestroy() {
        super.onDestroy();
        handler.removeCallbacks(updateRunnable);
    }
}
