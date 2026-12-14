"use client";

/** Model (2026-12-14): every LLM call runs on Haiku. The Standard/Advanced (Haiku/Sonnet) tier
 *  and its switches were removed; these hooks stay so callers keep sending mode "fast". The
 *  backend forces Haiku whatever is sent (app/core/model_policy.py). */

import { SimMode } from "@/lib/api";

const noop = () => {};

export function useNewSessionTier(): [SimMode, (t: SimMode) => void] {
  return ["fast", noop];
}

export function useSessionTier(_sessionId: string): [SimMode, (t: SimMode) => void] {
  return ["fast", noop];
}
