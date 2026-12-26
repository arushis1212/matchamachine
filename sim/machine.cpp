#include "machine.h"
#include "core/ntc.h"

#include <algorithm>
#include <cmath>

namespace sim {
namespace {
using matcha::Stage;
constexpr double DT = 0.01;

double jitter(Machine& m) {
  m.seed = 1664525U * m.seed + 1013904223U;
  return (static_cast<double>(m.seed >> 8) / 8388608.0 - 1) * m.settings.noiseG;
}

matcha::TempReading probe(double temperature, bool open, bool shorted) {
  const double ohms = 10000 * std::exp(3950 * (1 / (temperature + 273.15) - 1 / 298.15));
  const auto raw = std::lround(4095 * ohms / (2200 + ohms));
  return matcha::readNtc(static_cast<std::uint16_t>(open ? 4095 : shorted ? 0 : raw), {});
}

matcha::Inputs observe(Machine& m) {
  const auto f = m.failure;
  const auto stage = m.control.stage;
  const bool pouring = stage == Stage::Pour;
  if (f == Failure::NoCup || (f == Failure::CupRemoved && pouring && m.deliveredG > 5)) {
    m.cupPresent = false;
  }
  const bool fresh = m.ms >= 50 && (m.ms / 10) % 5 != 1;
  const bool lost = f == Failure::ScaleLost && stage == Stage::Dose;
  const bool rail = f == Failure::ScaleRail && stage == Stage::Fill;
  const auto counts = [](double g) { return static_cast<std::int32_t>(84000 + std::lround(2000 * g)); };
  if (stage == Stage::Dose) {
    // A shift in indicated mass over the first four seconds, retained until power-off.
    m.scaleOffsetG = m.settings.doseDriftG * std::min(1.0, (m.ms - m.control.entered) / 4000.0);
  }
  if (f == Failure::Spill && stage == Stage::Lower && m.liftMm < 60) { m.spilledG = m.deliveredG; }
  const double cup = m.cupPresent ? m.settings.emptyCupG + m.powderG + m.deliveredG - m.spilledG + m.scaleOffsetG : 0;
  m.cupScale = matcha::updateScale(m.cupScale,
      {rail ? 0x7fffff : counts(cup + jitter(m)), fresh && !lost, m.ms}, {});
  m.tankScale = matcha::updateScale(m.tankScale, {counts(m.kettle.waterG + jitter(m)), fresh, m.ms}, {});
  // The dry channel has its own noise stream. A sample represents cassette + remaining tea.
  m.drySeed = 1664525U * m.drySeed + 1013904223U;
  const double dryNoise = (static_cast<double>(m.drySeed >> 8) / 8388608.0 - 1) * m.settings.noiseG;
  const double shift = stage < Stage::Dose ? 0 : stage == Stage::Dose ?
      std::min(1.0, (m.ms - m.control.entered) / 4000.0) : 1.0;
  const double cassette = m.settings.emptyCassetteG + m.chargeG + m.settings.cassetteDriftG * shift;
  const bool dryLost = f == Failure::DryScaleLost && stage >= Stage::Dose;
  m.dryScale = matcha::updateScale(m.dryScale, {counts(cassette + dryNoise), fresh && !dryLost, m.ms}, {});
  const auto water = probe((f == Failure::Detached ? m.settings.roomC : m.kettle.probeC)
                           + m.settings.probeBiasC, f == Failure::OpenProbe, f == Failure::ShortProbe);
  const auto wall = probe(m.kettle.wallProbeC, false, false);
  matcha::Inputs i{};
  i.ms = m.ms;
  i.start = m.ms == 0;
  i.cold = m.settings.cold;
  i.cassetteOk = m.dryScale.health == matcha::ScaleHealth::Ok && m.dryScale.railedInARow == 0;
  i.cassetteSettled = m.dryScale.isSettled;
  i.cassetteG = m.dryScale.steadyG;
  const double observed = m.streamHistory[(m.ms / 10) % m.streamHistory.size()];
  i.streamFresh = observed != 0 && f != Failure::StreamLost;
  i.streamC = static_cast<float>(observed + m.settings.streamBiasC);
  i.chainOk = !m.isolated && f != Failure::Guard && !(f == Failure::Leak && pouring && m.deliveredG > 5) &&
              !(f == Failure::Stop && stage == Stage::Whisk && m.rpm > 1500);
  i.cupPresent = m.cupPresent;
  i.scalesOk = m.cupScale.health == matcha::ScaleHealth::Ok &&
               m.tankScale.health == matcha::ScaleHealth::Ok &&
               m.cupScale.railedInARow == 0 && m.tankScale.railedInARow == 0;
  i.settled = m.cupScale.isSettled;
  i.probesOk = water.health == matcha::SensorHealth::Ok && wall.health == matcha::SensorHealth::Ok;
  i.closedDry = m.dryClosed;
  i.closedHot = m.hotClosed;
  i.levelOk = m.kettle.waterG >= 60;
  i.heating = m.appliedDuty > 0;
  i.top = m.liftMm >= 70;
  i.bottom = m.liftMm <= 0;
  i.cupG = m.cupScale.quickG;
  i.stableG = m.cupScale.steadyG;
  i.kettleG = m.tankScale.quickG;
  i.waterC = water.celsius;
  i.wallC = wall.celsius;
  i.rpm = static_cast<float>(m.rpm);
  return i;
}
}  // namespace

Machine create(const Settings& settings) {
  Machine m{};
  m.settings = settings;
  m.kettle = coldKettle(0, settings.roomC);
  return m;
}

void tick(Machine& m) {
  const auto in = observe(m);
  m.control = matcha::stepBrew(m.control, in);
  const auto& o = m.control.out;
  const auto f = m.failure;
  const auto& s = m.settings;
  double duty = static_cast<double>(o.heat);
  if (f == Failure::NoHeat) { duty = 0; }
  if (f == Failure::HeaterWeak) { duty *= 0.35; }
  if (f == Failure::StuckOn && (s.cold || m.kettle.heatInJ > 1000)) { duty = 1; }
  if (s.cold && duty > 0) {
    m.coldInhibitTested = true;
    duty = 0;  // independent open heat branch in chilled mode, idealized
  }
  // Idealized independent disconnect. This assumes the protective circuit actually opens.
  if (!in.chainOk || !in.cupPresent || m.control.stage == Stage::Fault ||
      m.control.stage == Stage::Done ||
      m.kettle.wallC > 110 || (duty > 0 && !in.levelOk)) { m.isolated = true; }
  const bool enabled = !m.isolated;
  m.dryClosed = !(enabled && o.shutter) && !(f == Failure::ShutterOpen && !m.dryClosed);
  double openTime = DT;
  if (enabled && o.valve) {
    m.hotClosed = false;
    m.closingS = s.valveCloseS;
  } else if (f != Failure::ValveOpen) {
    openTime = std::min(m.closingS, DT);
    m.closingS -= openTime;
    m.hotClosed = m.closingS <= 1e-9;
  } else if (m.hotClosed) {
    openTime = 0;
  }
  const double rate = f == Failure::Bridge ? 0 : s.powderGps * static_cast<double>(o.auger);
  const bool runaway = f == Failure::RunOn && m.control.stage == Stage::VerifyDose;
  const double emitted = std::min(m.chargeG, runaway ? DT : enabled && !m.dryClosed ? rate * DT : 0);
  m.chargeG -= emitted;
  m.dispensedG += emitted;
  // Diversion is downstream of the weighed cassette (e.g. stray dust on the frame).
  const double diverted = f == Failure::Retained ? emitted * 0.10 : 0;
  m.retainedG += diverted;
  m.pendingG += emitted - diverted;
  const double landed = m.pendingG * 0.125;
  m.pendingG -= landed;
  m.powderG += landed;

  const double fill = enabled && o.pump && f != Failure::EmptyTank ? std::min(s.pumpGps * DT, m.supplyG) : 0;
  m.supplyG -= fill;
  const double drain = f != Failure::Blocked ? std::min(s.valveGps * openTime, m.kettle.waterG) : 0;
  auto& sample = m.streamHistory[(m.ms / 10) % m.streamHistory.size()];
  sample = 0;
  if (!m.cupPresent) { m.missedCupG += drain; }
  if (drain > 0 && m.cupPresent) {
    const double stream = m.kettle.waterC + std::clamp(s.roomC - m.kettle.waterC, -s.lineLossC, s.lineLossC);
    sample = stream;
    m.streamHeat += drain * stream;
    m.deliveredG += drain;
    m.minimumStreamC = std::min(m.minimumStreamC, stream);
    m.maximumStreamC = std::max(m.maximumStreamC, stream);
  }
  const bool dry = f == Failure::Dry && m.control.stage == Stage::Heat && m.kettle.heatInJ > 1000;
  m.appliedDuty = enabled ? duty : 0;
  m.kettle = stepKettle(m.kettle, {m.appliedDuty, fill / DT, s.inletC,
                        dry ? m.kettle.waterG / DT : drain / DT, s.roomC}, s.thermal, DT);
  m.peakWallC = std::max(m.peakWallC, m.kettle.wallC);
  m.peakWaterC = std::max(m.peakWaterC, m.kettle.waterC);
  if (enabled && f != Failure::LiftJam) {
    m.liftMm = std::clamp(m.liftMm + o.lift * 20 * DT, 0.0, 70.0);
  }
  const double gain = f == Failure::Overspeed && m.control.stage == Stage::Whisk ? 1.6 : s.motorGain;
  const double target = enabled && f != Failure::Stall ? gain * static_cast<double>(o.rpm) : 0;
  m.rpm += (target - m.rpm) * 0.1;
  m.ms += 10;
}
}  // namespace sim
