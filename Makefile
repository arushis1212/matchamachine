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
