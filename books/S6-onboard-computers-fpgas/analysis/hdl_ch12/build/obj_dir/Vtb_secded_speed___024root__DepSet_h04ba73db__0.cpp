// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtb_secded_speed.h for the primary calling header

#include "Vtb_secded_speed__pch.h"
#include "Vtb_secded_speed___024root.h"

VlCoroutine Vtb_secded_speed___024root___eval_initial__TOP__Vtiming__0(Vtb_secded_speed___024root* vlSelf);

void Vtb_secded_speed___024root___eval_initial(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_initial\n"); );
    // Body
    Vtb_secded_speed___024root___eval_initial__TOP__Vtiming__0(vlSelf);
}

VL_INLINE_OPT VlCoroutine Vtb_secded_speed___024root___eval_initial__TOP__Vtiming__0(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_initial__TOP__Vtiming__0\n"); );
    // Init
    IData/*31:0*/ tb_secded_speed__DOT__i;
    tb_secded_speed__DOT__i = 0;
    IData/*31:0*/ tb_secded_speed__DOT__errs;
    tb_secded_speed__DOT__errs = 0;
    IData/*31:0*/ tb_secded_speed__DOT__seed;
    tb_secded_speed__DOT__seed = 0;
    // Body
    tb_secded_speed__DOT__errs = 0U;
    tb_secded_speed__DOT__seed = 7U;
    tb_secded_speed__DOT__i = 0U;
    while (VL_GTS_III(32, 0xf4240U, tb_secded_speed__DOT__i)) {
        vlSelf->tb_secded_speed__DOT__d = VL_RANDOM_SEEDED_II(tb_secded_speed__DOT__seed);
        co_await vlSelf->__VdlySched.delay(0x3e8ULL, 
                                           nullptr, 
                                           "tb_secded_speed.v", 
                                           14);
        vlSelf->tb_secded_speed__DOT__b = VL_MODDIV_III(32, (IData)(
                                                                    (0x7fffffffU 
                                                                     & VL_RANDOM_SEEDED_II(tb_secded_speed__DOT__seed))), (IData)(0x27U));
        vlSelf->tb_secded_speed__DOT__cin = (0x7fffffffffULL 
                                             & (vlSelf->tb_secded_speed__DOT__c 
                                                ^ VL_SHIFTL_QQI(39,39,32, 1ULL, vlSelf->tb_secded_speed__DOT__b)));
        co_await vlSelf->__VdlySched.delay(0x3e8ULL, 
                                           nullptr, 
                                           "tb_secded_speed.v", 
                                           17);
        if ((1U & ((vlSelf->tb_secded_speed__DOT__dout 
                    != vlSelf->tb_secded_speed__DOT__d) 
                   | (~ (IData)(vlSelf->tb_secded_speed__DOT__corr))))) {
            tb_secded_speed__DOT__errs = ((IData)(1U) 
                                          + tb_secded_speed__DOT__errs);
        }
        tb_secded_speed__DOT__i = ((IData)(1U) + tb_secded_speed__DOT__i);
    }
    VL_WRITEF("RESULT N=1000000 errors=%0d\n",32,tb_secded_speed__DOT__errs);
    VL_FINISH_MT("tb_secded_speed.v", 21, "");
}

VL_INLINE_OPT void Vtb_secded_speed___024root___act_sequent__TOP__0(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___act_sequent__TOP__0\n"); );
    // Init
    CData/*5:0*/ tb_secded_speed__DOT__syn;
    tb_secded_speed__DOT__syn = 0;
    CData/*5:0*/ tb_secded_speed__DOT__u_e__DOT__s;
    tb_secded_speed__DOT__u_e__DOT__s = 0;
    CData/*0:0*/ tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0;
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 = 0;
    CData/*0:0*/ tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0;
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 = 0;
    QData/*38:0*/ tb_secded_speed__DOT__u_d__DOT__f;
    tb_secded_speed__DOT__u_d__DOT__f = 0;
    CData/*0:0*/ tb_secded_speed__DOT__u_d__DOT__par;
    tb_secded_speed__DOT__u_d__DOT__par = 0;
    // Body
    vlSelf->tb_secded_speed__DOT__c = 0ULL;
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & vlSelf->tb_secded_speed__DOT__d);
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffff7ULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 3U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 1U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffffdfULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 5U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 2U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffffbfULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 6U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 3U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffff7fULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 7U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 4U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffdffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 9U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 5U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffbffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xaU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 6U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffff7ffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xbU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 7U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffefffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xcU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 8U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffdfffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xdU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 9U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffbfffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xeU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xaU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffff7fffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0xfU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xbU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffdffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x11U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xcU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffbffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x12U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xdU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffff7ffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x13U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xeU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffefffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x14U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0xfU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffdfffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x15U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x10U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffbfffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x16U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x11U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fff7fffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x17U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x12U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffeffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x18U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x13U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffdffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x19U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x14U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffbffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1aU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x15U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ff7ffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1bU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x16U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fefffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1cU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x17U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fdfffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1dU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x18U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fbfffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1eU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x19U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7f7fffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x1fU));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x1aU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7dffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x21U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x1bU));
    vlSelf->tb_secded_speed__DOT__c = ((0x7bffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x22U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x1cU));
    vlSelf->tb_secded_speed__DOT__c = ((0x77ffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x23U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x1dU));
    vlSelf->tb_secded_speed__DOT__c = ((0x6fffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x24U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (1U & (vlSelf->tb_secded_speed__DOT__d >> 0x1eU));
    vlSelf->tb_secded_speed__DOT__c = ((0x5fffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x25U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0 
        = (vlSelf->tb_secded_speed__DOT__d >> 0x1fU);
    vlSelf->tb_secded_speed__DOT__c = ((0x3fffffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h5dee3d4a__0)) 
                                          << 0x26U));
    tb_secded_speed__DOT__u_e__DOT__s = 0U;
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 1U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (1U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 2U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (2U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 3U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (3U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 4U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (4U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 5U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (5U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 6U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (6U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 7U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (7U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 8U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (8U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 9U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (9U ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xaU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xaU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xbU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xbU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xcU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xcU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xdU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xdU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xeU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xeU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0xfU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0xfU ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x10U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x10U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x11U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x11U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x12U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x12U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x13U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x13U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x14U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x14U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x15U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x15U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x16U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x16U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x17U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x17U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x18U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x18U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x19U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x19U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1aU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1aU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1bU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1bU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1cU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1cU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1dU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1dU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1eU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1eU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x1fU)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x1fU 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x20U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x20U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x21U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x21U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x22U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x22U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x23U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x23U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x24U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x24U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x25U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x25U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__c 
                       >> 0x26U)))) {
        tb_secded_speed__DOT__u_e__DOT__s = (0x26U 
                                             ^ (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    }
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & (IData)(tb_secded_speed__DOT__u_e__DOT__s));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffffdULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 1U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & ((IData)(tb_secded_speed__DOT__u_e__DOT__s) 
                 >> 1U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffffbULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 2U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & ((IData)(tb_secded_speed__DOT__u_e__DOT__s) 
                 >> 2U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7fffffffefULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 4U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & ((IData)(tb_secded_speed__DOT__u_e__DOT__s) 
                 >> 3U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffeffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 8U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & ((IData)(tb_secded_speed__DOT__u_e__DOT__s) 
                 >> 4U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffeffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 0x10U));
    tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0 
        = (1U & ((IData)(tb_secded_speed__DOT__u_e__DOT__s) 
                 >> 5U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7effffffffULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | ((QData)((IData)(tb_secded_speed__DOT__u_e__DOT____Vlvbound_h67f5327f__0)) 
                                          << 0x20U));
    vlSelf->tb_secded_speed__DOT__c = ((0x7ffffffffeULL 
                                        & vlSelf->tb_secded_speed__DOT__c) 
                                       | (IData)((IData)(
                                                         (1U 
                                                          & VL_REDXOR_64(
                                                                         (0x3fffffffffULL 
                                                                          & (vlSelf->tb_secded_speed__DOT__c 
                                                                             >> 1U)))))));
    tb_secded_speed__DOT__syn = 0U;
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 1U)))) {
        tb_secded_speed__DOT__syn = (1U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 2U)))) {
        tb_secded_speed__DOT__syn = (2U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 3U)))) {
        tb_secded_speed__DOT__syn = (3U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 4U)))) {
        tb_secded_speed__DOT__syn = (4U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 5U)))) {
        tb_secded_speed__DOT__syn = (5U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 6U)))) {
        tb_secded_speed__DOT__syn = (6U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 7U)))) {
        tb_secded_speed__DOT__syn = (7U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 8U)))) {
        tb_secded_speed__DOT__syn = (8U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 9U)))) {
        tb_secded_speed__DOT__syn = (9U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xaU)))) {
        tb_secded_speed__DOT__syn = (0xaU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xbU)))) {
        tb_secded_speed__DOT__syn = (0xbU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xcU)))) {
        tb_secded_speed__DOT__syn = (0xcU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xdU)))) {
        tb_secded_speed__DOT__syn = (0xdU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xeU)))) {
        tb_secded_speed__DOT__syn = (0xeU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0xfU)))) {
        tb_secded_speed__DOT__syn = (0xfU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x10U)))) {
        tb_secded_speed__DOT__syn = (0x10U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x11U)))) {
        tb_secded_speed__DOT__syn = (0x11U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x12U)))) {
        tb_secded_speed__DOT__syn = (0x12U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x13U)))) {
        tb_secded_speed__DOT__syn = (0x13U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x14U)))) {
        tb_secded_speed__DOT__syn = (0x14U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x15U)))) {
        tb_secded_speed__DOT__syn = (0x15U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x16U)))) {
        tb_secded_speed__DOT__syn = (0x16U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x17U)))) {
        tb_secded_speed__DOT__syn = (0x17U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x18U)))) {
        tb_secded_speed__DOT__syn = (0x18U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x19U)))) {
        tb_secded_speed__DOT__syn = (0x19U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1aU)))) {
        tb_secded_speed__DOT__syn = (0x1aU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1bU)))) {
        tb_secded_speed__DOT__syn = (0x1bU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1cU)))) {
        tb_secded_speed__DOT__syn = (0x1cU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1dU)))) {
        tb_secded_speed__DOT__syn = (0x1dU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1eU)))) {
        tb_secded_speed__DOT__syn = (0x1eU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x1fU)))) {
        tb_secded_speed__DOT__syn = (0x1fU ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x20U)))) {
        tb_secded_speed__DOT__syn = (0x20U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x21U)))) {
        tb_secded_speed__DOT__syn = (0x21U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x22U)))) {
        tb_secded_speed__DOT__syn = (0x22U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x23U)))) {
        tb_secded_speed__DOT__syn = (0x23U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x24U)))) {
        tb_secded_speed__DOT__syn = (0x24U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x25U)))) {
        tb_secded_speed__DOT__syn = (0x25U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    if ((1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                       >> 0x26U)))) {
        tb_secded_speed__DOT__syn = (0x26U ^ (IData)(tb_secded_speed__DOT__syn));
    }
    tb_secded_speed__DOT__u_d__DOT__par = (1U & VL_REDXOR_64(vlSelf->tb_secded_speed__DOT__cin));
    tb_secded_speed__DOT__u_d__DOT__f = vlSelf->tb_secded_speed__DOT__cin;
    vlSelf->tb_secded_speed__DOT__corr = 0U;
    if (tb_secded_speed__DOT__u_d__DOT__par) {
        if ((0U == (IData)(tb_secded_speed__DOT__syn))) {
            tb_secded_speed__DOT__u_d__DOT__f = ((0x7ffffffffeULL 
                                                  & tb_secded_speed__DOT__u_d__DOT__f) 
                                                 | (IData)((IData)(
                                                                   (1U 
                                                                    & (~ (IData)(vlSelf->tb_secded_speed__DOT__cin))))));
            vlSelf->tb_secded_speed__DOT__corr = 1U;
        } else if ((0x26U >= (IData)(tb_secded_speed__DOT__syn))) {
            vlSelf->tb_secded_speed__DOT__u_d__DOT____Vlvbound_h832f1bbf__0 
                = (1U & (~ ((0x26U >= (IData)(tb_secded_speed__DOT__syn)) 
                            && (1U & (IData)((vlSelf->tb_secded_speed__DOT__cin 
                                              >> (IData)(tb_secded_speed__DOT__syn)))))));
            if ((0x26U >= (IData)(tb_secded_speed__DOT__syn))) {
                tb_secded_speed__DOT__u_d__DOT__f = 
                    (((~ (1ULL << (IData)(tb_secded_speed__DOT__syn))) 
                      & tb_secded_speed__DOT__u_d__DOT__f) 
                     | (0x7fffffffffULL & ((QData)((IData)(vlSelf->tb_secded_speed__DOT__u_d__DOT____Vlvbound_h832f1bbf__0)) 
                                           << (IData)(tb_secded_speed__DOT__syn))));
            }
            vlSelf->tb_secded_speed__DOT__corr = 1U;
        }
    }
    vlSelf->tb_secded_speed__DOT__dout = 0U;
    vlSelf->tb_secded_speed__DOT__dout = ((0xfffffff8U 
                                           & vlSelf->tb_secded_speed__DOT__dout) 
                                          | ((4U & 
                                              ((IData)(
                                                       (tb_secded_speed__DOT__u_d__DOT__f 
                                                        >> 6U)) 
                                               << 2U)) 
                                             | ((2U 
                                                 & ((IData)(
                                                            (tb_secded_speed__DOT__u_d__DOT__f 
                                                             >> 5U)) 
                                                    << 1U)) 
                                                | (1U 
                                                   & (IData)(
                                                             (tb_secded_speed__DOT__u_d__DOT__f 
                                                              >> 3U))))));
    vlSelf->tb_secded_speed__DOT__dout = ((0xffffffc7U 
                                           & vlSelf->tb_secded_speed__DOT__dout) 
                                          | ((0x20U 
                                              & ((IData)(
                                                         (tb_secded_speed__DOT__u_d__DOT__f 
                                                          >> 0xaU)) 
                                                 << 5U)) 
                                             | ((0x10U 
                                                 & ((IData)(
                                                            (tb_secded_speed__DOT__u_d__DOT__f 
                                                             >> 9U)) 
                                                    << 4U)) 
                                                | (8U 
                                                   & ((IData)(
                                                              (tb_secded_speed__DOT__u_d__DOT__f 
                                                               >> 7U)) 
                                                      << 3U)))));
    vlSelf->tb_secded_speed__DOT__dout = ((0xffffe03fU 
                                           & vlSelf->tb_secded_speed__DOT__dout) 
                                          | ((0x1000U 
                                              & ((IData)(
                                                         (tb_secded_speed__DOT__u_d__DOT__f 
                                                          >> 0x12U)) 
                                                 << 0xcU)) 
                                             | ((0x800U 
                                                 & ((IData)(
                                                            (tb_secded_speed__DOT__u_d__DOT__f 
                                                             >> 0x11U)) 
                                                    << 0xbU)) 
                                                | (0x7c0U 
                                                   & ((IData)(
                                                              (tb_secded_speed__DOT__u_d__DOT__f 
                                                               >> 0xbU)) 
                                                      << 6U)))));
    vlSelf->tb_secded_speed__DOT__dout = ((0xf0001fffU 
                                           & vlSelf->tb_secded_speed__DOT__dout) 
                                          | ((0x8000000U 
                                              & ((IData)(
                                                         (tb_secded_speed__DOT__u_d__DOT__f 
                                                          >> 0x22U)) 
                                                 << 0x1bU)) 
                                             | ((0x4000000U 
                                                 & ((IData)(
                                                            (tb_secded_speed__DOT__u_d__DOT__f 
                                                             >> 0x21U)) 
                                                    << 0x1aU)) 
                                                | (0x3ffe000U 
                                                   & ((IData)(
                                                              (tb_secded_speed__DOT__u_d__DOT__f 
                                                               >> 0x13U)) 
                                                      << 0xdU)))));
    vlSelf->tb_secded_speed__DOT__dout = ((0xfffffffU 
                                           & vlSelf->tb_secded_speed__DOT__dout) 
                                          | ((IData)(
                                                     (tb_secded_speed__DOT__u_d__DOT__f 
                                                      >> 0x23U)) 
                                             << 0x1cU));
}

void Vtb_secded_speed___024root___eval_act(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_act\n"); );
    // Body
    if ((1ULL & vlSelf->__VactTriggered.word(0U))) {
        Vtb_secded_speed___024root___act_sequent__TOP__0(vlSelf);
    }
}

void Vtb_secded_speed___024root___eval_nba(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_nba\n"); );
    // Body
    if ((1ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vtb_secded_speed___024root___act_sequent__TOP__0(vlSelf);
    }
}

void Vtb_secded_speed___024root___timing_resume(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___timing_resume\n"); );
    // Body
    if ((1ULL & vlSelf->__VactTriggered.word(0U))) {
        vlSelf->__VdlySched.resume();
    }
}

void Vtb_secded_speed___024root___eval_triggers__act(Vtb_secded_speed___024root* vlSelf);

bool Vtb_secded_speed___024root___eval_phase__act(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_phase__act\n"); );
    // Init
    VlTriggerVec<1> __VpreTriggered;
    CData/*0:0*/ __VactExecute;
    // Body
    Vtb_secded_speed___024root___eval_triggers__act(vlSelf);
    __VactExecute = vlSelf->__VactTriggered.any();
    if (__VactExecute) {
        __VpreTriggered.andNot(vlSelf->__VactTriggered, vlSelf->__VnbaTriggered);
        vlSelf->__VnbaTriggered.thisOr(vlSelf->__VactTriggered);
        Vtb_secded_speed___024root___timing_resume(vlSelf);
        Vtb_secded_speed___024root___eval_act(vlSelf);
    }
    return (__VactExecute);
}

bool Vtb_secded_speed___024root___eval_phase__nba(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_phase__nba\n"); );
    // Init
    CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = vlSelf->__VnbaTriggered.any();
    if (__VnbaExecute) {
        Vtb_secded_speed___024root___eval_nba(vlSelf);
        vlSelf->__VnbaTriggered.clear();
    }
    return (__VnbaExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtb_secded_speed___024root___dump_triggers__nba(Vtb_secded_speed___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vtb_secded_speed___024root___dump_triggers__act(Vtb_secded_speed___024root* vlSelf);
#endif  // VL_DEBUG

void Vtb_secded_speed___024root___eval(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval\n"); );
    // Init
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VnbaIterCount = 0U;
    __VnbaContinue = 1U;
    while (__VnbaContinue) {
        if (VL_UNLIKELY((0x64U < __VnbaIterCount))) {
#ifdef VL_DEBUG
            Vtb_secded_speed___024root___dump_triggers__nba(vlSelf);
#endif
            VL_FATAL_MT("tb_secded_speed.v", 4, "", "NBA region did not converge.");
        }
        __VnbaIterCount = ((IData)(1U) + __VnbaIterCount);
        __VnbaContinue = 0U;
        vlSelf->__VactIterCount = 0U;
        vlSelf->__VactContinue = 1U;
        while (vlSelf->__VactContinue) {
            if (VL_UNLIKELY((0x64U < vlSelf->__VactIterCount))) {
#ifdef VL_DEBUG
                Vtb_secded_speed___024root___dump_triggers__act(vlSelf);
#endif
                VL_FATAL_MT("tb_secded_speed.v", 4, "", "Active region did not converge.");
            }
            vlSelf->__VactIterCount = ((IData)(1U) 
                                       + vlSelf->__VactIterCount);
            vlSelf->__VactContinue = 0U;
            if (Vtb_secded_speed___024root___eval_phase__act(vlSelf)) {
                vlSelf->__VactContinue = 1U;
            }
        }
        if (Vtb_secded_speed___024root___eval_phase__nba(vlSelf)) {
            __VnbaContinue = 1U;
        }
    }
}

#ifdef VL_DEBUG
void Vtb_secded_speed___024root___eval_debug_assertions(Vtb_secded_speed___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtb_secded_speed__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtb_secded_speed___024root___eval_debug_assertions\n"); );
}
#endif  // VL_DEBUG
