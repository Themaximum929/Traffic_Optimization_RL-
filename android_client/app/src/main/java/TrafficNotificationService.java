package com.traffic.federated;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.IBinder;
import androidx.core.app.NotificationCompat;
import java.io.*;
import java.net.*;

public class TrafficNotificationService extends Service {
    private static final String CHANNEL_ID = "TrafficAlerts";
    private static final String SERVER_URL = "http://YOUR_SERVER_IP:5000/alerts";
    
    @Override
    public void onCreate() {
        super.onCreate();
        createNotificationChannel();
        startPolling();
    }
    
    private void createNotificationChannel() {
        NotificationChannel channel = new NotificationChannel(
            CHANNEL_ID, "Traffic Alerts", NotificationManager.IMPORTANCE_HIGH);
        NotificationManager manager = getSystemService(NotificationManager.class);
        manager.createNotificationChannel(channel);
    }
    
    private void startPolling() {
        new Thread(() -> {
            while (true) {
                try {
                    URL url = new URL(SERVER_URL);
                    HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                    conn.setRequestMethod("GET");
                    
                    if (conn.getResponseCode() == 200) {
                        BufferedReader reader = new BufferedReader(
                            new InputStreamReader(conn.getInputStream()));
                        String alert = reader.readLine();
                        
                        if (alert != null && !alert.isEmpty()) {
                            showNotification("Traffic Alert", alert);
                        }
                    }
                    
                    Thread.sleep(30000);
                } catch (Exception e) {
                    e.printStackTrace();
                }
            }
        }).start();
    }
    
    private void showNotification(String title, String message) {
        NotificationCompat.Builder builder = new NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(title)
            .setContentText(message)
            .setPriority(NotificationCompat.PRIORITY_HIGH);
        
        NotificationManager manager = getSystemService(NotificationManager.class);
        manager.notify(1, builder.build());
    }
    
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
