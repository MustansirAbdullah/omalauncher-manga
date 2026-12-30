package local.here;
import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;

/** Asks for the location, first while in use and then all the time; once allowed it only sends the place and closes again. */
public class Main extends Activity {
  static final String FINE = Manifest.permission.ACCESS_FINE_LOCATION, COARSE = Manifest.permission.ACCESS_COARSE_LOCATION, BACK = Manifest.permission.ACCESS_BACKGROUND_LOCATION;
  boolean has(String p) { return checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED; }
  @Override protected void onCreate(Bundle b) { super.onCreate(b); if (b == null) next(0); }
  void next(int asked) {
    if (!has(FINE) && !has(COARSE)) { if (asked == 0) requestPermissions(new String[] {FINE, COARSE}, 1); else finish(); }
    else if (!has(BACK) && asked < 2) requestPermissions(new String[] {BACK}, 2);
    else { Job.plan(this); Place.now(getApplicationContext(), null); finish(); overridePendingTransition(0, 0); }
  }
  @Override public void onRequestPermissionsResult(int r, String[] p, int[] g) { next(r); }
}
