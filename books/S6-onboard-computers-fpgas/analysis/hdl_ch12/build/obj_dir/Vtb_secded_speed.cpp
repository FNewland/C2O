// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Model implementation (design independent parts)

#include "Vtb_secded_speed__pch.h"

//============================================================
// Constructors

Vtb_secded_speed::Vtb_secded_speed(VerilatedContext* _vcontextp__, const char* _vcname__)
    : VerilatedModel{*_vcontextp__}
    , vlSymsp{new Vtb_secded_speed__Syms(contextp(), _vcname__, this)}
    , rootp{&(vlSymsp->TOP)}
{
    // Register model with the context
    contextp()->addModel(this);
}

Vtb_secded_speed::Vtb_secded_speed(const char* _vcname__)
    : Vtb_secded_speed(Verilated::threadContextp(), _vcname__)
{
}

//============================================================
// Destructor

Vtb_secded_speed::~Vtb_secded_speed() {
    delete vlSymsp;
}

//============================================================
// Evaluation function

#ifdef VL_DEBUG
void Vtb_secded_speed___024root___eval_debug_assertions(Vtb_secded_speed___024root* vlSelf);
#endif  // VL_DEBUG
void Vtb_secded_speed___024root___eval_static(Vtb_secded_speed___024root* vlSelf);
void Vtb_secded_speed___024root___eval_initial(Vtb_secded_speed___024root* vlSelf);
void Vtb_secded_speed___024root___eval_settle(Vtb_secded_speed___024root* vlSelf);
void Vtb_secded_speed___024root___eval(Vtb_secded_speed___024root* vlSelf);

void Vtb_secded_speed::eval_step() {
    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate Vtb_secded_speed::eval_step\n"); );
#ifdef VL_DEBUG
    // Debug assertions
    Vtb_secded_speed___024root___eval_debug_assertions(&(vlSymsp->TOP));
#endif  // VL_DEBUG
    vlSymsp->__Vm_deleter.deleteAll();
    if (VL_UNLIKELY(!vlSymsp->__Vm_didInit)) {
        vlSymsp->__Vm_didInit = true;
        VL_DEBUG_IF(VL_DBG_MSGF("+ Initial\n"););
        Vtb_secded_speed___024root___eval_static(&(vlSymsp->TOP));
        Vtb_secded_speed___024root___eval_initial(&(vlSymsp->TOP));
        Vtb_secded_speed___024root___eval_settle(&(vlSymsp->TOP));
    }
    VL_DEBUG_IF(VL_DBG_MSGF("+ Eval\n"););
    Vtb_secded_speed___024root___eval(&(vlSymsp->TOP));
    // Evaluate cleanup
    Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);
}

//============================================================
// Events and timing
bool Vtb_secded_speed::eventsPending() { return !vlSymsp->TOP.__VdlySched.empty(); }

uint64_t Vtb_secded_speed::nextTimeSlot() { return vlSymsp->TOP.__VdlySched.nextTimeSlot(); }

//============================================================
// Utilities

const char* Vtb_secded_speed::name() const {
    return vlSymsp->name();
}

//============================================================
// Invoke final blocks

void Vtb_secded_speed___024root___eval_final(Vtb_secded_speed___024root* vlSelf);

VL_ATTR_COLD void Vtb_secded_speed::final() {
    Vtb_secded_speed___024root___eval_final(&(vlSymsp->TOP));
}

//============================================================
// Implementations of abstract methods from VerilatedModel

const char* Vtb_secded_speed::hierName() const { return vlSymsp->name(); }
const char* Vtb_secded_speed::modelName() const { return "Vtb_secded_speed"; }
unsigned Vtb_secded_speed::threads() const { return 1; }
void Vtb_secded_speed::prepareClone() const { contextp()->prepareClone(); }
void Vtb_secded_speed::atClone() const {
    contextp()->threadPoolpOnClone();
}

//============================================================
// Trace configuration

VL_ATTR_COLD void Vtb_secded_speed::trace(VerilatedVcdC* tfp, int levels, int options) {
    vl_fatal(__FILE__, __LINE__, __FILE__,"'Vtb_secded_speed::trace()' called on model that was Verilated without --trace option");
}
