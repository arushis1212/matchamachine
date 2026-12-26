// Shared by the standalone page and the command-line regression report.
const stages = ['Idle','Check','Dose','Verify dose','Fill','Heat','Coast','Pour','Verify pour','Lower',
                'Wet','Whisk','Finish','Spin down','Raise','Done','Fault'];
const trips = ['None','Interlock','Cup','Sensor','Time','Powder','Shutter','Supply','Dry vessel',
               'Heater','Temperature','Valve','Delivery','Lift','Motor','Mass mismatch','Stream'];
const scenarios = ['Normal cycle','Guard open','Cup absent','Cup lifted during pour','Leak during pour',
 'Empty reservoir','Powder bridge','Powder run-on','Shutter jam','Heater stuck on','Heater disconnected',
 'Open probe','Shorted probe','Detached probe','Scale disconnected','Vessel runs dry','Blocked valve',
 'Valve stuck open','Lift jam','Whisk stall','Whisk overspeed','Emergency stop','Scale saturated','Weak heater','Spill before mixing',
 'Powder misses cup','Dry scale disconnected','Outlet probe lost'];
const columns = ['ms','stage','fault','powder_g','delivered_g','kettle_g','water_C','wall_C',
 'lagged_C','heater_J','rpm','lift_mm','stream_min_C','stream_max_C','stream_mean_C','peak_wall_C',
 'cup_dose_g','cassette_loss_g','element_C','diverted_g',
 'cup_reading_g','cassette_reading_g','heater_duty','spilled_g','missed_cup_g','isolated'];

function simulate(api, scenario = 0, inlet = 20, watts = 200, feed = 0.48, bias = 0, loss = 1, setup = 0, cold = false) {
  if (!api.begin(scenario, inlet, watts, feed, bias, loss, setup, Number(cold))) throw new Error('Parameter out of range');
  const frames = [];
  let end = 0;
  while (true) {
    const address = api.advance(25);
    const row = Array.from(new Float64Array(api.memory.buffer, address, columns.length));
    if (row[4] === 0) row[12] = row[13] = row[14] = null;
    if (scenario === 13) row[8] = 20 + bias;
    if ([11,12].includes(scenario)) row[8] = null;
    frames.push(row);
    if (row[1] >= 15 && !end) end = row[0];
    if (row[0] >= end + 5000 && end) break; // include residual flow and spin
    if (row[0] > 430000) throw new Error('No terminal state');
  }
  const last = frames.at(-1);
  const [,,,,water,,,,,,,,min,max] = last;
  const meets = last[1] === 15 && Math.abs(last[3]-2) <= 0.1 &&
    Math.abs(water-60) <= 2 && min >= (cold ? 5 : 78) && max <= (cold ? 18 : 82);
  return { frames, end, last, meets };
}
function csvRow(row) {
  return row.map((value,i) => i===1 ? stages[value] : i===2 ? trips[value] :
    value === null ? '' : +value.toFixed(4)).join(',');
}

// Include the settings with every row so a clipped trace remains interpretable.
const metadata=['recipe','scenario_id','setup_id','inlet_C','power_W','feed_g_s','probe_bias_C','line_shift_C'];
function traceCsv(run, values) {
  if (values.length !== metadata.length) throw new Error('Missing settings');
  const suffix=values.join(',');
  return [[...columns,...metadata].join(','), ...run.frames.map(row=>csvRow(row)+','+suffix)].join('\n');
}
