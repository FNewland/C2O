// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table implementation internals

#include "Vtb_secded_speed__pch.h"
#include "Vtb_secded_speed.h"
#include "Vtb_secded_speed___024root.h"

// FUNCTIONS
Vtb_secded_speed__Syms::~Vtb_secded_speed__Syms()
{
}

Vtb_secded_speed__Syms::Vtb_secded_speed__Syms(VerilatedContext* contextp, const char* namep, Vtb_secded_speed* modelp)
    : VerilatedSyms{contextp}
    // Setup internal state of the Syms class
    , __Vm_modelp{modelp}
    // Setup module instances
    , TOP{this, namep}
{
    // Configure time unit / time precision
    _vm_contextp__->timeunit(-9);
    _vm_contextp__->timeprecision(-12);
    // Setup each module's pointers to their submodules
    // Setup each module's pointer back to symbol table (for public functions)
    TOP.__Vconfigure(true);
}
