SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/../secded.v $(PWD)/tb_secded.v
COCOTB_TOPLEVEL = tb_secded
COCOTB_TEST_MODULES = test_secded
include $(shell cocotb-config --makefiles)/Makefile.sim
