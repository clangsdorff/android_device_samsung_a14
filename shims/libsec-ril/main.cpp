//
// SPDX-FileCopyrightText: The LineageOS Project
// SPDX-FileCopyrightText: 2026 Langsdorff
// SPDX-License-Identifier: Apache-2.0
//

#define LOG_TAG "libsec-ril-shim"

#include <dlfcn.h>
#include <log/log.h>
#include <telephony/ril.h>

#include <cstdio>
#include <mutex>
#include <set>
#include <string>

using RilInit = const RIL_RadioFunctions* (*)(const RIL_Env*, int, char**);

static const RIL_Env* gEnv;
static RIL_Env gShimEnv;
static RIL_RequestFunc gOnRequest;
static std::mutex gLock;
static std::set<RIL_Token> gSmscTokens;

static RilInit getInit(const char* name) {
    static void* handle = dlopen("libsec-ril-impl.so", RTLD_NOW);
    auto init = handle ? reinterpret_cast<RilInit>(dlsym(handle, name)) : nullptr;
    if (init == nullptr) ALOGE("%s: %s", name, dlerror());
    return init;
}

// The blob replies with "905329010000",145. Telephony drops the type, so
// international numbers need a leading + to be encoded as such.
static std::string fixSmsc(const char* smsc) {
    char digits[21];
    int toa;
    if (sscanf(smsc, "\"%20[0-9]\",%d", digits, &toa) != 2) return smsc;
    return (toa & 0x70) == 0x10 ? std::string("+") + digits : digits;
}

static void onRequest(int request, void* data, size_t datalen, RIL_Token t, RIL_SOCKET_ID id) {
    if (request == RIL_REQUEST_GET_SMSC_ADDRESS) {
        std::lock_guard<std::mutex> lock(gLock);
        gSmscTokens.insert(t);
    }
    gOnRequest(request, data, datalen, t, id);
}

static void onRequestComplete(RIL_Token t, RIL_Errno e, void* response, size_t responselen) {
    bool isSmsc;
    {
        std::lock_guard<std::mutex> lock(gLock);
        isSmsc = gSmscTokens.erase(t) != 0;
    }
    if (isSmsc && e == RIL_E_SUCCESS && response != nullptr) {
        std::string smsc = fixSmsc(static_cast<const char*>(response));
        gEnv->OnRequestComplete(t, e, smsc.data(), smsc.size() + 1);
        return;
    }
    gEnv->OnRequestComplete(t, e, response, responselen);
}

extern "C" const RIL_RadioFunctions* RIL_Init(const RIL_Env* env, int argc, char** argv) {
    auto init = getInit("RIL_Init");
    if (init == nullptr) return nullptr;

    gEnv = env;
    gShimEnv = *env;
    gShimEnv.OnRequestComplete = onRequestComplete;

    // Samsung appends callbacks to the table, so patch it instead of copying it.
    auto* functions = const_cast<RIL_RadioFunctions*>(init(&gShimEnv, argc, argv));
    if (functions == nullptr) return nullptr;
    gOnRequest = functions->onRequest;
    functions->onRequest = onRequest;
    return functions;
}

extern "C" const RIL_RadioFunctions* RIL_SAP_Init(const RIL_Env* env, int argc, char** argv) {
    auto init = getInit("RIL_SAP_Init");
    return init ? init(env, argc, argv) : nullptr;
}
