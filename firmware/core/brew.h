#pragma once
#include <cstdint>

namespace matcha {

// One operator request per cycle. Terminal states cannot restart themselves.
enum class Stage : std::uint8_t {
  Idle, Check, Dose, VerifyDose, Fill, Heat, Coast, Pour, VerifyPour, Lower,
  Wet, Whisk, Finish, SpinDown, Raise, Done, Fault
};
enum class Fault : std::uint8_t {
  None, Interlock, Cup, Sensor, Time, Powder, Shutter, Supply, Dry, Heater,
  Temperature, Valve, Delivery, Lift, Motor, MassMismatch, Stream
};

struct Inputs {
  std::uint32_t ms{};
  bool cold{}, cassetteOk{}, cassetteSettled{}, streamFresh{};
  float cassetteG{}, streamC{};
  bool start{}, chainOk{}, cupPresent{}, scalesOk{}, settled{}, probesOk{};
  bool closedDry{}, closedHot{}, levelOk{}, heating{}, top{}, bottom{};
  float cupG{}, stableG{}, kettleG{}, waterC{}, wallC{}, rpm{};
};

struct Demands {
  float auger{}, heat{}, rpm{};
  bool shutter{}, pump{}, valve{};
  int lift{}; // -1 down, +1 up
};

struct Control {
  Stage stage = Stage::Idle;
  Fault fault = Fault::None;
  Demands out{};
  std::uint32_t entered{}, previous{}, started{}, badSpeedMs{}, lastOpenMs{}, endpointMs{};
  bool cold{}, streamSeen{}, atEndpoint{};
  float cassetteTare{}, cassetteLoss{};
  float tare{}, dose{}, initialC{}, filledG{}, energyJ{}, pouredG{};
};

// Inputs are observations only. All output commands expire each tick.
Control stepBrew(const Control& before, const Inputs& in);
}  // namespace matcha
