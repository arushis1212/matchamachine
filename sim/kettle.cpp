#include "kettle.h"

#include <algorithm>
#include <cmath>

namespace sim {

Kettle coldKettle(double waterG, double temperatureC) {
  const double t = temperatureC;
  return {t, t, t, std::max(0.0, waterG), t, t};
}

namespace {
double follow(double reading, double target, double seconds, double dt) {
  return seconds > 0 ? reading + (target - reading) * -std::expm1(-dt / seconds) : target;
}

void advance(Kettle& k, const KettleInputs& in, const KettleParams& p, double dt) {
  const double added = std::max(0.0, in.inflowGPerS) * dt;
  if (added > 0) {
    k.waterG += added;
    k.waterC += (in.inflowC - k.waterC) * (added / k.waterG);
  }

  // Evaluate transfers at the same instant. Scale both water paths down as the wall dries.
  const double coverage = std::min(1.0, k.waterG / p.coveredAtG);
  const double input = std::clamp(in.heaterDuty, 0.0, 1.0) * p.heaterWatts * dt;
  const double toWall = (k.heaterC - k.wallC) * p.heaterToWallWPerK * dt;
  const double toWater = (k.wallC - k.waterC) * p.wallToWaterWPerK * coverage * dt;
  const double wallLoss = (k.wallC - in.roomC) * p.wallToRoomWPerK * dt;
  const double waterLoss = (k.waterC - in.roomC) * p.waterToRoomWPerK * coverage * dt;
  k.heatInJ += input;
  k.heatLostJ += wallLoss + waterLoss;
  k.heaterC += (input - toWall) / p.heaterJPerK;
  k.wallC += (toWall - toWater - wallLoss) / p.wallJPerK;

  if (k.waterG > 0) {
    const double capacity = k.waterG * WATER_J_PER_G_K;
    k.waterC += (toWater - waterLoss) / capacity;
    if (k.waterC > 100.0) {
      const double excess = (k.waterC - 100.0) * capacity;
      const double steam = std::min(k.waterG, excess / STEAM_J_PER_G);
      k.waterC = 100.0;
      k.waterG -= steam;
      k.steamG += steam;
      k.heatLostJ += steam * (STEAM_J_PER_G + WATER_J_PER_G_K * k.waterC);
      // Any energy left after the last drop evaporates stays in the wall.
      k.wallC += (excess - steam * STEAM_J_PER_G) / p.wallJPerK;
    }
    k.waterG -= std::min(k.waterG, std::max(0.0, in.outflowGPerS) * dt);
  }
  k.probeC = follow(k.probeC, k.waterG > 0 ? k.waterC : in.roomC, p.probeSeconds, dt);
  k.wallProbeC = follow(k.wallProbeC, k.wallC, p.wallProbeSeconds, dt);
}
}  // namespace

Kettle stepKettle(const Kettle& before, const KettleInputs& in, const KettleParams& params, double dt) {
  Kettle k = before;
  if (!std::isfinite(dt) || dt <= 0) { return k; }
  // Keep the explicit heat transfers on the same time scale for slow control loops.
  const double steps = std::ceil(dt / 0.01);
  for (double i = 0; i < steps; ++i) { advance(k, in, params, dt / steps); }
  return k;
}

}  // namespace sim
