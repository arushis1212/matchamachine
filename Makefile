# Matcha machine
#
#   make test    build and run the unit tests on this computer (any C++17 compiler)
#   make clean   remove build output
#
# Building for the Pico and running the emulator are separate for now: see HANDOFF.md.

MAKEFLAGS += -j8
CXX      ?= c++
BUILD    := build
WARN     := -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wdouble-promotion -Werror
CXXFLAGS := -std=c++17 -O1 -g $(WARN) -Ifirmware -Isim -isystem third_party
SANITIZE := -fsanitize=address,undefined -fno-sanitize-recover=all

CORE_SRC := $(wildcard firmware/core/*.cpp)
SIM_SRC  := $(wildcard sim/*.cpp)
TEST_SRC := $(wildcard tests/unit/*.cpp tests/brew/*.cpp tests/faults/*.cpp)
HEADERS  := $(wildcard firmware/core/*.h sim/*.h tests/*.h)

obj = $(patsubst %.cpp,$(BUILD)/$(1)/%.o,$(2))
TEST_OBJ := $(call obj,test,$(CORE_SRC) $(SIM_SRC) $(TEST_SRC) tests/main.cpp)

.PHONY: test clean
test: $(BUILD)/test/run
	./$<

$(BUILD)/test/run: $(TEST_OBJ)
	$(CXX) $(SANITIZE) $^ -o $@
$(BUILD)/test/%.o: %.cpp $(HEADERS)
	@mkdir -p $(@D)
	$(CXX) $(CXXFLAGS) $(SANITIZE) -c $< -o $@

clean:
	rm -rf $(BUILD)

# In matcha-build. Generate a self-contained script so the demo also works via file://.
.PHONY: wasm
wasm: build/machine.wasm
build/machine.wasm: web/bridge.cpp $(CORE_SRC) $(SIM_SRC) $(HEADERS)
	@mkdir -p build
	clang++ --target=wasm32-wasi -O2 -std=c++17 -mexec-model=reactor -fno-exceptions -fno-rtti \
	  -Ifirmware -Isim web/bridge.cpp $(CORE_SRC) $(SIM_SRC) -o $@

.PHONY: study
study: build/thermal
	./$< > docs/sensitivity.csv
build/thermal: tools/study/thermal.cpp $(CORE_SRC) $(SIM_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) tools/study/thermal.cpp $(CORE_SRC) $(SIM_SRC) -o $@

# Run inside the compiler image. Only .bin files are needed, so skip picotool's online fetch.
.PHONY: embedded
embedded: wasm
	cmake -S tools/smoke -B build/smoke -G Ninja -DCMAKE_BUILD_TYPE=Release -DPICO_NO_PICOTOOL=1
	ninja -C build/smoke
	cmake -S firmware/pico -B build/pico -G Ninja -DCMAKE_BUILD_TYPE=Release -DPICO_NO_PICOTOOL=1
	ninja -C build/pico

.PHONY: screen
screen: build/heater-screen
	./$< > build/heater-screen.csv
	mv build/heater-screen.csv docs/heater-screen.csv
build/heater-screen: tools/study/heater_screen.cpp $(CORE_SRC) $(SIM_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $< $(CORE_SRC) $(SIM_SRC) -o $@

# Local validation against the checked-in simulation and engineering records.
.PHONY: check
check: test
	node web/build.mjs --check
	python3 -B -m unittest discover -s tools/access
	python3 -B -m unittest discover -s tools/bench
	python3 -B -m unittest discover -s tools/metrology
	python3 -B -m unittest discover -s tools/thermal
	npm run test:devices
	python3 -B tools/dry_kit.py --check
	python3 -B cad/rev04/cabinet.py --check
	python3 tools/check_package.py

# Two separately modeled heaters for the sloped 04B pan. No device interface.
.PHONY: films
films: build/paired-heater
	./$< > build/heater-runs.csv
	mv build/heater-runs.csv docs/prototype/heater-runs.csv
build/paired-heater: tools/study/paired_heater.cpp $(CORE_SRC) $(SIM_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $< $(CORE_SRC) $(SIM_SRC) -o $@

.PHONY: vessel
vessel: build/vessel
	./$< > build/vessel.csv
	mv build/vessel.csv docs/prototype/vessel.csv
build/vessel: tools/study/vessel.cpp $(CORE_SRC) $(SIM_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $< $(CORE_SRC) $(SIM_SRC) -o $@

.PHONY: dry-kit
dry-kit:
	python3 -B tools/dry_kit.py
