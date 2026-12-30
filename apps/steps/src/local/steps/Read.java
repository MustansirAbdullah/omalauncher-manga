package local.steps;
import android.content.Context;
import android.content.SharedPreferences;
import android.health.connect.*;
import android.health.connect.datatypes.*;
import android.os.OutcomeReceiver;
import android.util.Log;
import java.io.OutputStream;
import java.net.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;

/**
 * The last 30 days, sent to the launcher's Linux on 127.0.0.1 as lines ready to draw.
 * A day's total is Samsung Health's. When you walked, how far and how fast is the phone's own log of walks; before that log began a day has only its total.
 */
class Read {
  static final int DAYS = 30, BINS = 48, PTS = 96, PORT = 47391;
  static final String SAMSUNG = "com.sec.android.app.shealth", PHONE = "com.android.healthconnect.phone";

  /** One day: half hours of steps, seconds walked and metres. */
  static class Day { long total; double metres; double[] steps = new double[BINS], secs = new double[BINS]; }

  static void now(Context c, Runnable done) {
    new Thread(() -> {
      try { send(json(c)); } catch (Throwable t) { Log.w("steps", t.toString()); }
      if (done != null) done.run();
    }).start();
  }

  static String json(Context c) throws Exception {
    LocalDate today = LocalDate.now(), first = today.minusDays(DAYS - 1);
    SharedPreferences p = c.getSharedPreferences("days", 0);
    long[] totals = totals(c, first);
    // Days already over are kept as they were read; only the ones since the last run are read again, and always yesterday.
    LocalDate from = LocalDate.parse(p.getString("last", first.toString())).minusDays(1);
    if (from.isBefore(first)) from = first;
    Map<LocalDate, Day> fresh = log(c, from);
    SharedPreferences.Editor e = p.edit();
    for (Map.Entry<LocalDate, Day> x : fresh.entrySet()) e.putString(x.getKey().toString(), pack(x.getValue()));
    for (String k : p.getAll().keySet()) if (k.startsWith("20") && LocalDate.parse(k).isBefore(first)) e.remove(k);
    e.putString("last", today.toString()).apply();

    Day[] d = new Day[DAYS];
    for (int i = 0; i < DAYS; i++) {
      LocalDate t = first.plusDays(i);
      d[i] = fresh.containsKey(t) ? fresh.get(t) : unpack(p.getString(t.toString(), "")); d[i].total = totals[i];
    }
    double mins = LocalTime.now().toSecondOfDay() / 60.0;
    int till = (int) Math.min(PTS - 1, Math.ceil(mins / 15));
    double[][] raw = new double[4][DAYS * PTS]; long[] pace = new long[DAYS], still = new long[DAYS], metres = new long[DAYS], total = new long[DAYS];
    for (int i = 0; i < DAYS; i++) line(d[i], i == DAYS - 1 ? (int) (mins / 30) : -1, raw, i * PTS, i, pace, still, metres, total);
    StringBuilder s = new StringBuilder("{\"day\":\"" + today + "\"");
    add(s, "steps", total); add(s, "metres", metres); add(s, "pace", pace); add(s, "still", still); add(s, "till", new long[] {till});
    String[] n = {"a", "b", "c", "d"};
    for (int k = 0; k < 4; k++) {
      double m = 1e-9; for (double v : raw[k]) m = Math.max(m, v);
      long[] o = new long[raw[k].length]; for (int i = 0; i < o.length; i++) o[i] = Math.round(99 * Math.pow(raw[k][i] / m, 0.8));
      add(s, n[k], o);
    }
    return s.append("}").toString();
  }

  /** Fills one day's four lines (steps, distance, pace, sitting still) and its four numbers. nowBin is -1 for a day that's over. */
  static void line(Day d, int nowBin, double[][] raw, int at, int i, long[] pace, long[] still, long[] metres, long[] total) {
    double sum = 0, secs = 0; for (int b = 0; b < BINS; b++) { sum += d.steps[b]; secs += d.secs[b]; }
    total[i] = d.total; metres[i] = Math.round(d.metres); pace[i] = secs < 30 ? 0 : Math.round(sum / secs * 60);
    double[] st = new double[BINS], pc = new double[BINS], si = new double[BINS];
    int a = -1, z = -1;
    for (int b = 0; b < BINS; b++) {
      st[b] = sum > 0 ? d.steps[b] * d.total / sum : 0;
      pc[b] = d.secs[b] < 20 ? 0 : d.steps[b] / d.secs[b] * 60;
      if (b >= 10 && d.steps[b] > 0) { if (a < 0) a = b; z = b; }
    }
    if (nowBin >= 0 && a >= 0) z = Math.max(z, nowBin);
    int run = 0, best = 0;
    for (int b = a; a >= 0 && b <= z; b++) { run = d.steps[b] > 0 ? 0 : run + 1; best = Math.max(best, run); si[b] = run; }
    still[i] = best * 30;
    double[][] in = {st, st, pc, si}; double[] wide = {0.40, 0.40, 0.45, 0.55}; double far = d.total > 0 ? d.metres / d.total : 0;
    for (int k = 0; k < 4; k++) for (int q = 0; q < PTS; q++) {
      double v = 0;
      for (int b = 0; b < BINS; b++) if (in[k][b] > 0) { double x = ((q + 0.5) / 4 - (b + 0.5) / 2) / wide[k]; if (x > -4 && x < 4) v += in[k][b] * Math.exp(-x * x / 2); }
      raw[k][at + q] = k == 1 ? v * far : v;
    }
  }

  /** Samsung Health's total for each day. */
  static long[] totals(Context c, LocalDate first) throws Exception {
    AggregateRecordsRequest<Long> q = new AggregateRecordsRequest.Builder<Long>(new LocalTimeRangeFilter.Builder().setStartTime(first.atStartOfDay()).setEndTime(LocalDate.now().plusDays(1).atStartOfDay()).build())
      .addAggregationType(StepsRecord.STEPS_COUNT_TOTAL).addDataOriginsFilter(new DataOrigin.Builder().setPackageName(SAMSUNG).build()).build();
    CompletableFuture<List<AggregateRecordsGroupedByPeriodResponse<Long>>> f = new CompletableFuture<>();
    c.getSystemService(HealthConnectManager.class).aggregateGroupByPeriod(q, Period.ofDays(1), Runnable::run, wrap(f));
    long[] out = new long[DAYS];
    for (AggregateRecordsGroupedByPeriodResponse<Long> r : f.get(20, TimeUnit.SECONDS)) {
      int i = (int) Duration.between(first.atStartOfDay(), r.getStartTime()).toDays(); Long x = r.get(StepsRecord.STEPS_COUNT_TOTAL);
      if (x != null && i >= 0 && i < DAYS) out[i] += x;
    }
    return out;
  }

  /** The phone's own walks since a day, in half hours. */
  static Map<LocalDate, Day> log(Context c, LocalDate from) throws Exception {
    Map<LocalDate, Day> m = new HashMap<>();
    for (LocalDate t = from; !t.isAfter(LocalDate.now()); t = t.plusDays(1)) m.put(t, new Day());
    for (StepsRecord r : all(c, StepsRecord.class, from)) {
      Day d = mine(m, r); if (d == null) continue;
      double s = Math.max(1, Duration.between(r.getStartTime(), r.getEndTime()).toMillis() / 1000.0); int b = bin(r);
      d.steps[b] += r.getCount(); if (r.getCount() / s * 60 >= 40) d.secs[b] += s; else d.secs[b] += r.getCount() / 90.0 * 60;
    }
    try { for (DistanceRecord r : all(c, DistanceRecord.class, from)) { Day d = mine(m, r); if (d != null) d.metres += r.getDistance().getInMeters(); } } catch (Exception e) { Log.w("steps", e.toString()); }
    return m;
  }
  static Day mine(Map<LocalDate, Day> m, IntervalRecord r) {
    return r.getMetadata().getDataOrigin().getPackageName().startsWith(PHONE) ? m.get(r.getStartTime().atZone(ZoneId.systemDefault()).toLocalDate()) : null;
  }
  static int bin(IntervalRecord r) { LocalTime t = r.getStartTime().atZone(ZoneId.systemDefault()).toLocalTime(); return t.getHour() * 2 + t.getMinute() / 30; }

  static <T extends android.health.connect.datatypes.Record> List<T> all(Context c, Class<T> k, LocalDate from) throws Exception {
    List<T> out = new ArrayList<>(); long page = -1;
    do {
      ReadRecordsRequestUsingFilters.Builder<T> q = new ReadRecordsRequestUsingFilters.Builder<T>(k)
        .setTimeRangeFilter(new TimeInstantRangeFilter.Builder().setStartTime(from.atStartOfDay(ZoneId.systemDefault()).toInstant()).setEndTime(Instant.now()).build()).setPageSize(2000);
      if (page != -1) q.setPageToken(page); else q.setAscending(true);
      CompletableFuture<ReadRecordsResponse<T>> f = new CompletableFuture<>();
      c.getSystemService(HealthConnectManager.class).readRecords(q.build(), Runnable::run, wrap(f));
      ReadRecordsResponse<T> r = f.get(20, TimeUnit.SECONDS); out.addAll(r.getRecords()); page = r.getNextPageToken();
    } while (page != -1 && out.size() < 40000);
    return out;
  }
  static <T> OutcomeReceiver<T, HealthConnectException> wrap(CompletableFuture<T> f) {
    return new OutcomeReceiver<T, HealthConnectException>() {
      public void onResult(T r) { f.complete(r); }
      public void onError(HealthConnectException e) { f.completeExceptionally(e); }
    };
  }

  static String pack(Day d) {
    StringBuilder s = new StringBuilder().append(d.metres);
    for (int b = 0; b < BINS; b++) s.append(' ').append(Math.round(d.steps[b])).append(' ').append(Math.round(d.secs[b]));
    return s.toString();
  }
  static Day unpack(String s) {
    Day d = new Day(); String[] w = s.split(" "); if (w.length != 1 + 2 * BINS) return d;
    d.metres = Double.parseDouble(w[0]); for (int b = 0; b < BINS; b++) { d.steps[b] = Double.parseDouble(w[1 + 2 * b]); d.secs[b] = Double.parseDouble(w[2 + 2 * b]); }
    return d;
  }
  static void add(StringBuilder s, String n, long[] v) { s.append(",\"").append(n).append("\":").append(Arrays.toString(v).replace(" ", "")); }

  static void send(String s) throws Exception {
    try (Socket k = new Socket()) {
      k.connect(new InetSocketAddress("127.0.0.1", PORT), 2000); k.setSoTimeout(3000);
      OutputStream o = k.getOutputStream(); o.write((s + "\n").getBytes("UTF-8")); o.flush(); k.getInputStream().read();
    }
  }
}
