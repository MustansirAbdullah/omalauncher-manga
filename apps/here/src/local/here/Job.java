package local.here;
import android.app.job.*;
import android.content.ComponentName;
import android.content.Context;

/** Once an hour, when Android lets it: one place, one hand-over, gone. */
public class Job extends JobService {
  static void plan(Context c) {
    JobScheduler s = c.getSystemService(JobScheduler.class);
    if (s.getPendingJob(1) == null) s.schedule(new JobInfo.Builder(1, new ComponentName(c, Job.class)).setPeriodic(60 * 60000L).setPersisted(true).build());
  }
  @Override public boolean onStartJob(JobParameters p) { Place.now(this, () -> jobFinished(p, false)); return true; }
  @Override public boolean onStopJob(JobParameters p) { return false; }
}
