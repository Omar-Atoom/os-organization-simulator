"use client";

import React, { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";

// * ServerWakeupBanner: Hidden completely if /api/ping responds in <= 1.5s.
// * Shows friendly Arabic wakeup overlay with live seconds counter on Render cold starts.
export function ServerWakeupBanner() {
  const [visible, setVisible] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [done, setDone] = useState(false);

  useEffect(() => {
    let cancelled = false;
    let showTimer: ReturnType<typeof setTimeout> | null = null;
    let countTimer: ReturnType<typeof setInterval> | null = null;

    showTimer = setTimeout(() => {
      if (!cancelled && !done) {
        setVisible(true);
        countTimer = setInterval(() => setSeconds((s) => s + 1), 1000);
      }
    }, 1500);

    const checkPing = async () => {
      try {
        const res = await fetch("/api/ping", { cache: "no-store" });
        if (res.ok && !cancelled) {
          setDone(true);
          setVisible(false);
          if (showTimer) clearTimeout(showTimer);
          if (countTimer) clearInterval(countTimer);
          return true;
        }
      } catch {
        // Retry silently until awake
      }
      return false;
    };

    (async () => {
      const ok = await checkPing();
      if (!ok && !cancelled) {
        const poll = setInterval(async () => {
          const awake = await checkPing();
          if (awake || cancelled) clearInterval(poll);
        }, 2500);
      }
    })();

    return () => {
      cancelled = true;
      if (showTimer) clearTimeout(showTimer);
      if (countTimer) clearInterval(countTimer);
    };
  }, [done]);

  if (!visible || done) return null;

  return (
    <div className="fixed inset-x-4 top-20 z-50 mx-auto max-w-md rounded-2xl border border-sky-400/40 bg-[#161922]/95 px-4 py-3 shadow-2xl backdrop-blur-xl">
      <div className="flex items-center gap-3">
        <Loader2 className="h-5 w-5 shrink-0 animate-spin text-sky-400" />
        <div className="flex-1 text-right">
          <p className="text-sm font-bold text-white">جاري تجهيز الخادم...</p>
          <p className="text-xs text-zinc-300">
            يستغرق التشغيل الأول على الخطة المجانية ثوانٍ قليلة — يمكنك التصفح فوراً بالمحرك المحلي.
          </p>
        </div>
        <span
          dir="ltr"
          className="font-mono text-xs font-bold text-sky-300 tabular-nums shrink-0"
        >
          {seconds}s
        </span>
      </div>
    </div>
  );
}
