#include "core/brew.h"

#include <algorithm>
#include <cmath>

namespace matcha {
namespace {
bool invalid(const Inputs& i) {
  return !std::isfinite(i.cassetteG) || !std::isfinite(i.cupG) || !std::isfinite(i.stableG) || !std::isfinite(i.kettleG) ||
         !std::isfinite(i.waterC) || !std::isfinite(i.wallC) || !std::isfinite(i.rpm) ||
         i.waterC < 2 || i.wallC < 2 || i.rpm < 0 || i.kettleG < -2;
}
bool massMismatch(float cup, float loss) {
  return std::fabs(cup - loss) > 0.06F || std::fabs(loss - 2) > 0.07F;
}
Control trip(Control c, Fault reason) {
  c.stage = Stage::Fault;
  c.fault = reason;
  c.out = {};
  return c;
}
}  // namespace

Control stepBrew(const Control& before, const Inputs& i) {
  Control c = before;
  c.out = {};
  const auto dt = i.ms - c.previous;
  c.previous = i.ms;
  const auto age = i.ms - c.entered;
  const auto go = [&](Stage next) {
    c.stage = next;
    c.entered = i.ms;
    c.out = {};
    c.badSpeedMs = 0;
    c.atEndpoint = false;
  };
  if (c.stage == Stage::Done || c.stage == Stage::Fault) { return c; }
  if (c.stage == Stage::Idle) {
    if (!i.start) { return c; }
    c.cold = i.cold;
    c.started = i.ms;
    go(Stage::Check);
  } else if (dt == 0 || dt > 50 || i.ms - c.started > 420000) { return trip(c, Fault::Time); }

  if (i.cold != c.cold || !i.chainOk) { return trip(c, Fault::Interlock); }
  if (!i.cupPresent) { return trip(c, Fault::Cup); }
  if (!i.probesOk || invalid(i)) { return trip(c, Fault::Sensor); }
  if (i.waterC > 88 || i.wallC > 105) { return trip(c, Fault::Temperature); }
  // Integrate the command that was held during the elapsed interval.
  c.energyJ += before.out.heat * 0.2F * static_cast<float>(dt);
  if (i.heating != (before.out.heat > 0)) { return trip(c, Fault::Heater); }
  if (i.top && i.bottom) { return trip(c, Fault::Lift); }
  if (c.stage < Stage::Lower && !i.top) { return trip(c, Fault::Lift); }
  if (c.stage >= Stage::Wet && c.stage <= Stage::SpinDown && !i.bottom) { return trip(c, Fault::Lift); }
  if (c.stage != Stage::Dose && !i.closedDry &&
      !(c.stage == Stage::VerifyDose && age < 250)) { return trip(c, Fault::Shutter); }
  if (c.stage != Stage::Pour && !i.closedHot &&
      !(c.stage == Stage::VerifyPour && age < 250)) { return trip(c, Fault::Valve); }
  if (i.rpm > 2600 || ((c.stage < Stage::Wet || c.stage == Stage::Raise) && i.rpm > 5)) {
    return trip(c, Fault::Motor);
  }
  if (c.stage == Stage::Check) {
    if (i.ms - c.entered > 4000) { return trip(c, Fault::Sensor); }
    if (i.scalesOk && i.settled && i.cassetteOk && i.cassetteSettled && i.ms - c.entered >= 800) {
      if (i.stableG < 295 || i.stableG > 305) { return trip(c, Fault::Cup); }
      if (std::fabs(i.kettleG) > 1 || i.levelOk) { return trip(c, Fault::Supply); }
      if (i.waterC > 38 || i.wallC > 40) { return trip(c, Fault::Temperature); }
      if (i.cassetteG < 50 || i.cassetteG > 800) { return trip(c, Fault::MassMismatch); }
      c.cassetteTare = i.cassetteG;
      c.tare = i.stableG;
      go(Stage::Dose);
    }
    return c;
  }
  if (!i.scalesOk || !i.cassetteOk) { return trip(c, Fault::Sensor); }
  const float net = i.cupG - c.tare;
  if (net < -1 || net > 90) { return trip(c, Fault::Cup); }
  if (i.kettleG > 84) { return trip(c, Fault::Supply); }
  if (c.stage >= Stage::Fill && c.stage < Stage::Pour && std::fabs(net - c.dose) > 0.18F) {
    return trip(c, Fault::Powder);
  }
  // Recheck the settled transfer up to first release, including slow leaks after dosing.
  const bool beforeFlow = c.stage == Stage::Pour && !before.out.valve;
  if ((c.stage >= Stage::Fill && c.stage < Stage::Pour) || beforeFlow) {
    const float dose = i.stableG - c.tare;
    if (i.settled && i.cassetteSettled) {
      if (massMismatch(dose, c.cassetteTare - i.cassetteG)) { return trip(c, Fault::MassMismatch); }
      if (std::fabs(dose - 2) > 0.07F) { return trip(c, Fault::Powder); }
    } else if (beforeFlow || c.stage == Stage::Heat) { return trip(c, Fault::Sensor); }
  }
  if ((c.stage == Stage::Heat || c.stage == Stage::Coast) &&
      (!i.levelOk || std::fabs(i.kettleG - c.filledG) > 1)) { return trip(c, Fault::Dry); }
  const float water = net - c.dose;
  // Gross spill check after verification. Allow for immersed tool forces during mixing.
  if (c.stage >= Stage::Lower &&
      (std::fabs(water - c.pouredG) > 12 || std::fabs(c.filledG - i.kettleG - c.pouredG) > 2)) {
    return trip(c, Fault::Delivery);
  }
  // Temperature is an independent, delayed outlet measurement, not a kettle estimate.
  if (c.stage == Stage::Pour || c.stage == Stage::VerifyPour) {
    if (before.out.valve || !i.closedHot) { c.lastOpenMs = i.ms; }
    const bool tail = c.stage == Stage::VerifyPour && i.ms - c.lastOpenMs < 100;
    if (i.streamFresh) {
      const float lower = c.cold ? 5.0F : 78.0F;
      const float upper = c.cold ? 18.0F : 82.0F;
      if (!std::isfinite(i.streamC) || i.streamC < lower || i.streamC > upper) {
        return trip(c, Fault::Stream);
      }
      c.streamSeen = true;
    } else if (tail || (c.stage == Stage::Pour && (c.streamSeen || (age >= 300 && water > 0.5F)))) {
      return trip(c, Fault::Stream);
    }
  }
  switch (c.stage) {
    case Stage::Dose:
      if (age > 15000 || (age > 2000 && net < 0.1F) || net > 2.1F) { return trip(c, Fault::Powder); }
      if (net >= 1.98F) { go(Stage::VerifyDose); }
      else {
        c.out.shutter = true;
        c.out.auger = net < 1.65F ? 1.0F : 0.2F;
      }
      break;
    case Stage::VerifyDose:
      if (age > 3000) { return trip(c, Fault::Powder); }
      if (age >= 900 && i.settled && i.cassetteSettled) {
        c.dose = i.stableG - c.tare;
        c.cassetteLoss = c.cassetteTare - i.cassetteG;
        // Reserve 0.03 g of the 0.10 g budget for each installed scale.
        if (massMismatch(c.dose, c.cassetteLoss)) {
          return trip(c, Fault::MassMismatch);
        }
        if (std::fabs(c.dose - 2) > 0.07F) { return trip(c, Fault::Powder); }
        go(Stage::Fill);
      }
      break;
    case Stage::Fill:
      if (age > 85000 || (age > 3000 && i.kettleG < 1)) { return trip(c, Fault::Supply); }
      if (i.kettleG < 79.9F) { c.out.pump = true; }
      else {
        if (!i.levelOk) { return trip(c, Fault::Dry); }
        if (!i.settled || !i.cassetteSettled) { return trip(c, Fault::Sensor); }
        c.filledG = i.kettleG;
        c.initialC = i.waterC;
        if (c.cold && (i.waterC < 5 || i.waterC > 17)) { return trip(c, Fault::Temperature); }
        go(c.cold ? Stage::Pour : Stage::Heat);
      }
      break;
    case Stage::Heat:
      if (age > 225000 || c.energyJ > 40000 || (age > 30000 && i.waterC < c.initialC + 3)) {
        return trip(c, Fault::Heater);
      }
      if (std::fabs(i.wallC - i.waterC) > 25) { return trip(c, Fault::Sensor); }
      // Reduce stored heat before closing the loop on the lagging water reading.
      if (i.waterC >= 79.7F) { go(Stage::Coast); }
      else {
        c.out.heat = std::clamp((82.0F - i.waterC) / 18.0F, 0.15F, 1.0F);
        if (c.energyJ + 10 * c.out.heat > 40000) { return trip(c, Fault::Heater); }
      }
      break;
    case Stage::Coast:
      if (age > 20000) { return trip(c, Fault::Temperature); }
      if (age >= 9000 && i.waterC >= 79 && i.waterC <= 83 && i.wallC < 88) { go(Stage::Pour); }
      break;
    case Stage::Pour:
      if (age > 18000 || (age > 1500 && water < 2) || i.kettleG < 15 ||
          std::fabs(c.filledG - i.kettleG - water) > 3) { return trip(c, Fault::Delivery); }
      if (c.cold ? (i.waterC < 5 || i.waterC > 18) : (i.waterC < 78 || i.waterC > 84)) { return trip(c, Fault::Temperature); }
      if (water >= 59.7F) { go(Stage::VerifyPour); }
      else { c.out.valve = true; }
      break;
    case Stage::VerifyPour:
      if (age > 4000) { return trip(c, Fault::Delivery); }
      if (age > 800 && i.settled) {
        if (!c.streamSeen) { return trip(c, Fault::Stream); }
        c.pouredG = i.stableG - c.tare - c.dose;
        if (std::fabs(c.pouredG - 60) > 2 || std::fabs(c.filledG - i.kettleG - c.pouredG) > 1) {
          return trip(c, Fault::Delivery);
        }
        go(Stage::Lower);
      }
      break;
    case Stage::Lower:
    case Stage::Raise: {
      // Nominal stroke takes 3.5 s. Stop on first contact and do not retry a lost endpoint.
      const bool down = c.stage == Stage::Lower;
      const bool arrived = down ? i.bottom : i.top;
      if (age > 5500 || (arrived && age < 3000) || (c.atEndpoint && !arrived)) {
        return trip(c, Fault::Lift);
      }
      if (!arrived) { c.out.lift = down ? -1 : 1; }
      else if (!c.atEndpoint) {
        c.atEndpoint = true;
        c.endpointMs = i.ms;
      } else if (i.ms - c.endpointMs >= 100) { go(down ? Stage::Wet : Stage::Done); }
      break;
    }
    case Stage::Wet:
    case Stage::Whisk:
    case Stage::Finish: {
      const bool fast = c.stage == Stage::Whisk;
      const float command = fast ? 2000.0F : 600.0F;
      if (age > 600 && std::fabs(i.rpm - command) > 0.2F * command) { c.badSpeedMs += dt; }
      else { c.badSpeedMs = 0; }
      if (c.badSpeedMs >= 250) { return trip(c, Fault::Motor); }
      if (age >= (fast ? 11000U : 2000U)) {
        go(fast ? Stage::Finish : c.stage == Stage::Wet ? Stage::Whisk : Stage::SpinDown);
      } else { c.out.rpm = command; }
      break;
    }
    case Stage::SpinDown:
      if (age > 4000) { return trip(c, Fault::Motor); }
      if (age >= 1000 && i.rpm <= 5) { go(Stage::Raise); }
      break;
    default: return trip(c, Fault::Interlock);
  }
  return c;
}
}  // namespace matcha
