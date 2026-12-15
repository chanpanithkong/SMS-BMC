"use client";

import { useEffect, useRef } from "react";

/**
 * HID keyboard-wedge barcode scanner hook (<50ms inter-keystroke capture).
 */
export function useBarcodeScanner(onScan: (code: string) => void, enabled = true) {
  const bufRef = useRef("");
  const lastTimeRef = useRef(0);

  useEffect(() => {
    if (!enabled) return;
    const handler = (e: KeyboardEvent) => {
      const now = performance.now();
      if (now - lastTimeRef.current > 50) {
        bufRef.current = "";
      }
      lastTimeRef.current = now;

      if (e.key === "Enter") {
        if (bufRef.current.length >= 4) {
          onScan(bufRef.current);
          e.preventDefault();
        }
        bufRef.current = "";
        return;
      }
      if (e.key.length === 1) {
        bufRef.current += e.key;
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onScan, enabled]);
}
