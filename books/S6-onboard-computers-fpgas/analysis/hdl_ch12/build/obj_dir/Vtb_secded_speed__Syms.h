// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table internal header
//
// Internal details; most calling programs do not need this header,
// unless using verilator public meta comments.

#ifndef VERILATED_VTB_SECDED_SPEED__SYMS_H_
#define VERILATED_VTB_SECDED_SPEED__SYMS_H_  // guard

#include "verilated.h"

// INCLUDE MODEL CLASS

#include "Vtb_secded_speed.h"

// INCLUDE MODULE CLASSES
#include "Vtb_secded_speed___024root.h"

// SYMS CLASS (contains all model state)
class alignas(VL_CACHE_LINE_BYTES)Vtb_secded_speed__Syms final : public VerilatedSyms {
  public:
    // INTERNAL STATE
    Vtb_secded_speed* const __Vm_modelp;
    VlDeleter __Vm_deleter;
    bool __Vm_didInit = false;

    // MODULE INSTANCE STATE
    Vtb_secded_speed___024root     TOP;

    // CONSTRUCTORS
    Vtb_secded_speed__Syms(VerilatedContext* contextp, const char* namep, Vtb_secded_speed* modelp);
    ~Vtb_secded_speed__Syms();

    // METHODS
    const char* name() { return TOP.name(); }
};

#endif  // guard
