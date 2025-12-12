package com.federated.traffic;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Bundle;
import android.widget.TextView;
import android.widget.Button;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.NotificationCompat;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import android.os.Handler;
import java.util.UUID;

public class MainActivity extends AppCompatActivity {
    
    private static final String SERVER_URL = "http://10.0.2.2:8888";
    private static final String CHANNEL_ID = "traffic_alerts";
    private static final String PREFS_NAME = "TunnelPrefs";
    
    private TextView chtCurrentText, chtFutureText, chtTrendText, chtChartText;
    private TextView whtCurrentText, whtFutureText, whtTrendText, whtChartText;
    private TextView ehtCurrentText, ehtFutureText, ehtTrendText, ehtChartText;
    private TextView recommendNowText, recommend30Text, personalizedText;
    private Button refreshButton, recordTripButton;
    
    private Handler handler = new Handler();
    private Runnable updateRunnable;
    private String userId;
    private String lastSelectedTunnel = null;
    private long tripStartTime = 0;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        // Get or create user ID
        SharedPreferences prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);
        userId = prefs.getString("user_id", null);
        if (userId == null) {
            userId = UUID.randomUUID().toString();
            prefs.edit().putString("user_id", userId).apply();
        }
        
        // Initialize views
        chtCurrentText = findViewById(R.id.chtCurrent);
        chtFutureText = findViewById(R.id.chtFuture);
        chtTrendText = findViewById(R.id.chtTrend);
        chtChartText = findViewById(R.id.chtChart);
        
        whtCurrentText = findViewById(R.id.whtCurrent);
        whtFutureText = findViewById(R.id.whtFuture);
        whtTrendText = findViewById(R.id.whtTrend);
        whtChartText = findViewById(R.id.whtChart);
        
        ehtCurrentText = findViewById(R.id.ehtCurrent);
        ehtFutureText = findViewById(R.id.ehtFuture);
        ehtTrendText = findViewById(R.id.ehtTrend);
        ehtChartText = findViewById(R.id.ehtChart);
        
        recommendNowText = findViewById(R.id.recommendNow);
        recommend30Text = findViewById(R.id.recommend30);
        personalizedText = findViewById(R.id.personalized);
        
        refreshButton = findViewById(R.id.refreshButton);
        recordTripButton = findViewById(R.id.recordTripButton);
        
        createNotificationChannel();
        
        refreshButton.setOnClickListener(v -> fetchTrafficData());
        recordTripButton.setOnClickListener(v -> recordTrip());
        
        // Auto-refresh every 30 seconds
        updateRunnable = new Runnable() {
            @Override
            public void run() {
                fetchTrafficData();
                handler.postDelayed(this, 30000);
            }
        };
        handler.post(updateRunnable);
        
        fetchTrafficData();
    }
    
    private void fetchTrafficData() {
        new Thread(() -> {
            try {
                URL url = new URL(SERVER_URL + "/traffic/status?user_id=" + userId);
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
                
                JSONObject data = new JSONObject(response.toString());
                JSONObject tunnels = data.getJSONObject("tunnels");
                
                JSONObject cht = tunnels.getJSONObject("CHT");
                JSONObject wht = tunnels.getJSONObject("WHT");
                JSONObject eht = tunnels.getJSONObject("EHT");
                
                String recommendNow = data.getString("recommended_now");
                String recommend30 = data.getString("recommended_30min");
                String personalized = data.getString("personalized_recommendation");
                String prediction = data.getString("prediction");
                boolean alert = data.getBoolean("alert");
                
                runOnUiThread(() -> {
                    // CHT
                    double chtNow = cht.optDouble("current_speed");
                    double cht15 = cht.optDouble("predicted_15min");
                    double cht30 = cht.optDouble("predicted_30min");
                    chtCurrentText.setText(String.format("Now: %.1f km/h", chtNow));
                    chtFutureText.setText(String.format("+30min: %.1f km/h", cht30));
                    chtTrendText.setText(getTrendEmoji(cht.optString("trend")) + " " + cht.optString("status"));
                    updateTrendColor(chtTrendText, cht.optString("trend"));
                    chtChartText.setText(createSpeedChart(chtNow, cht15, cht30));
                    
                    // WHT
                    double whtNow = wht.optDouble("current_speed");
                    double wht15 = wht.optDouble("predicted_15min");
                    double wht30 = wht.optDouble("predicted_30min");
                    whtCurrentText.setText(String.format("Now: %.1f km/h", whtNow));
                    whtFutureText.setText(String.format("+30min: %.1f km/h", wht30));
                    whtTrendText.setText(getTrendEmoji(wht.optString("trend")) + " " + wht.optString("status"));
                    updateTrendColor(whtTrendText, wht.optString("trend"));
                    whtChartText.setText(createSpeedChart(whtNow, wht15, wht30));
                    
                    // EHT
                    double ehtNow = eht.optDouble("current_speed");
                    double eht15 = eht.optDouble("predicted_15min");
                    double eht30 = eht.optDouble("predicted_30min");
                    ehtCurrentText.setText(String.format("Now: %.1f km/h", ehtNow));
                    ehtFutureText.setText(String.format("+30min: %.1f km/h", eht30));
                    ehtTrendText.setText(getTrendEmoji(eht.optString("trend")) + " " + eht.optString("status"));
                    updateTrendColor(ehtTrendText, eht.optString("trend"));
                    ehtChartText.setText(createSpeedChart(ehtNow, eht15, eht30));
                    
                    // Recommendations
                    recommendNowText.setText("🚗 Best Now: " + recommendNow);
                    recommend30Text.setText("⏰ Best in 30min: " + recommend30);
                    personalizedText.setText("⭐ For You: " + personalized);
                    
                    lastSelectedTunnel = personalized;
                    
                    if (alert) {
                        showNotification("Traffic Alert", data.optString("alert_message"));
                    }
                });
                
            } catch (Exception e) {
                e.printStackTrace();
                String errorMsg = e.getMessage();
                if (errorMsg == null || errorMsg.contains("Connection refused") || errorMsg.contains("Failed to connect")) {
                    errorMsg = "Server not running. Start: python federated_learning/server/fl_server.py";
                }
                String finalError = errorMsg;
                runOnUiThread(() -> {
                    recommendNowText.setText("❌ " + finalError);
                    chtCurrentText.setText("Waiting for server...");
                    whtCurrentText.setText("Waiting for server...");
                    ehtCurrentText.setText("Waiting for server...");
                });
            }
        }).start();
    }
    
    private void recordTrip() {
        if (tripStartTime == 0) {
            // Start trip
            tripStartTime = System.currentTimeMillis();
            recordTripButton.setText("End Trip");
            showNotification("Trip Started", "Recording your journey on " + lastSelectedTunnel);
        } else {
            // End trip and send personalization data
            long duration = (System.currentTimeMillis() - tripStartTime) / 1000; // seconds
            sendPersonalizationData(lastSelectedTunnel, duration);
            tripStartTime = 0;
            recordTripButton.setText("Record Trip");
        }
    }
    
    private void sendPersonalizationData(String tunnel, long actualTime) {
        new Thread(() -> {
            try {
                URL url = new URL(SERVER_URL + "/traffic/personalize");
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod("POST");
                conn.setRequestProperty("Content-Type", "application/json");
                conn.setDoOutput(true);
                
                JSONObject data = new JSONObject();
                data.put("user_id", userId);
                data.put("tunnel", tunnel);
                data.put("predicted_time", 300); // 5 min estimate
                data.put("actual_time", actualTime);
                
                OutputStream os = conn.getOutputStream();
                os.write(data.toString().getBytes());
                os.flush();
                os.close();
                
                int responseCode = conn.getResponseCode();
                runOnUiThread(() -> {
                    if (responseCode == 200) {
                        showNotification("Trip Recorded", "Your experience helps improve predictions!");
                    }
                });
                
            } catch (Exception e) {
                e.printStackTrace();
            }
        }).start();
    }
    
    private String getTrendEmoji(String trend) {
        switch (trend) {
            case "declining": return "📉";
            case "improving": return "📈";
            default: return "➡️";
        }
    }
    
    private void updateTrendColor(TextView textView, String trend) {
        if (trend.equals("declining")) {
            textView.setTextColor(0xFFE53935); // Red
        } else if (trend.equals("improving")) {
            textView.setTextColor(0xFF43A047); // Green
        } else {
            textView.setTextColor(0xFFFB8C00); // Orange
        }
    }
    
    private String createSpeedChart(double now, double min15, double min30) {
        int maxSpeed = 70;
        int barWidth = 20;
        
        int nowBars = (int)((now / maxSpeed) * barWidth);
        int min15Bars = (int)((min15 / maxSpeed) * barWidth);
        int min30Bars = (int)((min30 / maxSpeed) * barWidth);
        
        String nowBar = "█".repeat(Math.max(0, nowBars));
        String min15Bar = "█".repeat(Math.max(0, min15Bars));
        String min30Bar = "█".repeat(Math.max(0, min30Bars));
        
        return String.format("Now   %s %.0f\n+15m  %s %.0f\n+30m  %s %.0f",
            nowBar, now, min15Bar, min15, min30Bar, min30);
    }
    
    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                CHANNEL_ID, "Traffic Alerts", NotificationManager.IMPORTANCE_HIGH);
            NotificationManager notificationManager = 
                getSystemService(NotificationManager.class);
            notificationManager.createNotificationChannel(channel);
        }
    }
    
    private void showNotification(String title, String message) {
        NotificationCompat.Builder builder = new NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(title)
            .setContentText(message)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true);
        
        NotificationManager notificationManager = 
            (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        notificationManager.notify((int) System.currentTimeMillis(), builder.build());
    }
    
    @Override
    protected void onDestroy() {
        super.onDestroy();
        handler.removeCallbacks(updateRunnable);
    }
}
