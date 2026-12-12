/*
  Beam-balance cart: drive out a chosen distance (5 to 10 ft), then straight back.
  Uno + HW-095/L298N. D5->IN1, D6->IN2, ENA jumper fitted.
  Encoder A/yellow->D2, B/white->D3, blue->5V, green->GND. Common grounds.
  Optional stop button: D4 to GND.

  Serial Monitor: 115200 baud, Newline.
    D 7.5   set one-way distance in feet (5 to 10), any time while idle
    G       start after 3 seconds (G 8 sets distance to 8 ft and starts)
    S or !  stop

  The cart must sit at its start position when the run begins. Position is zeroed there.
*/

const float WHEEL_DIA_IN   = 4.75;
const float COUNTS_PER_REV = 240.0;   // from the original code, not verified

// Distance calibration. Run, measure the real travel with a tape, then
// DIST_CAL = DIST_CAL * (measured inches / inches the code reported). Start at 1.000.
const float DIST_CAL = 1.000;
const float END_TOL_IN = 0.25;        // a leg ends only when within this of the mark
const float SETTLE_MAX_S = 1.0;       // give up waiting to settle after this long
const float MAX_RPM        = 240.0;   // speed cap

// Max accelerations in in/s^2. Edit these and re-upload.
// Cruise speed is only reached on a leg if the acceleration is high enough
// (at 10 ft, about 32 in/s^2 or more for 240 rpm).
const float ACCEL_FWD_IN_S2 = 30.0;   // outward leg
const float ACCEL_RET_IN_S2 = 8.0;   // return leg

// Max jerk in in/s^3. Acceleration ramps in over about (2 * accel / jerk) seconds,
// so 20 in/s^2 at 120 in/s^3 ramps over about 0.33 s. Lower = gentler start for the beam,
// higher = closer to an abrupt start. Each leg takes roughly 2 * accel / jerk longer.
// Keep jerk at least about 5 times the acceleration, or the plan barely moves for seconds.
const float JERK_IN_S3 = 12.0;

const float KP = 1.5, KI = 6.0;       // speed loop (PWM per rpm)
const float KPOS = 2.0;               // position correction, (in/s) per inch of error
const float POS_CORR_MAX = 4.0;       // max speed the position correction can add, in/s
const float INTEG_LIMIT = 80.0;       // max integrator authority, PWM counts
const float BREAKAWAY_PWM_PER_S = 60.0; // slow ramp that gets a stuck cart moving
const float PWM_SLEW_PER_S = 400.0;   // max PWM change per second (prevents lurching)
const float ABORT_IN = 12.0;          // abort if the cart falls this far from the plan
const int8_t MOTOR_SIGN = 1, ENCODER_SIGN = 1;   // flip to -1 if direction is backwards
const byte IN1 = 5, IN2 = 6, ENC_A = 2, ENC_B = 3, STOP_PIN = 4;
const unsigned long DT_MS = 20, START_DELAY_MS = 3000;

const float IN_PER_REV = PI * WHEEL_DIA_IN * DIST_CAL;
const float VMAX = MAX_RPM / 60.0 * IN_PER_REV;  // in/s

volatile long counter = 0;
float distIn = 120.0;
byte state = 0;   // 0 idle, 1 countdown, 2 running
byte leg = 0;     // 0 outward, 1 return
float t = 0, a = 1, peak = 1, ta = 0, tc = 0, T = 0, Tj = 0.1;
float X1 = 0, X2 = 0, Y1 = 0, Y2 = 0, Y3 = 0;
float rpm = 0, integ = 0, pos = 0, refPos = 0, pwmCmd = 0, legStartPos = 0;
long lastCount = 0;
unsigned long lastTick = 0, startMs = 0, lastLog = 0;
char buf[24];
byte len = 0;

void encoderISR() {
  if (digitalRead(ENC_B) == HIGH) counter++;
  else counter--;
}

void motorWrite(int v) {
  v = constrain(v, -255, 255) * MOTOR_SIGN;
  if (v >= 0) { analogWrite(IN2, 0); analogWrite(IN1, v); }
  else        { analogWrite(IN1, 0); analogWrite(IN2, -v); }
}

void stopRun() {
  motorWrite(0);
  state = 0;
  integ = 0;
  pwmCmd = 0;
}

// Trapezoid (or triangle) position profile and its running integral.
// The jerk-limited profile is this trapezoid averaged over a window of Tj seconds.
float trapX(float s) {
  if (s <= 0) return 0;
  if (s < ta) return 0.5 * a * s * s;
  if (s < ta + tc) return X1 + peak * (s - ta);
  if (s < T) { float d = s - ta - tc; return X2 + peak * d - 0.5 * a * d * d; }
  return distIn;
}
float trapY(float s) {
  if (s <= 0) return 0;
  if (s < ta) return a * s * s * s / 6.0;
  if (s < ta + tc) { float d = s - ta; return Y1 + X1 * d + 0.5 * peak * d * d; }
  if (s < T) { float d = s - ta - tc; return Y2 + X2 * d + 0.5 * peak * d * d - a * d * d * d / 6.0; }
  return Y3 + distIn * (s - T);
}

void startLeg() {
  a = (leg == 0) ? ACCEL_FWD_IN_S2 : ACCEL_RET_IN_S2;
  peak = min(VMAX, sqrt(a * distIn));
  ta = peak / a;
  tc = max(0.0, (distIn - peak * peak / a) / peak);
  T = 2.0 * ta + tc;
  Tj = max(2.0 * a / JERK_IN_S3, 0.02);
  X1 = 0.5 * a * ta * ta;
  X2 = X1 + peak * tc;
  Y1 = a * ta * ta * ta / 6.0;
  Y2 = Y1 + X1 * tc + 0.5 * peak * tc * tc;
  Y3 = Y2 + X2 * ta + 0.5 * peak * ta * ta - a * ta * ta * ta / 6.0;
  t = 0;
  legStartPos = pos;
  integ = 0;   // friction push reverses with direction, so start each leg fresh
}

void beginRun() {
  noInterrupts(); counter = 0; interrupts();
  lastCount = 0; rpm = 0; integ = 0; pwmCmd = 0; pos = 0; leg = 0;
  startLeg();
  lastTick = lastLog = millis();
  state = 2;
  Serial.println(F("RUN"));
}

void control(float dt) {
  long c;
  noInterrupts(); c = counter; interrupts();
  pos = ENCODER_SIGN * c * IN_PER_REV / COUNTS_PER_REV;
  float raw = ENCODER_SIGN * (c - lastCount) * 60.0 / (COUNTS_PER_REV * dt);
  lastCount = c;
  rpm += 0.3 * (raw - rpm);

  t += dt;
  // The leg ends after the profile finishes AND the cart is at the mark (or the wait times out)
  float endPos = (leg == 0) ? distIn : 0.0;
  bool settled = fabs(endPos - pos) < END_TOL_IN && fabs(rpm) < 5.0;
  if (t >= T + Tj && (settled || t >= T + Tj + SETTLE_MAX_S)) {
    if (leg == 0) {
      Serial.print(F("RETURN at in: ")); Serial.println(pos, 2);
      leg = 1; startLeg();
    } else {
      stopRun();
      Serial.print(F("DONE at in: ")); Serial.print(pos, 2);
      Serial.print(F("  counts: ")); Serial.println(c);
      return;
    }
  }

  // Reference speed and position along the current leg (jerk-limited)
  float x = (trapY(t) - trapY(t - Tj)) / Tj;
  float v = (trapX(t) - trapX(t - Tj)) / Tj;
  refPos = (leg == 0) ? x : distIn - x;
  float refVel = (leg == 0) ? v : -v;
  float lag = refPos - pos;

  if (fabs(lag) > ABORT_IN) {
    stopRun();
    Serial.print(F("ABORT: cart not following profile. leg ")); Serial.print(leg);
    Serial.print(F(" t ")); Serial.print(t, 2);
    Serial.print(F(" pos ")); Serial.print(pos, 1);
    Serial.print(F(" ref ")); Serial.print(refPos, 1);
    Serial.print(F(" rpm ")); Serial.print(rpm, 1);
    Serial.print(F(" pwm ")); Serial.print((int)pwmCmd);
    Serial.print(F(" integ ")); Serial.println(integ, 1);
    return;
  }

  // Speed command: profile speed plus a small position correction
  float corr = constrain(KPOS * lag, -POS_CORR_MAX, POS_CORR_MAX);
  float cmdRpm = (refVel + corr) * 60.0 / IN_PER_REV;
  cmdRpm = constrain(cmdRpm, -MAX_RPM, MAX_RPM);
  float err = cmdRpm - rpm;
  float out = cmdRpm * 255.0 / MAX_RPM + KP * err + integ;

  // Until the cart moves, the integrator ramps slowly toward the plan (breakaway).
  // Once it moves, normal integral action takes over from that level.
  bool moved = fabs(pos - legStartPos) > 0.25;
  if (moved) {
    if (fabs(out) < 255.0) integ = constrain(integ + KI * err * dt, -INTEG_LIMIT, INTEG_LIMIT);
  } else if (fabs(lag) > 0.3) {
    float dir = (lag > 0) ? 1.0 : -1.0;
    integ = constrain(integ + dir * BREAKAWAY_PWM_PER_S * dt, -INTEG_LIMIT, INTEG_LIMIT);
  }

  // Limit how fast the motor command can change
  float maxStep = PWM_SLEW_PER_S * dt;
  pwmCmd += constrain(constrain(out, -255.0, 255.0) - pwmCmd, -maxStep, maxStep);
  motorWrite((int)pwmCmd);
}

void printSettings() {
  Serial.print(F("dist ft: ")); Serial.println(distIn / 12.0, 2);
}

void handleLine() {
  char c = buf[0];
  float v = atof(buf + 1);
  if (c == 'S') { stopRun(); Serial.println(F("STOPPED")); return; }
  if (state != 0) { Serial.println(F("Busy. S or ! to stop.")); return; }

  if (c == 'D' || c == 'G') {
    if (v >= 5 && v <= 10) distIn = v * 12.0;
    else if (c == 'D' || v != 0) { Serial.println(F("Distance must be 5 to 10 ft")); return; }
    if (c == 'G') { state = 1; startMs = millis(); Serial.println(F("START IN 3 SECONDS")); }
  }
  else { Serial.println(F("D ft | G | S")); return; }
  printSettings();
}

void readSerial() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '!') { stopRun(); len = 0; Serial.println(F("STOPPED BY !")); continue; }
    if (c == '\n' || c == '\r') {
      if (len) { buf[len] = '\0'; handleLine(); len = 0; }
    } else if (len < sizeof(buf) - 1) buf[len++] = toupper(c);
  }
}

void setup() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENC_A, INPUT); pinMode(ENC_B, INPUT);
  pinMode(STOP_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(ENC_A), encoderISR, RISING);
  Serial.begin(115200);
  Serial.println(F("Beam balance cart. D ft | G | S"));
  printSettings();
}

void loop() {
  readSerial();
  // Stop pin must stay LOW for 30 ms, so motor noise on the wire cannot stop a run
  static unsigned long lowSince = 0;
  if (state != 0 && digitalRead(STOP_PIN) == LOW) {
    if (lowSince == 0) lowSince = millis();
    else if (millis() - lowSince > 30) { stopRun(); lowSince = 0; Serial.println(F("STOP BUTTON")); }
  } else lowSince = 0;
  unsigned long now = millis();
  if (state == 1 && now - startMs >= START_DELAY_MS) beginRun();
  if (state == 2 && now - lastTick >= DT_MS) {
    float dt = (now - lastTick) * 0.001;
    lastTick = now;
    control(dt);
  }
  if (state == 2 && now - lastLog >= 100) {
    lastLog = now;
    // ms, position (in), reference position (in), speed (rpm), motor command (PWM)
    Serial.print(now); Serial.print(',');
    Serial.print(pos, 2); Serial.print(',');
    Serial.print(refPos, 2); Serial.print(',');
    Serial.print(rpm, 1); Serial.print(',');
    Serial.println((int)pwmCmd);
  }
}