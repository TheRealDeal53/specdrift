"use client";

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

type Interval<T> = number | null | ((data: T | undefined) => number | null);

/**
 * Fetch now, then again every `interval` ms after each response (never overlapping).
 * `interval` may depend on the latest data, e.g. stop polling once a job has finished.
 */
export function usePolling<T>(fetcher: () => Promise<T>, interval: Interval<T>, key: string) {
  const [state, setState] = useState<{ key: string; data?: T; error?: Error }>({ key });
  const fetcherRef = useRef(fetcher);
  const intervalRef = useRef(interval);
  const [nonce, setNonce] = useState(0);

  useEffect(() => {
    fetcherRef.current = fetcher;
    intervalRef.current = interval;
  });

  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const tick = async () => {
      let latest: T | undefined;
      try {
        latest = await fetcherRef.current();
        if (!cancelled) setState({ key, data: latest });
      } catch (e) {
        if (!cancelled) setState((s) => ({ key, data: s.key === key ? s.data : undefined, error: e as Error }));
      }
      if (cancelled) return;
      const iv = intervalRef.current;
      const next = typeof iv === "function" ? iv(latest) : iv;
      if (next != null) timer = setTimeout(tick, document.hidden ? Math.max(next, 5000) : next);
    };
    tick();
    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
    };
  }, [key, nonce]);

  const reload = useCallback(() => setNonce((n) => n + 1), []);
  const current = state.key === key ? state : { key };
  return { data: current.data, error: current.error, loading: current.data === undefined && !current.error, reload };
}

/** Set the browser tab title while a page is mounted. */
export function useTitle(title: string | null) {
  useEffect(() => {
    if (title) document.title = `${title} · SpecDrift`;
  }, [title]);
}

const REVIEWER_KEY = "specdrift.reviewer";
const listeners = new Set<() => void>();

function subscribe(cb: () => void) {
  listeners.add(cb);
  window.addEventListener("storage", cb);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", cb);
  };
}

/** The reviewer's display name, kept in localStorage and shared by every component. */
export function useReviewer(): [string, (name: string) => void] {
  const name = useSyncExternalStore(
    subscribe,
    () => localStorage.getItem(REVIEWER_KEY) ?? "",
    () => "",
  );
  const set = useCallback((value: string) => {
    localStorage.setItem(REVIEWER_KEY, value);
    listeners.forEach((l) => l());
  }, []);
  return [name, set];
}
