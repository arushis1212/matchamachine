#pragma once
#include "core/brew.h"
#include "core/scale.h"
#include "kettle.h"

namespace sim {

enum class Failure {
  None, Guard, NoCup, CupRemoved, Leak, EmptyTank, Bridge, RunOn, ShutterOpen,
  StuckOn, NoHeat, OpenProbe, ShortProbe, Detached, ScaleLost, Dry, Blocked,
  ValveOpen, LiftJam, Stall, Overspeed, Stop, ScaleRail, HeaterWeak, Spill
};
struct Settings {
  double roomC = 20, inletC = 20, pumpGps = 1.5, valveGps = 6, powderGps = 0.48;
  double noiseG = 0.025, probeBiasC = 0, motorGain = 1, lineLossC = 1.0;
  double valveCloseS = 0, doseDriftG = 0; // stress cases, separate from nominal sensor noise
  KettleParams thermal{};
};
struct Machine {
  Settings settings{};
  Failure failure = Failure::None;
  matcha::Control control{};
  matcha::ScaleState cupScale{}, tankScale{};
  Kettle kettle = coldKettle(0, 20);
  std::uint32_t ms{}, seed = 42;
  double supplyG = 120, powderG{}, pendingG{}, deliveredG{}, streamHeat{}, liftMm = 70;
  double rpm{}, peakWallC{}, peakWaterC{}, minimumStreamC = 200, maximumStreamC{};
  double closingS{}, scaleOffsetG{}, appliedDuty{}, spilledG{};
  bool isolated{}, hotClosed = true, dryClosed = true, cupPresent = true;
};
Machine create(const Settings& settings);
void tick(Machine& machine);
}  // namespace sim
