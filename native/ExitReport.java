// SPDX-License-Identifier: GPL-2.0-or-later
package org.blender.blender;

import android.app.Activity;
import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.os.Environment;
import android.widget.Toast;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;

public final class ExitReport {
    private static String category(int reason) {
        switch (reason) {
            case ApplicationExitInfo.REASON_LOW_MEMORY: return "LOW_MEMORY";
            case ApplicationExitInfo.REASON_CRASH_NATIVE: return "NATIVE_CRASH";
            case ApplicationExitInfo.REASON_CRASH: return "JAVA_CRASH";
            case ApplicationExitInfo.REASON_ANR: return "ANR";
            case ApplicationExitInfo.REASON_SIGNALED: return "SIGNAL";
            case ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE: return "RESOURCE_LIMIT";
            default: return "OTHER";
        }
    }

    // Called once on API 30+, before Blender enters native startup. No scene data.
    public static void show(Activity activity) {
        try {
            ActivityManager manager = activity.getSystemService(ActivityManager.class);
            List<ApplicationExitInfo> exits = manager.getHistoricalProcessExitReasons(
                activity.getPackageName(), 0, 5);
            if (exits.isEmpty()) return;
            StringBuilder report = new StringBuilder("Lite 42 - newest first\n");
            for (ApplicationExitInfo e : exits) {
                report.append(e.getTimestamp()).append(" ").append(category(e.getReason()))
                    .append(" reason=").append(e.getReason()).append(" status=").append(e.getStatus())
                    .append(" rssKiB=").append(e.getRss()).append(" pssKiB=").append(e.getPss()).append('\n');
            }
            ApplicationExitInfo last = exits.get(0);
            String cause = category(last.getReason());
            if (!cause.equals("OTHER")) {
                Toast.makeText(activity, "Lite 42: " + cause + " / " + last.getStatus(),
                               Toast.LENGTH_LONG).show();
            }
            if (Environment.isExternalStorageManager()) {
                File dir = new File(Environment.getExternalStoragePublicDirectory(
                    Environment.DIRECTORY_DOWNLOADS), "Blender");
                if (dir.isDirectory() || dir.mkdirs()) {
                    try (FileOutputStream stream = new FileOutputStream(new File(dir, "Lite42-exit.txt"))) {
                        stream.write(report.toString().getBytes(StandardCharsets.UTF_8));
                    }
                }
            }
        } catch (Exception ignored) {
            // Failure to retrieve optional diagnostics must never prevent startup.
        }
    }
}
