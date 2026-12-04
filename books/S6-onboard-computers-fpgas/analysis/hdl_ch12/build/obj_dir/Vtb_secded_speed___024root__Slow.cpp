// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtb_secded_speed.h for the primary calling header

#include "Vtb_secded_speed__pch.h"
#include "Vtb_secded_speed__Syms.h"
#include "Vtb_secded_speed___024root.h"

void Vtb_secded_speed___024root___ctor_var_reset(Vtb_secded_speed___024root* vlSelf);

Vtb_secded_speed___024root::Vtb_secded_speed___024root(Vtb_secded_speed__Syms* symsp, const char* v__name)
    : VerilatedModule{v__name}
    , __VdlySched{*symsp->_vm_contextp__}
    , vlSymsp{symsp}
 {
    // Reset structure values
    Vtb_secded_speed___024root___ctor_var_reset(this);
}

void Vtb_secded_speed___024root::__Vconfigure(bool first) {
    if (false && first) {}  // Prevent unused
}

Vtb_secded_speed___024root::~Vtb_secded_speed___024root() {
}
