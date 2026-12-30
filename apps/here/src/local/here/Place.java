package local.here;
import android.content.Context;
import android.location.*;
import android.os.CancellationSignal;
import android.util.Log;
import java.io.OutputStream;
import java.net.*;
import java.util.concurrent.*;

/**
 * Where the phone is, sent to the launcher's Linux on 127.0.0.1 and nowhere else. A place another app found in the last
 * 20 minutes will do. If there is none it asks for a cheap one, then once for GPS, ten seconds each, and else leaves it.
 */
class Place {
  static final int PORT = 47391;
  static void now(Context c, Runnable done) {
    new Thread(() -> {
      try {
        LocationManager m = c.getSystemService(LocationManager.class); Location l = known(m);
        if (l == null) l = ask(m, LocationManager.FUSED_PROVIDER, LocationRequest.QUALITY_BALANCED_POWER_ACCURACY);
        if (l == null || l.getAccuracy() > 120) { Location g = ask(m, LocationManager.GPS_PROVIDER, LocationRequest.QUALITY_HIGH_ACCURACY); if (g != null) l = g; }
        if (l != null) send(String.format(java.util.Locale.ROOT, "here %.6f %.6f %.0f %d", l.getLatitude(), l.getLongitude(), l.getAccuracy(), l.getTime() / 1000));
      } catch (Throwable t) { Log.w("here", t.getClass().getName()); }
      if (done != null) done.run();
    }).start();
  }
  static Location known(LocationManager m) {
    Location b = null; long now = System.currentTimeMillis();
    for (String p : m.getAllProviders()) {
      Location l; try { l = m.getLastKnownLocation(p); } catch (SecurityException e) { continue; }
      if (l != null && now - l.getTime() < 20 * 60000L && l.getAccuracy() < 100 && (b == null || l.getTime() > b.getTime())) b = l;
    }
    return b;
  }
  static Location ask(LocationManager m, String p, int q) throws Exception {
    if (!m.hasProvider(p) || !m.isProviderEnabled(p)) return null;
    CompletableFuture<Location> f = new CompletableFuture<>(); CancellationSignal s = new CancellationSignal();
    m.getCurrentLocation(p, new LocationRequest.Builder(0).setQuality(q).setDurationMillis(10000).build(), s, Runnable::run, f::complete);
    try { return f.get(11, TimeUnit.SECONDS); } catch (TimeoutException e) { s.cancel(); return null; }
  }
  static void send(String s) throws Exception {
    try (Socket k = new Socket()) {
      k.connect(new InetSocketAddress("127.0.0.1", PORT), 2000); k.setSoTimeout(3000);
      OutputStream o = k.getOutputStream(); o.write((s + "\n").getBytes("UTF-8")); o.flush(); k.getInputStream().read();
    }
  }
}
