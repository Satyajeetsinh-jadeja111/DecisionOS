"use client";

import { useCallback, useEffect, useState } from "react";

export interface QueryResult<T> {
  data: T | undefined;
  error: Error | undefined;
  loading: boolean;
  reload: () => void;
}

export interface QueryOptions {
  enabled?: boolean;
  /** Poll interval in ms while mounted. */
  refetchInterval?: number;
}

/**
 * Minimal server-state hook (no external dependency): fetch on mount / when deps
 * change, cancel in-flight requests on unmount, optional polling, manual reload.
 */
export function useQuery<T>(
  fn: (signal: AbortSignal) => Promise<T>,
  deps: readonly unknown[],
  opts: QueryOptions = {},
): QueryResult<T> {
  const { enabled = true, refetchInterval } = opts;
  const [data, setData] = useState<T | undefined>(undefined);
  const [error, setError] = useState<Error | undefined>(undefined);
  const [loading, setLoading] = useState<boolean>(enabled);
  const [tick, setTick] = useState(0);
  const reload = useCallback(() => setTick((t) => t + 1), []);

  useEffect(() => {
    if (!enabled) {
      setLoading(false);
      return;
    }
    const ctrl = new AbortController();
    let active = true;
    setLoading(true);
    fn(ctrl.signal)
      .then((d) => {
        if (active) {
          setData(d);
          setError(undefined);
        }
      })
      .catch((e: unknown) => {
        if (active && !(e instanceof DOMException && e.name === "AbortError")) {
          setError(e as Error);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    let interval: ReturnType<typeof setInterval> | undefined;
    if (refetchInterval) interval = setInterval(reload, refetchInterval);
    return () => {
      active = false;
      ctrl.abort();
      if (interval) clearInterval(interval);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick, enabled, refetchInterval]);

  return { data, error, loading, reload };
}

export interface MutationResult<TArgs extends unknown[], T> {
  mutate: (...args: TArgs) => Promise<T>;
  loading: boolean;
  error: Error | undefined;
}

export function useMutation<TArgs extends unknown[], T>(
  fn: (...args: TArgs) => Promise<T>,
): MutationResult<TArgs, T> {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | undefined>(undefined);
  const mutate = useCallback(
    async (...args: TArgs): Promise<T> => {
      setLoading(true);
      setError(undefined);
      try {
        return await fn(...args);
      } catch (e) {
        setError(e as Error);
        throw e;
      } finally {
        setLoading(false);
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  return { mutate, loading, error };
}
