// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design internal header
// See Vtb_secded_speed.h for the primary calling header

#ifndef VERILATED_VTB_SECDED_SPEED___024ROOT_H_
#define VERILATED_VTB_SECDED_SPEED___024ROOT_H_  // guard

#include "verilated.h"
#include "verilated_timing.h"


class Vtb_secded_speed__Syms;

class alignas(VL_CACHE_LINE_BYTES) Vtb_secded_speed___024root final : public VerilatedModule {
  public:

    // DESIGN SPECIFIC STATE
    CData/*0:0*/ tb_secded_speed__DOT__corr;
    CData/*0:0*/ tb_secded_speed__DOT__u_d__DOT____Vlvbound_h832f1bbf__0;
    CData/*0:0*/ __VstlFirstIteration;
    CData/*0:0*/ __VactContinue;
    IData/*31:0*/ tb_secded_speed__DOT__d;
    IData/*31:0*/ tb_secded_speed__DOT__dout;
    IData/*31:0*/ tb_secded_speed__DOT__b;
    IData/*31:0*/ __VactIterCount;
    QData/*38:0*/ tb_secded_speed__DOT__cin;
    QData/*38:0*/ tb_secded_speed__DOT__c;
    VlDelayScheduler __VdlySched;
    VlTriggerVec<1> __VstlTriggered;
    VlTriggerVec<1> __VactTriggered;
    VlTriggerVec<1> __VnbaTriggered;

    // INTERNAL VARIABLES
    Vtb_secded_speed__Syms* const vlSymsp;

    // CONSTRUCTORS
    Vtb_secded_speed___024root(Vtb_secded_speed__Syms* symsp, const char* v__name);
    ~Vtb_secded_speed___024root();
    VL_UNCOPYABLE(Vtb_secded_speed___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
