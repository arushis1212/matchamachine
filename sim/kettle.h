#pragma once
// Physics of the small steel kettle: heater, wall and water as three lumps of heat, plus boiling and running dry.
// Parameters are estimates from geometry and handbook values, stated next to each number. Measure and replace them.

namespace sim {

constexpr double WATER_J_PER_G_K = 4.186;
constexpr double STEAM_J_PER_G = 2257.0;

struct KettleParams {
  double heaterWatts = 200.0;
  double heaterJPerK = 35.0;           // 30 g silicone-rubber heater
  double wallJPerK = 45.0;             // 90 g of 304 stainless
  double heaterToWallWPerK = 3.4;      // 117 cm2 through 0.75 mm of silicone rubber and the adhesive
  double wallToWaterWPerK = 12.0;      // about 1000 W/m2K, gentle convection with bubbles
  double wallToRoomWPerK = 0.12;       // through the insulation
  double waterToRoomWPerK = 0.15;      // through the lid and its vent
  double coveredAtG = 50.0;            // below this much water, part of the heated wall is dry
  double probeSeconds = 4.0;           // time constant of a 6 mm steel-sheathed probe in still water
  double wallProbeSeconds = 6.0;
};

// heatInJ counts electrical input. heatLostJ counts net room losses and escaping steam
// relative to liquid at 0 C. Account for pumped liquid separately. When dry, waterC
// holds its last value and the exposed probe relaxes toward room temperature.
struct Kettle {
  double heaterC, wallC, waterC, waterG;
  double probeC, wallProbeC;           // what the sensors have caught up to
  double steamG = 0, heatInJ = 0, heatLostJ = 0;
};

struct KettleInputs {
  double heaterDuty;                   // 0..1
  double inflowGPerS, inflowC;
  double outflowGPerS;
  double roomC;
};

Kettle coldKettle(double waterG, double temperatureC);
Kettle stepKettle(const Kettle& before, const KettleInputs& in, const KettleParams& params, double dt);

}  // namespace sim
